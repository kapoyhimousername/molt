package molt.helper;

import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.content.pm.IPackageDeleteObserver2;
import android.content.pm.VersionedPackage;
import android.os.Build;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/**
 * Uninstalls and restores one system app for user 0 by calling the package service directly.
 *
 * Android 17 refuses this in the "pm" command, not in the service. The way is that of
 * https://github.com/CHerSun/android-17-uninstall, MIT License, Copyright (c) 2026 Alexander Chernyshev.
 * Every refusal of the service itself is final.
 */
final class Remover {
    private static final int DELETE_SYSTEM_APP = 0x00000004;
    private static final int INSTALL_ALL_WHITELIST_RESTRICTED_PERMISSIONS = 0x00400000;
    private static final int DONE = 1;
    private static final int WAIT_SECONDS = 120;

    private static final class Observer extends IPackageDeleteObserver2.Stub {
        final CountDownLatch done = new CountDownLatch(1);
        volatile int code;
        volatile String message;

        @Override
        public void onPackageDeleted(String packageName, int returnCode, String text) {
            message = text;
            code = returnCode;
            done.countDown();
        }

        @Override
        public void onUserActionRequired(Intent intent) {
            message = "The device asks for a confirmation on its screen";
            done.countDown();
        }
    }

    private Remover() {
    }

    static boolean uninstall(String name) {
        return run("uninstall17", name);
    }

    static boolean restore(String name) {
        return run("restore17", name);
    }

    static boolean switchOff(String name) {
        return run("switchoff", name);
    }

    private static boolean run(String command, String name) {
        Json out = new Json().put("package", name).put("command", command);
        String error;
        try {
            if (!validName(name)) {
                throw new IllegalArgumentException("Not a package name");
            }
            Object service = Apps.service();
            error = "uninstall17".equals(command) ? uninstall(service, name, out) : "switchoff".equals(command) ? switchOff(service, name, out) : restore(service, name, out);
        } catch (Throwable t) {
            error = t.toString();
        }
        Main.line(out.put("ok", error == null).put("error", error));
        return error == null;
    }

    /** Why this package may not be uninstalled here, or null. */
    private static String refusal(Object service, String name, Json out) throws Exception {
        ApplicationInfo info = (ApplicationInfo) Hidden.call(service, "getApplicationInfo", name, Apps.MATCH, Apps.USER);
        if (info == null) {
            return "The package is not on this device";
        }
        if ((info.flags & (ApplicationInfo.FLAG_SYSTEM | ApplicationInfo.FLAG_UPDATED_SYSTEM_APP)) == 0) {
            return "Not a system app. The pm command uninstalls it";
        }
        if (isCore(info.uid, info.flags)) {
            return "The app belongs to the core of the system. Molt does not uninstall it";
        }
        boolean before = available(service, name);
        out.put("before", before);
        if (!before) {
            return "The app is not installed for user 0";
        }
        return null;
    }

    /**
     * setSystemAppInstallState, the call with which Android hides the apps of another mobile operator. It needs the permission
     * SUSPEND_APPS, which the shell has, and it refuses core apps. The work goes on in the background, so the state is read until it changes.
     */
    private static String switchOff(Object service, String name, Json out) throws Exception {
        String no = refusal(service, name, out);
        if (no != null) {
            return no;
        }
        Object said = Hidden.call(service, "setSystemAppInstallState", name, false, Apps.USER);
        boolean after = true;
        for (int i = 0; after && i < 60; i++) {
            Thread.sleep(500);
            after = available(service, name);
        }
        out.put("after", after).put("message", String.valueOf(said));
        return after ? "The service answered " + said + ", and the app is still installed" : null;
    }

    private static String uninstall(Object service, String name, Json out) throws Exception {
        String no = refusal(service, name, out);
        if (no != null) {
            return no;
        }
        Object which = Build.VERSION.SDK_INT >= 28 ? new VersionedPackage(name, -1L) : new VersionedPackage(name, -1);
        Observer observer = new Observer();
        Hidden.call(service, "deletePackageVersioned", which, observer, Apps.USER, DELETE_SYSTEM_APP);
        boolean answered = observer.done.await(WAIT_SECONDS, TimeUnit.SECONDS);
        boolean after = available(service, name);
        out.put("after", after);
        if (!answered) {
            return "No answer within " + WAIT_SECONDS + " seconds";
        }
        out.put("code", observer.code).put("message", observer.message);
        if (observer.code != DONE) {
            return deleteError(observer.code) + (observer.message == null ? "" : ": " + observer.message);
        }
        return after ? "The service reports success, but the app is still installed" : null;
    }

    private static String restore(Object service, String name, Json out) throws Exception {
        out.put("before", available(service, name));
        int flags = Build.VERSION.SDK_INT >= 29 ? INSTALL_ALL_WHITELIST_RESTRICTED_PERMISSIONS : 0;
        Object code;
        try {
            code = Hidden.call(service, "installExistingPackageAsUser", name, Apps.USER, flags, 0, null);
        } catch (NoSuchMethodException e) {
            code = Hidden.call(service, "installExistingPackageAsUser", name, Apps.USER, flags, 0);  // Android 8 and 9
        }
        boolean after = available(service, name);
        out.put("after", after).put("code", (Integer) code);
        if ((Integer) code != DONE) {
            return installError((Integer) code);
        }
        return after ? null : "The service reports success, but the app is not installed";
    }

    private static boolean available(Object service, String name) throws Exception {
        return (Boolean) Hidden.call(service, "isPackageAvailable", name, Apps.USER);
    }

    /**
     * True for the framework, for apps with the identity of the system, phone, shell or another service, and for apps that always run.
     * The service itself does not stop all of them: on the emulator of Android 17 the removal of "android" ended the system.
     */
    static boolean isCore(int uid, int flags) {
        return uid % 100000 < 10000 || (flags & ApplicationInfo.FLAG_PERSISTENT) != 0;
    }

    static boolean validName(String name) {
        return name != null && name.length() <= 255 && name.matches("[A-Za-z][A-Za-z0-9_]*(\\.[A-Za-z0-9_]+)*");
    }

    /** The names of PackageManager.DELETE_FAILED_* in Android 17. */
    static String deleteError(int code) {
        String[] names = {"INTERNAL_ERROR", "DEVICE_POLICY_MANAGER", "USER_RESTRICTED", "OWNER_BLOCKED", "ABORTED",
            "USED_SHARED_LIBRARY", "APP_PINNED", "FOR_CHILD_PROFILE"};
        return code <= -1 && code >= -names.length ? "DELETE_FAILED_" + names[-code - 1] : "Error code " + code;
    }

    static String installError(int code) {
        return code == -3 ? "INSTALL_FAILED_INVALID_URI: the package is not on this device"
                : code == -111 ? "INSTALL_FAILED_USER_RESTRICTED" : "Error code " + code;
    }
}
