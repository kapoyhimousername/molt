package molt.helper;

import android.content.pm.ActivityInfo;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.content.res.AssetManager;
import android.content.res.Configuration;
import android.content.res.Resources;
import android.graphics.Bitmap;
import android.graphics.BitmapShader;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Shader;
import android.graphics.drawable.AdaptiveIconDrawable;
import android.graphics.drawable.Drawable;
import android.util.DisplayMetrics;

import java.io.ByteArrayOutputStream;
import java.util.Base64;
import java.util.Locale;

/** Name and icon of one app. The resources come from its APK files, so the language can differ from that of the device. */
final class Look implements AutoCloseable {
    private static final float CORNER = 0.22f;

    private final ApplicationInfo app;
    private final ActivityInfo launcher;
    private final AssetManager assets;
    private final Resources res;

    Look(ApplicationInfo app, ActivityInfo launcher, PackageManager pm) throws Exception {
        this.app = app;
        this.launcher = launcher;
        AssetManager own = null;
        Resources found = null;
        try {
            own = open(app);
            found = new Resources(own, metrics(), configuration(null));
        } catch (Throwable t) {
            close(own);
            own = null;
            if (pm == null) {
                throw t;
            }
            Env.note("resources of " + app.packageName, t);
            found = pm.getResourcesForApplication(app);
        }
        assets = own;
        res = found;
    }

    private static AssetManager open(ApplicationInfo app) throws Exception {
        AssetManager am = (AssetManager) Hidden.create(AssetManager.class);
        if ("android".equals(app.packageName)) {
            return am;  // The framework is part of every AssetManager.
        }
        if (app.sourceDir == null) {
            close(am);
            throw new IllegalStateException("The app has no file on the device");
        }
        if ((Integer) Hidden.call(am, "addAssetPath", app.sourceDir) == 0) {
            close(am);
            throw new IllegalStateException("The file of the app cannot be read");
        }
        if (app.splitSourceDirs != null) {
            for (String split : app.splitSourceDirs) {  // Languages and densities are often in split files.
                Hidden.call(am, "addAssetPath", split);
            }
        }
        return am;
    }

    private static DisplayMetrics metrics() {
        DisplayMetrics copy = new DisplayMetrics();
        copy.setTo(Resources.getSystem().getDisplayMetrics());
        if (copy.density <= 0) {
            copy.setToDefaults();
        }
        return copy;
    }

    private static Configuration configuration(Locale locale) {
        Configuration c = new Configuration(Resources.getSystem().getConfiguration());
        c.uiMode = c.uiMode & ~Configuration.UI_MODE_NIGHT_MASK | Configuration.UI_MODE_NIGHT_NO;
        if (locale != null) {
            c.setLocale(locale);
        }
        return c;
    }

    @SuppressWarnings("deprecation")
    String label(Locale locale) {
        if (assets != null) {
            res.updateConfiguration(configuration(locale), res.getDisplayMetrics());
        }
        String name = text(app.nonLocalizedLabel, app.labelRes);
        if (name == null && launcher != null) {
            name = text(launcher.nonLocalizedLabel, launcher.labelRes);
        }
        return name;
    }

    private String text(CharSequence fixed, int id) {
        CharSequence got = null;
        if (id != 0) {
            try {
                got = res.getText(id);
            } catch (Resources.NotFoundException e) {
                got = null;
            }
        }
        if (got == null) {
            got = fixed;
        }
        return clean(got);
    }

    /** One line without invisible characters at the ends. Null when nothing is left. */
    static String clean(CharSequence raw) {
        if (raw == null) {
            return null;
        }
        String s = raw.toString().replaceAll("[\\p{Cntrl}\\s\\u00a0\\u200b\\u2028\\u2029\\ufeff]+", " ").trim();
        return s.isEmpty() ? null : s.length() > 200 ? s.substring(0, 200) : s;
    }

    /** The icon as base64 PNG, or null when the app has none. */
    String icon(int size) throws Exception {
        int id = app.icon != 0 ? app.icon : launcher != null ? launcher.icon : 0;
        if (id == 0) {
            return null;
        }
        Resources.Theme theme = res.newTheme();
        theme.applyStyle(android.R.style.Theme_DeviceDefault_Light, true);
        if (app.theme != 0) {
            theme.applyStyle(app.theme, true);
        }
        Drawable d = res.getDrawableForDensity(id, density(size), theme);
        if (d == null) {
            return null;
        }
        Bitmap picture = d instanceof AdaptiveIconDrawable ? adaptive((AdaptiveIconDrawable) d, size) : plain(d, size);
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        picture.compress(Bitmap.CompressFormat.PNG, 100, out);
        picture.recycle();
        return Base64.getEncoder().encodeToString(out.toByteArray());
    }

    /** The resource density whose 48 dp icon is not smaller than the wanted size. */
    static int density(int size) {
        for (int d : new int[]{160, 240, 320, 480}) {
            if (size * 160 <= 48 * d) {
                return d;
            }
        }
        return 640;
    }

    /** Both layers are 108 dp large, and the middle 72 dp are visible. */
    private static Bitmap adaptive(AdaptiveIconDrawable d, int size) {
        Bitmap layers = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888);
        Canvas canvas = new Canvas(layers);
        int edge = Math.round(size / 4f);
        for (Drawable layer : new Drawable[]{d.getBackground(), d.getForeground()}) {
            if (layer != null) {
                layer.setBounds(-edge, -edge, size + edge, size + edge);
                layer.draw(canvas);
            }
        }
        Bitmap out = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888);
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        paint.setShader(new BitmapShader(layers, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP));
        new Canvas(out).drawRoundRect(0, 0, size, size, size * CORNER, size * CORNER, paint);
        layers.recycle();
        return out;
    }

    private static Bitmap plain(Drawable d, int size) {
        int w = d.getIntrinsicWidth();
        int h = d.getIntrinsicHeight();
        int[] box = box(w, h, size);
        Bitmap out = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888);
        d.setBounds(box[0], box[1], box[2], box[3]);
        d.setFilterBitmap(true);
        d.draw(new Canvas(out));
        return out;
    }

    /** The largest box with the proportions of the picture, in the middle of the square. */
    static int[] box(int w, int h, int size) {
        if (w <= 0 || h <= 0) {
            return new int[]{0, 0, size, size};
        }
        float scale = Math.min(size / (float) w, size / (float) h);
        int bw = Math.max(1, Math.round(w * scale));
        int bh = Math.max(1, Math.round(h * scale));
        int x = (size - bw) / 2;
        int y = (size - bh) / 2;
        return new int[]{x, y, x + bw, y + bh};
    }

    @Override
    public void close() {
        close(assets);
    }

    private static void close(AssetManager am) {
        if (am != null) {
            am.close();
        }
    }
}
