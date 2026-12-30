package molt.helper;

import android.content.Context;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.os.Build;
import android.os.IBinder;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Reads the package service for user 0. Each call goes through PackageManager first and through the binder second. */
final class Apps {
    static final int USER = 0;
    static final int FLAG_INSTALLED = 1 << 23;  // ApplicationInfo.FLAG_INSTALLED, hidden
    static final int FLAG_SUSPENDED = 1 << 30;
    /** Uninstalled apps, disabled components, and components for before and after the first unlock. */
    static final int MATCH = PackageManager.MATCH_UNINSTALLED_PACKAGES | PackageManager.MATCH_DISABLED_COMPONENTS
            | PackageManager.MATCH_DIRECT_BOOT_AWARE | PackageManager.MATCH_DIRECT_BOOT_UNAWARE;

    private final PackageManager pm;
    private final Object service;

    Apps(Context context) {
        PackageManager found = null;
        if (context != null) {
            try {
                found = context.getPackageManager();
            } catch (Throwable t) {
                Env.note("package manager", t);
            }
        }
        pm = found;
        Object binder = null;
        try {
            binder = service();
        } catch (Throwable t) {
            Env.note("package service", t);
        }
        service = binder;
        if (pm == null && service == null) {
            throw new IllegalStateException("The package service cannot be reached");
        }
    }

    static Object service() throws Exception {
        IBinder binder = (IBinder) Hidden.callStatic("android.os.ServiceManager", "getService", "package");
        if (binder == null) {
            throw new IllegalStateException("The package service was not found");
        }
        return Hidden.callStatic("android.content.pm.IPackageManager$Stub", "asInterface", binder);
    }

    PackageManager manager() {
        return pm;
    }

    /** All packages of user 0, also those that are uninstalled for the user. */
    List<PackageInfo> all() throws Exception {
        Throwable last = null;
        for (int flags : new int[]{MATCH, 0}) {
            try {
                List<PackageInfo> got = pm == null ? null : pm.getInstalledPackages(flags);
                if (got != null && !got.isEmpty()) {
                    return got;
                }
            } catch (Throwable t) {
                Env.note("package list", t);
                last = t;
            }
            try {
                List<PackageInfo> got = list(Hidden.call(service, "getInstalledPackages", flags, USER));
                if (!got.isEmpty()) {
                    return got;
                }
            } catch (Throwable t) {
                Env.note("package list of the service", t);
                last = t;
            }
        }
        throw new IllegalStateException("The package list is empty" + (last == null ? "" : ": " + last));
    }

    PackageInfo one(String name) throws Exception {
        try {
            if (pm != null) {
                return pm.getPackageInfo(name, MATCH);
            }
        } catch (PackageManager.NameNotFoundException e) {
            return null;
        } catch (Throwable t) {
            Env.note("package " + name, t);
        }
        return (PackageInfo) Hidden.call(service, "getPackageInfo", name, MATCH, USER);
    }

    /** The first entry of each package in the app drawer. */
    Map<String, ActivityInfo> launchers() {
        Intent intent = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        List<ResolveInfo> found = null;
        try {
            found = pm == null ? null : pm.queryIntentActivities(intent, MATCH);
        } catch (Throwable t) {
            Env.note("launcher list", t);
        }
        if (found == null || found.isEmpty()) {
            try {
                found = list(Hidden.call(service, "queryIntentActivities", intent, null, MATCH, USER));
            } catch (Throwable t) {
                Env.note("launcher list of the service", t);
            }
        }
        if (found == null) {
            return null;
        }
        Map<String, ActivityInfo> first = new HashMap<>();
        for (ResolveInfo r : found) {
            if (r.activityInfo != null && !first.containsKey(r.activityInfo.packageName)) {
                first.put(r.activityInfo.packageName, r.activityInfo);
            }
        }
        return first;
    }

    String installer(String name) {
        if (Build.VERSION.SDK_INT >= 30 && pm != null) {
            try {
                return pm.getInstallSourceInfo(name).getInstallingPackageName();
            } catch (Throwable t) {
                // The older call below answers for packages that this one does not know.
            }
        }
        try {
            return pm != null ? pm.getInstallerPackageName(name) : (String) Hidden.call(service, "getInstallerPackageName", name);
        } catch (Throwable t) {
            return null;
        }
    }

    String enabled(ApplicationInfo info) {
        int state;
        try {
            state = pm != null ? pm.getApplicationEnabledSetting(info.packageName)
                    : (Integer) Hidden.call(service, "getApplicationEnabledSetting", info.packageName, USER);
        } catch (Throwable t) {
            state = -1;  // Uninstalled packages have no setting.
        }
        return stateName(state, info.enabled);
    }

    /** The words of "pm": the constants COMPONENT_ENABLED_STATE_* in lower case. */
    static String stateName(int state, boolean enabled) {
        switch (state) {
            case 1:
                return "enabled";
            case 2:
                return "disabled";
            case 3:
                return "disabled-user";
            case 4:
                return "disabled-until-used";
            default:
                return enabled ? "default" : "disabled";
        }
    }

    @SuppressWarnings("unchecked")
    private static <T> List<T> list(Object slice) throws Exception {
        // ParceledListSlice, and PackageInfoList since Android 17
        return (List<T>) (slice instanceof List ? slice : Hidden.call(slice, "getList"));
    }
}
