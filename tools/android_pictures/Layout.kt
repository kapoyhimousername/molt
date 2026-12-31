package com.vinceretutal.molt
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.node.RootForTest
import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.semantics.SemanticsNode
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.getOrNull
import androidx.compose.ui.text.TextLayoutResult
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.*
import org.robolectric.annotation.*
import org.robolectric.shadows.ShadowLooper
import java.io.File

/**
 * Measures every page, sheet and state of the app at many window sizes and text sizes, like --layout-check does for the window of a PC.
 * It reads the tree that TalkBack reads, so it knows the place of each text and each control. run.sh --check starts it.
 */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [36], application = App::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class Layout {
    private class N(val node: SemanticsNode, val rect: Rect, val seen: Rect, val scroll: SemanticsNode?, val text: String, val layout: TextLayoutResult?, val press: Boolean, val order: Int)
    private val found = LinkedHashMap<String, MutableList<String>>()       // a fault, and where it was seen
    private var views = 0
    private var device: JSONObject? = null
    private fun fault(where: String, what: String) { found.getOrPut(what) { mutableListOf() }.add(where) }

    @Test fun go() {
        org.robolectric.shadows.ShadowChoreographer.setPaused(true)       // a frame comes only when the clock moves. Otherwise an animation without an end never lets idle() return
        org.robolectric.shadows.ShadowChoreographer.setFrameDelay(java.time.Duration.ofMillis(40))
        val (part, parts) = (System.getProperty("molt.part") ?: "0/1").split("/").map { it.toInt() }
        val quick = System.getProperty("molt.quick") == "1"
        // phones with every display size, split screen, a cover screen, foldables, tablets, a desktop window
        val sizes = listOf("320x640", "412x906", "906x412", "1148x812", "360x780", "440x956", "380x420", "320x480", "640x320", "780x360", "480x1040", "560x812", "600x960", "690x760", "760x690", "812x1148", "820x380", "960x600", "1000x640", "1280x800", "1600x900", "2560x1300").take(if (quick) 4 else 99)
        val texts = if (quick) listOf(1f, 2f) else listOf(1f, .85f, 1.15f, 1.3f, 1.5f, 2f)
        sizes.flatMap { z -> texts.map { z to it } }.filter { (z, t) -> System.getenv("MOLT_ONLY")?.let { it == "$z $t" } != false }.filterIndexed { i, _ -> i % parts == part }.forEach { (z, t) -> window(z, t) }
        File(System.getProperty("molt.out")!!, "layout-$part.json").writeText(JSONObject().put("looked_at", views).put("problems", JSONObject(found.mapValues { (_, v) -> JSONArray(v.distinct()) })).toString(1))
        println("measured $views views, ${found.size} problems")
    }

    private fun window(size: String, text: Float) {
        val (w, h) = size.split("x").map { it.toInt() }
        RuntimeEnvironment.setQualifiers("w${w}dp-h${h}dp-${if (w > h) "land" else "port"}-night-${if (minOf(w, h) > 600) "xhdpi" else "xxhdpi"}")
        RuntimeEnvironment.setFontScale(text)
        val c = Robolectric.buildActivity(MainActivity::class.java)
        val s = (RuntimeEnvironment.getApplication() as App).store
        c.setup(); idle(300)
        val root = compose(c.get().window.decorView)!!
        val at = "$size text $text"
        settle(root); look(root, "splash $at", 0)
        var n = 0; while (s.opening && n++ < 200) { Thread.sleep(5); idle(50) }
        s.sheet = ""; s.connected = true; device = JSONObject(File(System.getProperty("molt.answers")!!, "device.json").readText()); s.device = device; s.known = true
        s.readApps(); idle(900)
        for (name in STATES) { runCatching { state(s, name) }.onFailure { fault(at, "$name could not be shown: $it") }; settle(root); act(root, name); settle(root); look(root, "$name $at", if (name.startsWith("apps")) 5 else 1); clear(s); idle(200) }
        c.pause().stop().destroy(); println("done $at")
    }

    /** Opens what is folded on a page. */
    private fun act(root: RootForTest, name: String) {
        fun press(times: Int = 1, wanted: (String) -> Boolean) = nodes(root).filter { it.press && wanted(it.node.config.getOrNull(SemanticsActions.OnClick)?.label ?: it.text) }.take(times).forEach { it.node.config.getOrNull(SemanticsActions.OnClick)?.action?.invoke(); idle(60) }
        fun button(text: String) { val all = nodes(root); all.firstOrNull { it.text == text && it.layout != null }?.let { t -> var p: SemanticsNode? = t.node; while (p != null && p.config.getOrNull(SemanticsActions.OnClick) == null) p = p.parent; p?.config?.getOrNull(SemanticsActions.OnClick)?.action?.invoke(); idle(400) } }
        when (name) {
            "tweaks open" -> press(99) { it.startsWith("Details of") }
            "apps open" -> press(3) { it.startsWith("Details of") }
            "help open" -> press(99) { t -> t.isNotEmpty() && t !in listOf("Manual", "Tools", "About", "Clear") && t !in NAMES }
            "setup open" -> press(1) { it.startsWith("Turn on Wireless") }
            "extras rule" -> button("New rule")
            "extras app" -> button("Add an app")
        }
    }

    private fun clear(s: Store) { s.device = device; s.sheet = ""; s.testState = ""; s.run = ""; s.toast = ""; s.fatal = ""; s.opening = false; s.connected = true; s.known = true; s.sel.clear(); s.query = ""; s.managed = null; s.trust = null; s.getting.clear() }

    // ---------------------------------------------------------------- the checks
    private fun look(root: RootForTest, where: String, scrolls: Int) {
        views++
        if (System.getenv("MOLT_DUMP")?.toRegex()?.matches(where) == true) nodes(root).forEach { println("${it.rect} ${it.scroll?.id} ${it.press} ${it.text.take(50)}") }
        check(root, where)
        repeat(scrolls) { n ->      // long lists make their rows only when they are on the screen
            nodes(root).mapNotNull { it.node.config.getOrNull(SemanticsActions.ScrollBy)?.action }.forEach { it.invoke(0f, if (n == scrolls - 1) 900000f else 1500f) }
            settle(root); check(root, where)
        }
        // A page that still grows when it scrolls, such as the open manual, is not at its end after the first try.
        if (scrolls > 0) for (n in 1..8) {
            val short = nodes(root).filter { x -> x.node.config.getOrNull(SemanticsProperties.VerticalScrollAxisRange)?.let { it.value() < it.maxValue() - 1 } == true }
            if (short.isEmpty()) break
            short.mapNotNull { it.node.config.getOrNull(SemanticsActions.ScrollBy)?.action }.forEach { it.invoke(0f, 900000f) }; settle(root)
        }
        // the last text of a page has to come up above the bar that floats over it
        val all = nodes(root); val big = all.filter { it.node.config.getOrNull(SemanticsProperties.VerticalScrollAxisRange) != null }
        val bar = all.lastOrNull { it.press && it.node.config.getOrNull(SemanticsActions.OnClick)?.label == "Setup" && it.scroll == null }?.takeIf { s -> all.any { it.press && it.scroll == null && it.node.config.getOrNull(SemanticsActions.OnClick)?.label == "Home" && kotlin.math.abs(it.rect.top - s.rect.top) < 9 } }
        if (bar != null && all.none { it.node.config.getOrNull(SemanticsActions.OnClick)?.label == "Close" }) for (b in big) all.filter { it.scroll?.id == b.node.id && it.layout != null }.maxByOrNull { it.rect.bottom }?.let { if (it.rect.bottom > bar.rect.top + 2) fault(where, "the bar covers the end of the page: ${it.text.take(50)}") }
    }

    private fun check(root: RootForTest, where: String) {
        if (nodes(root).count { it.layout != null && it.text !in NAMES } < 1) fault(where, "${where.substringBefore(" ")}: the page is empty")
        val top = root.semanticsOwner.rootSemanticsNode; val wide = top.size.width.toFloat(); val high = top.size.height.toFloat(); val dp = root.density.density
        var all = nodes(root)
        val veil = all.indexOfFirst { it.press && it.node.config.getOrNull(SemanticsActions.OnClick)?.label == "Close" }       // under a sheet, only the sheet counts
        if (veil >= 0) all = all.drop(veil + 1)
        val view = where.substringBefore(" ")
        for (n in all) {
            val r = n.rect; val short = n.text.replace("\n", " ").take(60)
            if (n.layout != null && n.text.isNotBlank()) {
                val l = n.layout
                val dots = (0 until l.lineCount).any { l.isLineEllipsized(it) }
                if (dots) { if (!(n.text.length > 28 && l.layoutInput.maxLines == 1 && (view == "apps" || view == "toast"))) fault(where, "$view: shortened text \"$short\"") }      // a row of the list shows the start of the description, and its details show all of it
                else if (l.multiParagraph.height > l.size.height + 2 || (0 until l.lineCount).any { l.getLineRight(it) - l.getLineLeft(it) > l.size.width + 2 }) fault(where, "$view: cut text \"$short\"")
                for (i in 0 until l.lineCount - 1) { val e = l.getLineEnd(i); val t = l.layoutInput.text.text; if (e in 1 until t.length && latin(t[e - 1]) && latin(t[e])) { val word = t.substring(0, e).takeLastWhile { !it.isWhitespace() } + t.substring(e).takeWhile { !it.isWhitespace() }; if (word.none { it in "._/:-" } && word.length < 28) fault(where, "$view: broken word \"$word\"") } }
                if (r.width < 14 * dp && n.text.length > 3) fault(where, "$view: no room for \"$short\"")
            }
            if ((n.layout != null || n.press) && r.width > 0) {
                if (r.left < -1.5f || r.right > wide + 1.5f) fault(where, "$view: outside the window at the side: \"$short\"")
                if (n.scroll == null && (r.top < -1.5f || r.bottom > high + 1.5f)) fault(where, "$view: outside the window: \"$short\"")
                if (!n.seen.isEmpty && n.seen.width < r.width - 2f && r.left >= 0 && r.right <= wide) fault(where, "$view: cut at the side: \"$short\"")
            }
            if (n.node.config.getOrNull(SemanticsProperties.VerticalScrollAxisRange) != null && r.height > 1 && r.height < 110 * dp && n.node.config.getOrNull(SemanticsProperties.VerticalScrollAxisRange)!!.maxValue() > 0) fault(where, "$view: only ${(r.height / dp).toInt()} dp to scroll in")
        }
        val texts = all.filter { it.layout != null && it.text.isNotBlank() }; val keys = all.filter { it.press }
        if (view != "toast") for (list in listOf(texts, keys)) for (i in list.indices) for (j in i + 1 until list.size) {
            val a = list[i]; val b = list[j]
            if (a.scroll?.id != b.scroll?.id || !a.rect.overlaps(b.rect) || over(a.node, b.node) || over(b.node, a.node)) continue
            val x = a.rect.intersect(b.rect)
            if (x.width > 2 * dp && x.height > 3 * dp && !(floats(a) xor floats(b))) fault(where, "$view: ${if (list === texts) "text" else "control"} \"${a.text.take(30)}\" lies on \"${b.text.take(30)}\"")
        }
    }

    /** The bar and the message at the lower edge float over pages that do not scroll. */
    private fun floats(n: N): Boolean { var p: SemanticsNode? = n.node; while (p != null) { if ((p.config.getOrNull(SemanticsActions.OnClick)?.label ?: "") in NAMES) return true; p = p.parent }; return false }
    private fun latin(c: Char) = c in 'a'..'z' || c in 'A'..'Z' || c.isDigit()
    private fun over(a: SemanticsNode, b: SemanticsNode): Boolean { var p = b.parent; while (p != null) { if (p.id == a.id) return true; p = p.parent }; return false }

    private fun nodes(root: RootForTest): List<N> {
        val out = ArrayList<N>()
        fun walk(n: SemanticsNode, scroll: SemanticsNode?) {
            if (!n.layoutInfo.isPlaced) return      // a list keeps rows that left the screen, to use them again
            val c = n.config
            val text = c.getOrNull(SemanticsProperties.Text)?.joinToString(" ") { it.text } ?: c.getOrNull(SemanticsProperties.EditableText)?.text ?: c.getOrNull(SemanticsProperties.ContentDescription)?.joinToString(" ") ?: c.getOrNull(SemanticsActions.OnClick)?.label ?: ""
            val got = ArrayList<TextLayoutResult>(); c.getOrNull(SemanticsActions.GetTextLayoutResult)?.action?.invoke(got)
            val p = n.positionInRoot
            out.add(N(n, Rect(p.x, p.y, p.x + n.size.width, p.y + n.size.height), n.boundsInRoot, scroll, text, got.firstOrNull(), c.getOrNull(SemanticsActions.OnClick) != null, out.size))
            val inner = if (c.getOrNull(SemanticsProperties.VerticalScrollAxisRange) != null) n else scroll
            n.children.forEach { walk(it, inner) }
        }
        walk(root.semanticsOwner.unmergedRootSemanticsNode, null)
        return out
    }
    private fun compose(v: View): RootForTest? = if (v is RootForTest) v else if (v is ViewGroup) (0 until v.childCount).firstNotNullOfOrNull { compose(v.getChildAt(it)) } else null
    /** Waits until nothing moves any more, because two pages are on the screen while one replaces the other. */
    private fun settle(root: RootForTest) {
        var before = emptyList<Rect>(); var same = 0
        for (i in 0 until 40) { Thread.sleep(2); repeat(3) { idle(60); root.measureAndLayoutForTest() }; val now = nodes(root).map { it.rect }; if (now == before) { if (++same == 3) return } else same = 0; before = now }
    }
    private fun idle(ms: Long) = ShadowLooper.idleMainLooper(ms, java.util.concurrent.TimeUnit.MILLISECONDS)

    companion object {
        val NAMES = listOf("Home", "Device", "Apps", "Tweaks", "Repair", "Undo", "Setup", "Help", "About")
        val STATES = listOf("home", "newhome", "home connected", "device", "device new", "apps", "apps open", "apps none", "apps chosen", "review", "review going", "review failed", "review restart", "review wait", "review done", "tweaks", "tweaks open", "extras", "extras rule", "extras app", "get", "get busy", "repair", "repair found", "undo", "undo empty", "setup", "nosetup", "setup open", "log", "help", "help open", "tools", "about",
            "intro1", "intro2", "intro3", "intro ready", "keyboard", "lift", "managed", "managed company", "trust", "test", "testing", "test restart", "test wait", "test stopped", "tested", "fatal", "toast")
    }
}

