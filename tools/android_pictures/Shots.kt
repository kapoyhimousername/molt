package com.vinceretutal.molt
import android.graphics.Bitmap
import android.os.Handler
import android.os.Looper
import android.view.PixelCopy
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.*
import org.robolectric.annotation.*
import org.robolectric.shadows.ShadowLooper
import java.io.File
import java.time.Duration

/**
 * Draws pages of the app at any window size, without an emulator and without the Android SDK (see run.sh).
 * A line of the list: NAME WIDTHxHEIGHT PAGE [light] [scroll500] [tap300,200] [toast], sizes in dp.
 */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], application = App::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class Shots {
    @Test fun go() {
        val want = File(System.getProperty("molt.list")!!).readLines().filter { it.isNotBlank() && !it.startsWith("#") }
        for (line in want) {
            val (name, size, page) = line.split(" "); val more = line.split(" ").drop(3)
            val (w, h) = size.split("x").map { it.toInt() }
            RuntimeEnvironment.setQualifiers("w${w}dp-h${h}dp-${if (w > h) "land" else "port"}-${if ("light" in more) "notnight" else "night"}-${if (minOf(w, h) > 600) "xhdpi" else "xxhdpi"}")
            RuntimeEnvironment.setFontScale(more.firstOrNull { it.startsWith("text") }?.drop(4)?.toFloat() ?: 1f)
            val c = Robolectric.buildActivity(MainActivity::class.java)
            val s = (RuntimeEnvironment.getApplication() as App).store
            c.setup(); idle(700)
            var n = 0; while (s.opening && n++ < 160) { Thread.sleep(50); idle(50) }
            s.sheet = ""; s.testState = ""; s.toast = ""; s.run = ""; s.connected = true
            if (s.apps.isEmpty()) { s.readApps(); pass(900) }
            when (page) { "splash" -> { s.page = "home"; s.opened() }; "intro1", "intro2", "intro3" -> { s.connected = false; s.page = "home"; s.intro(page.last() - '1') }; "newhome" -> { s.connected = false; s.known = false; s.page = "home" }; "extras", "log", "tools", "about" -> s.page = page; "help" -> { s.page = "apps"; s.help() }; "review" -> s.makeReview(); "keyboard" -> { s.page = "apps"; s.sheet = page; s.loadBoards() }; "test", "testing", "tested" -> { s.page = "tools"; s.sheet = "test"; s.testSteps.clear(); s.testState = ""
                    if (page != "test") { s.testState = if (page == "testing") "going" else "done"; listOf("Connecting" to "ok", "ROM, settings and all apps" to "ok", "Silence, limit, suspend, turn off, uninstall" to "fail").forEach { (n, x) -> s.testSteps.add(org.json.JSONObject().put("name", n).put("state", x).put("note", if (x == "fail") "The device disconnected." else "")) }; s.testResult = org.json.JSONObject().put("failed", org.json.JSONArray(listOf("Silence"))).put("file", "a.zip") } }
                "lift" -> { s.page = "apps"; s.lifting = s.locked.first { it.optBoolean("lift") }; s.sheet = "lift" }
                "nosetup" -> { s.connected = false; s.page = "setup" }; else -> s.go(page) }
            pass(900)
            for (m in more) { if (m.startsWith("scroll")) swipe(c.get(), m.drop(6).toInt()); if (m == "toast") s.say("Answer added to the library"); if (m.startsWith("tap")) { val (x, y) = m.drop(3).split(",").map { it.toFloat() }; tap(c.get(), x, y) } }
            pass(if ("toast" in more) 700 else 900)
            val v = c.get().window.decorView
            val b = Bitmap.createBitmap(v.width, v.height, Bitmap.Config.ARGB_8888)
            val t = android.os.HandlerThread("copy").apply { start() }
            // Robolectric measures the page only when it is drawn. The first drawing tells the page its sizes, and the second one shows the result, as on a device.
            repeat(2) { PixelCopy.request(c.get().window, b, { }, Handler(t.looper)); org.robolectric.Shadows.shadowOf(t.looper).idle(); if (it == 0) pass(200) else idle(50) }
            File(System.getProperty("molt.out")!!, "$name.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) }
            println("shot $name  ${v.width}x${v.height}")
            c.pause().stop().destroy()
        }
    }
    private fun idle(ms: Long) = ShadowLooper.idleMainLooper(ms, java.util.concurrent.TimeUnit.MILLISECONDS)
    private fun pass(ms: Long) { var t = 0L; while (t < ms) { Thread.sleep(8); idle(16); t += 16 } }
    private fun event(a: android.app.Activity, kind: Int, x: Float, y: Float, down: Long) { val d = a.resources.displayMetrics.density; val e = android.view.MotionEvent.obtain(down, android.os.SystemClock.uptimeMillis(), kind, x * d, y * d, 0); a.window.decorView.dispatchTouchEvent(e); e.recycle() }
    private fun tap(a: android.app.Activity, x: Float, y: Float) { val t = android.os.SystemClock.uptimeMillis(); event(a, 0, x, y, t); idle(40); event(a, 1, x, y, t); pass(500) }
    private fun swipe(a: android.app.Activity, by: Int) { val r = a.resources.configuration; val x = r.screenWidthDp * .3f; var y = r.screenHeightDp * .8f; val t = android.os.SystemClock.uptimeMillis(); event(a, 0, x, y, t); val step = by / 20f; repeat(20) { idle(16); y -= step; event(a, 2, x, y, t) }; idle(300); event(a, 2, x, y, t); event(a, 1, x, y, t); pass(400) }
}
