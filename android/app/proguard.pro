# Python calls these by name.
-keep class com.vinceretutal.molt.Phone { *; }
-keep class com.vinceretutal.molt.Host { *; }
-keep class com.vinceretutal.molt.Shell$Result { *; }
-keep class com.vinceretutal.molt.Shell$Running { *; }
# app_process starts this one by name.
-keep class com.vinceretutal.molt.Helper { public static void main(java.lang.String[]); }
-keep class com.chaquo.python.** { *; }
-keep class io.github.muntashirakon.** { *; }
-dontwarn org.bouncycastle.**
-dontwarn org.conscrypt.**
-dontwarn com.android.org.conscrypt.**