/** Brings the app into a state. "Shots" draws it, and "Layout" measures it. */
fun state(s: Store, name: String) {
    fun json(t: String) = JSONObject(t)
    fun steps() { s.testSteps.clear(); listOf("Connecting" to "ok", "ROM, settings and all apps" to "ok", "Silence, limit, suspend, turn off, uninstall" to "fail").forEach { (n, x) -> s.testSteps.add(JSONObject().put("name", n).put("state", x).put("note", if (x == "fail") "The device disconnected." else "")) }; s.testResult = JSONObject().put("failed", JSONArray(listOf("Silence"))).put("file", "a.zip") }
    fun test(now: String) { s.page = "tools"; steps(); s.testState = now; s.testLine = "The app Weather with a long name does not turn on again"; s.sheet = "test" }
    fun run(now: String) { s.makeReview(); s.page = "review"; ShadowLooper.idleMainLooper(300, java.util.concurrent.TimeUnit.MILLISECONDS); s.run = now; s.total = 2; s.at = 1 }
    when (name) {
        "splash" -> { s.page = "home"; s.opened() }
        "intro1", "intro2", "intro3" -> { s.connected = false; s.page = "home"; s.intro(name.last() - '1') }
        "intro ready" -> { s.page = "home"; s.intro(2) }
        "newhome" -> { s.connected = false; s.known = false; s.page = "home" }
        "home connected" -> { s.device = JSONObject(s.device.toString()).put("ready", false); s.page = "home" }
        "device new" -> { s.connected = false; s.device = null; s.page = "device" }
        "log" -> { s.log.clear(); repeat(40) { s.log.add("12-31 07:54:37.277 12587 12589 I adb     : pm disable-user --user 0 com.example.a.long.package.name.$it") }; s.page = "log" }
        "extras", "extras rule", "extras app" -> s.page = "extras"
        "tools", "about" -> s.page = name
        "help", "help open" -> { s.page = "apps"; s.help() }
        "apps open" -> s.go("apps")
        "apps none" -> { s.go("apps"); s.query = "nothing has this name" }
        "apps chosen" -> { s.go("apps"); s.pickLevel(3) }
        "review" -> { s.pickLevel(2); s.makeReview() }
        "review going" -> { s.pickLevel(2); run("going") }
        "review failed" -> { s.pickLevel(2); run("stopped"); s.review?.optJSONArray("items").objects().forEach { s.statusOf[it.getString("package")] = "failed" } }
        "review restart" -> run("restart")
        "review wait" -> { run("wait"); s.review = null }
        "review done" -> { run("done"); s.result = json("""{"good":12,"bad":[{"name":"App with a long name for a test","notes":["The device refused the change and kept the app on."]}],"other":[{"name":"Another app with a long name","text":"The ROM refuses to turn this app off. Molt limits it in its place."}],"checks":["Unlock with PIN","Camera","Calls in both directions and the message app"]}""") }
        "tweaks open" -> s.go("tweaks")
        "get busy" -> { s.go("get"); ShadowLooper.idleMainLooper(200, java.util.concurrent.TimeUnit.MILLISECONDS); s.official.take(6).forEach { s.getting[it.getString("id")] = "100%" } }
        "repair found" -> { s.page = "repair"; s.drift = json("""{"never":false,"items":[{"package":"com.heytap.browser","name":"Browser with a long name of the maker","action":"mute"},{"package":"com.heytap.market","name":"App Market","action":"disable"}],"new":[{"name":"Clone Phone"},{"name":"Theme Store"}]}""") }
        "undo empty" -> { s.page = "undo"; s.history = emptyList() }
        "setup open" -> { s.connected = false; s.page = "setup" }
        "nosetup" -> { s.connected = false; s.page = "setup" }
        "keyboard" -> { s.page = "apps"; s.sheet = name; s.loadBoards() }
        "lift" -> { s.page = "apps"; s.lifting = s.locked.first { it.optBoolean("lift") }; s.sheet = "lift" }
        "managed", "managed company" -> { s.page = "setup"; s.managed = json("""{"package":"com.example.owner.with.a.long.name","company":"","yours":${name == "managed"}}"""); s.sheet = "managed" }
        "trust" -> { s.page = "get"; s.trust = json("""{"release":{"name":"Fossify Gallery","version":"6.2.6"},"check":{"certificate":"${"ab".repeat(32)}","package":"org.example.a.long.package.name"}}"""); s.sheet = "trust" }
        "test" -> { test(""); s.testSteps.clear() }
        "testing" -> test("going"); "test restart" -> test("restart"); "test wait" -> test("wait"); "test stopped" -> test("stopped"); "tested" -> test("done")
        "fatal" -> { s.fatal = "The file catalog.json could not be read: Expecting value: line 1 column 1 (char 0)"; s.opening = true }
        "toast" -> { s.go("apps"); s.pickLevel(3); s.say("The device is ready, but it refuses limits. Open the Developer options", true) }
        else -> s.go(name)
    }
}
