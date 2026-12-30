package molt.helper;

import android.content.pm.ActivityInfo;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageInfo;
import android.os.Build;

import java.io.FileDescriptor;
import java.io.FileOutputStream;
import java.io.PrintStream;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Runs on the device as the ADB shell user, without an installed app:
 * CLASSPATH=/data/local/tmp/molt-helper.jar app_process / molt.helper.Main COMMAND ...
 * Every answer is one JSON object per line on stdout. Notes go to stderr.
 */
public final class Main {
    /** build.py copies this value into the record. */
    static final String VERSION = "1.1.0";
    private static final String USAGE = "list LOCALE ICON_SIZE | icons ICON_SIZE PACKAGE... | uninstall17 PACKAGE | restore17 PACKAGE | switchoff PACKAGE | version";

    private static PrintStream out;

    private Main() {
    }

    public static void main(String... args) {
        // System.out belongs to the framework of the maker as well. An own stream keeps each line in one piece.
        out = new PrintStream(new FileOutputStream(FileDescriptor.out), false);
        int status = 1;
        try {
            status = run(args) ? 0 : 1;
        } catch (Throwable t) {
            t.printStackTrace();
            line(new Json().put("error", t.toString()));
        }
        out.flush();
        System.exit(status);  // Threads of the framework would keep the process alive.
    }

    static void line(Json json) {
        out.print(json + "\n");
        out.flush();
    }

    private static boolean run(String[] args) throws Exception {
        String command = args.length == 0 ? "" : args[0];
        if ("version".equals(command)) {
            line(new Json().put("version", VERSION).put("sdk", Build.VERSION.SDK_INT).put("android", Build.VERSION.RELEASE));
            return true;
        }
        if ("uninstall17".equals(command) && args.length == 2) {
            return Remover.uninstall(args[1]);
        }
        if ("restore17".equals(command) && args.length == 2) {
            return Remover.restore(args[1]);
        }
        if ("switchoff".equals(command) && args.length == 2) {
            return Remover.switchOff(args[1]);
        }
        if ("list".equals(command) && args.length == 3) {
            list(locale(args[1]), size(args[2]));
            return true;
        }
        if ("icons".equals(command) && args.length >= 3) {
            icons(size(args[1]), args);
            return true;
        }
        line(new Json().put("error", "Usage: " + USAGE));
        return false;
    }

    /** 0 means no icons. */
    static int size(String text) {
        int n = Integer.parseInt(text);
        return n <= 0 ? 0 : Math.max(16, Math.min(512, n));
    }

    static Locale locale(String text) {
        Locale found = Locale.forLanguageTag(text.replace('_', '-'));
        if (found.getLanguage().isEmpty()) {
            throw new IllegalArgumentException("Not a language: " + text);
        }
        return found;
    }

    private static Locale deviceLocale() {
        for (String key : new String[]{"persist.sys.locale", "ro.product.locale"}) {
            try {
                String tag = (String) Hidden.callStatic("android.os.SystemProperties", "get", key);
                if (tag != null && !tag.isEmpty()) {
                    return locale(tag);
                }
            } catch (Throwable t) {
                Env.note(key, t);
            }
        }
        return Locale.getDefault();
    }

    private static Apps open() {
        Env.looper();
        // MOLT_RAW=1 tests the way without a context on a device where the normal way works.
        return new Apps("1".equals(System.getenv("MOLT_RAW")) ? null : Env.context());
    }

    private static void list(Locale wanted, int size) throws Exception {
        Apps apps = open();
        Locale own = deviceLocale();
        List<PackageInfo> all = apps.all();
        Map<String, ActivityInfo> launchers = apps.launchers();
        line(new Json().put("total", all.size()).put("version", VERSION).put("locale", own.toLanguageTag()).put("context", apps.manager() != null));
        for (PackageInfo p : all) {
            Json row = new Json().put("package", p.packageName);
            try {
                describe(apps, p, launchers, wanted, own, size, row);
            } catch (Throwable t) {
                row.put("note", t.toString());
            }
            line(row);
        }
        line(new Json().put("done", all.size()));
    }

    private static void describe(Apps apps, PackageInfo p, Map<String, ActivityInfo> launchers, Locale wanted, Locale own, int size, Json row) {
        ApplicationInfo app = p.applicationInfo;
        row.put("version", Look.clean(p.versionName)).put("versionCode", code(p)).put("firstInstall", p.firstInstallTime);
        row.put("installer", apps.installer(p.packageName));
        if (app == null) {
            row.put("note", "The device gives no details");
            return;
        }
        row.put("system", (app.flags & (ApplicationInfo.FLAG_SYSTEM | ApplicationInfo.FLAG_UPDATED_SYSTEM_APP)) != 0);
        row.put("installed", (app.flags & Apps.FLAG_INSTALLED) != 0);
        row.put("suspended", (app.flags & Apps.FLAG_SUSPENDED) != 0);
        row.put("enabled", apps.enabled(app));
        ActivityInfo launcher = launchers == null ? null : launchers.get(p.packageName);
        if (launchers != null) {
            row.put("launcher", launcher != null);
        }
        List<String> notes = new ArrayList<>();
        try (Look look = new Look(app, launcher, apps.manager())) {
            try {
                String local = look.label(own);
                String label = look.label(wanted);
                row.put("label", label);
                if (local != null && !local.equals(label)) {
                    row.put("local", local);
                }
            } catch (Throwable t) {
                notes.add("name: " + t);
            }
            if (size > 0) {
                try {
                    row.put("icon", look.icon(size));
                } catch (Throwable t) {
                    notes.add("icon: " + t);
                }
            }
        } catch (Throwable t) {
            notes.add("resources: " + t);
        }
        if (!notes.isEmpty()) {
            row.put("note", String.join(", ", notes));
        }
    }

    private static void icons(int size, String[] args) throws Exception {
        Apps apps = open();
        Map<String, ActivityInfo> launchers = apps.launchers();
        for (int i = 2; i < args.length; i++) {
            Json row = new Json().put("package", args[i]);
            try {
                PackageInfo p = apps.one(args[i]);
                if (p == null || p.applicationInfo == null) {
                    row.put("note", "The package is not on this device");
                } else {
                    row.put("versionCode", code(p));
                    try (Look look = new Look(p.applicationInfo, launchers == null ? null : launchers.get(args[i]), apps.manager())) {
                        row.put("icon", look.icon(size));
                    }
                }
            } catch (Throwable t) {
                row.put("note", t.toString());
            }
            line(row);
        }
        line(new Json().put("done", args.length - 2));
    }

    @SuppressWarnings("deprecation")
    private static long code(PackageInfo p) {
        return Build.VERSION.SDK_INT >= 28 ? p.getLongVersionCode() : p.versionCode;
    }
}
