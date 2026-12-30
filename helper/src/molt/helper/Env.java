package molt.helper;

import android.app.Application;
import android.app.Instrumentation;
import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.os.Build;
import android.os.Looper;

/**
 * Gives a process of app_process the parts that Android normally sets up for an app.
 *
 * The order and the fields follow Workarounds.java of scrcpy (Apache-2.0), which records the faults of single makers:
 * some ROMs of vivo and Meizu read ActivityThread.mBoundApplication without a check, Samsung reads the
 * configuration controller, and ONYX devices do not accept a filled mBoundApplication.
 */
final class Env {
    static final String SHELL = "com.android.shell";
    private static final String THREAD = "android.app.ActivityThread";

    private Env() {
    }

    static void looper() {
        try {
            Looper.prepareMainLooper();
        } catch (Throwable t) {
            note("looper", t);
        }
    }

    /** A system context, or null. Without one, the package service is called directly. */
    static Context context() {
        Context c = null;
        try {
            c = manual();
        } catch (Throwable t) {
            note("own ActivityThread", t);
        }
        if (c == null) {
            try {
                c = (Context) Hidden.call(Hidden.callStatic(THREAD, "systemMain"), "getSystemContext");
            } catch (Throwable t) {
                note("systemMain", t);
            }
        }
        if (c == null || !hasApplication()) {
            // Drawables ask the current thread for its application. A thread without one makes them fail.
            try {
                Hidden.set(Class.forName(THREAD), null, "sCurrentActivityThread", null);
            } catch (Throwable t) {
                note("reset", t);
            }
        }
        return c;
    }

    private static Context manual() throws Exception {
        Class<?> type = Class.forName(THREAD);
        Object thread = Hidden.create(type);
        Hidden.set(type, null, "sCurrentActivityThread", thread);
        Hidden.set(type, thread, "mSystemThread", true);
        if (Build.VERSION.SDK_INT >= 31) {
            try {
                Object controller = Hidden.create(Class.forName("android.app.ConfigurationController"), thread);
                Hidden.set(type, thread, "mConfigurationController", controller);
            } catch (Throwable t) {
                note("configuration controller", t);
            }
        }
        if (!"ONYX".equalsIgnoreCase(Build.BRAND)) {
            try {
                Class<?> data = Class.forName(THREAD + "$AppBindData");
                Object bound = Hidden.create(data);
                ApplicationInfo info = new ApplicationInfo();
                info.packageName = SHELL;
                Hidden.set(data, bound, "appInfo", info);
                Hidden.set(type, thread, "mBoundApplication", bound);
            } catch (Throwable t) {
                note("bound application", t);
            }
        }
        Context context = (Context) Hidden.call(thread, "getSystemContext");
        try {
            Hidden.set(type, thread, "mInitialApplication", Instrumentation.newApplication(Application.class, context));
        } catch (Throwable t) {
            note("application", t);
        }
        return context;
    }

    private static boolean hasApplication() {
        try {
            return Hidden.callStatic(THREAD, "currentApplication") != null;
        } catch (Throwable t) {
            return false;
        }
    }

    /** Notes go to stderr. They explain a fallback and are not a result. */
    static void note(String what, Throwable t) {
        System.err.println("molt-helper: " + what + ": " + t);
    }
}
