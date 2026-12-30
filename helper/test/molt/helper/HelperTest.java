package molt.helper;

import java.util.Arrays;

/** Tests of the parts that need no Android. Started by build.py --test. */
public final class HelperTest {
    private static int checks;

    public static final class Service {
        public String flags(String name, long flags, int user) {
            return "long";
        }

        String hiddenName(Object any) {
            return "hidden " + any;
        }

        void fails() {
            throw new SecurityException("only root");
        }
    }

    public static void main(String[] args) throws Exception {
        same("{\"a\":\"\\\"\\\\\\u000a\\u8bbe\\ud83d\\ude00\",\"b\":-1,\"c\":true,\"d\":null}",
                new Json().put("a", "\"\\\n\u8bbe\ud83d\ude00").put("b", -1).put("c", true).put("d", null).toString());

        Service service = new Service();
        same("long", Hidden.call(service, "flags", "a.b", 8192, 0));  // Android 13 and newer take a long
        same("hidden null", Hidden.call(service, "hiddenName", (Object) null));
        try {
            Hidden.call(service, "fails");
            throw new AssertionError("no error");
        } catch (SecurityException e) {
            same("java.lang.SecurityException: only root", e.toString());
        }
        try {
            Hidden.call(service, "flags", "a.b");
            throw new AssertionError("no error");
        } catch (NoSuchMethodException e) {
            checks++;
        }
        same(null, Hidden.fit(new Class<?>[]{int.class}, new Object[]{1L}));
        same(null, Hidden.fit(new Class<?>[]{int.class}, new Object[]{null}));

        same("DELETE_FAILED_INTERNAL_ERROR", Remover.deleteError(-1));
        same("DELETE_FAILED_FOR_CHILD_PROFILE", Remover.deleteError(-8));
        same("Error code -9", Remover.deleteError(-9));
        same("Error code 0", Remover.deleteError(0));
        same("INSTALL_FAILED_USER_RESTRICTED", Remover.installError(-111));
        for (String good : new String[]{"android", "com.vivo.browser", "com.a_b.C1"}) {
            same(true, Remover.validName(good));
        }
        for (String bad : new String[]{null, "", "a b", "a;b", "a..b", "-k", "a/b", "a.b\n"}) {
            same(false, Remover.validName(bad));
        }

        same(true, Remover.isCore(1000, 1));
        same(true, Remover.isCore(2000, 1));
        same(true, Remover.isCore(10123, 1 | 8));
        same(false, Remover.isCore(10123, 1));

        same("a b", Look.clean(" a\n\u200b b\u00a0"));
        same(null, Look.clean("\u200b "));
        same("[0, 25, 100, 75]", Arrays.toString(Look.box(200, 100, 100)));
        same("[0, 0, 96, 96]", Arrays.toString(Look.box(-1, -1, 96)));
        same(320, Look.density(96));
        same(640, Look.density(512));

        same("zh-Hans-CN", Main.locale("zh-Hans-CN").toLanguageTag());
        same("en-US", Main.locale("en_US").toLanguageTag());
        same(0, Main.size("0"));
        same(512, Main.size("9999"));
        same("disabled-user", Apps.stateName(3, false));
        same("default", Apps.stateName(0, true));
        System.out.println(checks + " checks passed");
    }

    private static void same(Object wanted, Object got) {
        if (wanted == null ? got != null : !wanted.equals(got)) {
            throw new AssertionError("wanted " + wanted + ", got " + got);
        }
        checks++;
    }
}
