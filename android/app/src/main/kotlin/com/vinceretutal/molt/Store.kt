package com.vinceretutal.molt

import android.content.Intent
import android.provider.Settings
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.json.JSONArray
import org.json.JSONObject

fun JSONArray?.objects(): List<JSONObject> = if (this == null) emptyList() else List(length()) { getJSONObject(it) }
fun JSONArray?.strings(): List<String> = if (this == null) emptyList() else List(length()) { getString(it) }
fun JSONObject.text(key: String): String = if (isNull(key)) "" else optString(key)

/** One app of the list. */
data class Item(val pkg: String, val name: String, val does: String, val lose: String, val group: String, val level: Int, val action: String, val options: List<String>,
                val careful: String, val needs: String, val refuse: String, val note: String, val evidence: String, val state: String, val by: String, val twin: Boolean, val local: String, val free: String, val freeId: String, val lift: Boolean, val page: String)

/** What the screens show, and what they ask the engine to do. */
class Store(private val app: App) {
    /** What happens with the answer of a request. */
    class Wait(val done: (Any?) -> Unit, val wrong: (String) -> Unit, val name: String)

    private val waits = HashMap<Int, Wait>()
    private var next = 1
    val busy = mutableStateMapOf<String, Boolean>()

    /** "opening" is the splash screen, and "booted" says that the engine answered. What depends on the engine has to ask for "booted". */
    var opening by mutableStateOf(true)
    private var booted = false
    private var splashOver = false
    private val splash = android.os.Handler(android.os.Looper.getMainLooper())      // not "clock", because watch() clears that one
    var known by mutableStateOf(false)              // a device was set up once
    var fatal by mutableStateOf("")
    val boot = mutableStateMapOf<String, Pair<String, String>>()
    var version by mutableStateOf("")
    var page by mutableStateOf("home")
    private var sheetNow by mutableStateOf("")
    /** What floats over the page. However the introduction is closed, it counts as seen and does not open by itself again. */
    var sheet: String get() = sheetNow; set(v) { if (sheetNow == "intro" && v != "intro") kept.edit().putBoolean("onboarded", true).apply(); sheetNow = v }
    var introStep by mutableIntStateOf(0)
    fun intro(step: Int) { introStep = step; sheet = "intro" }
    var toast by mutableStateOf("")
    var toastBad by mutableStateOf(false)

    var connected by mutableStateOf(false)
    var device by mutableStateOf<JSONObject?>(null)
    var pictures = JSONObject()
    var guide by mutableStateOf<List<JSONObject>>(emptyList())
    var after by mutableStateOf<List<String>>(emptyList())
    var works by mutableStateOf<List<String>>(emptyList())
    val marked = mutableStateMapOf<String, Boolean>()
    var wantPairing by mutableStateOf(false)
    var managed by mutableStateOf<JSONObject?>(null)

    var apps by mutableStateOf<List<Item>>(emptyList())
    var locked by mutableStateOf<List<JSONObject>>(emptyList())
    var titles = JSONObject()
    var prompt = ""
    val sel = mutableStateMapOf<String, String>()
    var level by mutableIntStateOf(1)
    var query by mutableStateOf("")
    var phase by mutableStateOf("")

    var review by mutableStateOf<JSONObject?>(null)
    var run by mutableStateOf("")                    // "", going, restart, done, stopped
    var total by mutableIntStateOf(0)
    var at by mutableIntStateOf(0)
    val statusOf = mutableStateMapOf<String, String>()
    var result by mutableStateOf<JSONObject?>(null)
    var unfinished by mutableStateOf("")
    private var restarted = false

    var history by mutableStateOf<List<JSONObject>?>(null)
    var drift by mutableStateOf<JSONObject?>(null)
    var tweaks by mutableStateOf<List<JSONObject>>(emptyList())
    var sets by mutableStateOf<List<JSONObject>>(emptyList())
    var official by mutableStateOf<List<JSONObject>>(emptyList())
    var boards by mutableStateOf<JSONObject?>(null)
    var trust by mutableStateOf<JSONObject?>(null)
    val log = mutableStateListOf<String>()
    val logcat = mutableStateListOf<String>()       // the log of Android, while the page Log shows it
    var manual by mutableStateOf<List<JSONObject>>(emptyList())
    private var chapters = JSONObject()             // page -> chapter
    var helpAt by mutableStateOf("")

    // What the user chose in About. It stays on the device.
    private val kept = app.getSharedPreferences("look", android.content.Context.MODE_PRIVATE)
    var colors by mutableStateOf(kept.getString("colors", "auto")!!)
    var glass by mutableStateOf(kept.getBoolean("glass", true))
    fun useColors(v: String) { colors = v; kept.edit().putString("colors", v).apply() }
    fun useGlass(v: Boolean) { glass = v; kept.edit().putBoolean("glass", v).apply() }

    val ready get() = connected && device?.optBoolean("ready") == true
    val kind get() = if (device?.text("form") == "tablet") "tablet" else "phone"

    /** A short message at the lower edge. */
    fun say(text: String, bad: Boolean = false) { if (opening && fatal.isEmpty()) { held = text to bad; return }; toast = text.lineSequence().first(); toastBad = bad }
    private var held: Pair<String, Boolean>? = null     // a message from the time of the splash screen. It appears afterwards

    /** Asks the engine. The answer arrives later in arrived(). */
    fun call(name: String, data: JSONObject = JSONObject(), wrong: ((String) -> Unit)? = null, done: (Any?) -> Unit = {}) {
        val id = next++
        waits[id] = Wait(done, wrong ?: { say(it, true) }, name)
        busy[name] = true
        app.host.call(name, id, data.toString())
    }

    /** Everything that the engine sends: answers, log lines, progress. */
    fun arrived(kind: String, text: String) {
        val d = JSONObject(text)
        when (kind) {
            "reply" -> waits.remove(d.getInt("id"))?.let { w ->
                busy.remove(w.name)
                if (d.getBoolean("ok")) w.done(d.opt("data")) else w.wrong(d.optString("data"))
            }
            "log" -> { val to = if (d.optString("source") == "logcat") logcat else log; to.addAll(d.getString("line").split("\n")); if (to.size > 3000) to.removeRange(0, to.size - 2500) }
            "test" -> if (d.has("name")) { val i = testSteps.indexOfFirst { it.getString("name") == d.getString("name") }; if (i < 0) testSteps.add(d) else testSteps[i] = d } else testLine = d.optString("text")
            "download" -> getting[d.getString("id")] = "${100 * d.getLong("now") / d.getLong("whole").coerceAtLeast(1)}%"
            "imported" -> imported(d, "The PC sent what it learned")       // SyncProvider took a file of the PC
            "boot" -> boot[d.getString("name")] = d.getString("state") to d.getString("text")
            "phase" -> { phase = d.getString("name"); if (run == "going" && phase in listOf("restart", "check")) at = total }
            "plan" -> if (run == "going") { total = d.getInt("total"); at = 0; statusOf.clear() }
            "item" -> if (run == "going") { at = d.getInt("index"); statusOf[d.getString("package")] = d.optString("status", "done") }
        }
    }

    // ---------------------------------------------------------------- start, connection, setup
    /** The screen of the app was made. The splash screen shows at each start, but not over a run or a test that the user comes back to. */
    fun opened() {
        if (booted && (run.isNotEmpty() || testState.isNotEmpty())) return
        opening = true; splashShown()
    }
    /** Counts 3 seconds. Window calls it again with the first picture, so that the time does not start before the user sees something. */
    fun splashShown() { splashOver = false; splash.removeCallbacksAndMessages(null); splash.postDelayed({ splashOver = true; closeOpening() }, 3000) }
    private fun closeOpening() {
        if (!opening || !booted || !splashOver) return
        opening = false
        if (!kept.getBoolean("onboarded", false) && !known && run.isEmpty() && testState.isEmpty() && sheet.isEmpty()) intro(0)
        held?.let { say(it.first, it.second) }; held = null
    }

    fun begin() = call("boot", wrong = { fatal = it }) {
        val d = it as JSONObject
        version = d.getString("version")
        pictures = d.getJSONObject("pictures")
        connected = d.getJSONObject("connection").getString("state") != "none"
        d.optJSONObject("unfinished")?.let { u -> restarted = u.getBoolean("restarted"); if (u.has("test")) openTest = u.getString("test") else unfinished = u.getString("run") }
        d.optJSONObject("device")?.let { x -> useDevice(x) } ?: loadGuide()
        call("help") { val h = it as JSONObject; manual = h.getJSONArray("chapters").objects(); chapters = h.getJSONObject("pages") }
        known = d.optBoolean("known") || ready
        booted = true
        resume()
        closeOpening()
    }

    /** Goes on with a run that the restart interrupted. */
    private fun resume(): Boolean {
        if (openTest.isNotEmpty()) {
            page = "tools"; sheet = "test"
            if (!restarted) testState = "restart" else if (connected) finishTest() else { turnOn = 4; testState = "wait"; watch(true) }
            return true
        }
        if (unfinished.isEmpty()) return false
        if (!restarted) { run = "restart"; page = "review"; review = JSONObject().put("run", unfinished).put("items", JSONArray()).put("total", 1) } else if (connected) finish(unfinished) else { turnOn = 4; run = "wait"; page = "review"; review = null }
        return true
    }

    private fun useDevice(d: JSONObject) { device = d; connected = true; if (d.optBoolean("ready")) known = true; loadGuide() }

    fun loadGuide() = call("setup", JSONObject().put("brand", device?.text("brand") ?: brand()).put("locale", app.resources.configuration.locales[0].toLanguageTag())) {
        val g = it as JSONObject
        guide = g.getJSONArray("steps").objects()
        after = g.getJSONArray("after").strings()
        works = g.getJSONArray("works").strings()
    }

    private fun brand() = when (android.os.Build.MANUFACTURER.lowercase()) { "oneplus", "oppo", "realme" -> "oplus"; "vivo" -> "vivo"; "xiaomi" -> "xiaomi"; "samsung" -> "samsung"; else -> "any" }

    /** Also called each time the app comes to the front, because the user may come back from the Settings. */
    fun look() {
        if (!booted || run == "going" || testState == "going" || looking) return
        looking = true
        Thread {
            val shell = app.host.shell
            // The restart turns Wireless debugging off, and Android ignores the switch until Wi-Fi is connected. So it is switched on here again,
            // with a pause that leaves time to answer the question of Android, and only a few times, so that a refusal counts.
            if (!shell.debugging() && turnOn > 0 && onWifi() && System.currentTimeMillis() - turned > 25_000) { turnOn--; turned = System.currentTimeMillis(); shell.allowWifiDebugging() }
            val on = shell.debugging() && app.host.reconnect()
            app.mainExecutor.execute {
                looking = false
                debugging = app.host.shell.debugging()
                val was = connected
                connected = on
                if (on && (!was || device == null)) call("device") { useDevice(it as JSONObject); if (run == "" || run == "wait") resume() }
            }
        }.start()
    }
    private var turnOn = 0          // how often look() may still turn Wireless debugging on
    private var turned = 0L
    private fun onWifi(): Boolean { val c = app.getSystemService(android.net.ConnectivityManager::class.java); @Suppress("DEPRECATION") return c.allNetworks.any { c.getNetworkCapabilities(it)?.hasTransport(android.net.NetworkCapabilities.TRANSPORT_WIFI) == true } }

    /** The buttons Connect and Connect again. */
    fun connectNow() { turnOn = 4; turned = 0; if (!onWifi()) say("Connect to Wi-Fi first", true); watch(true) }

    var debugging by mutableStateOf(false)
    private var looking = false
    private var again = 0
    private val clock = android.os.Handler(android.os.Looper.getMainLooper())

    /** After a restart, Wi-Fi needs some seconds. So Molt tries a few times while it is on the screen. */
    fun watch(on: Boolean) {
        clock.removeCallbacksAndMessages(null)
        if (!on) return
        again = 0
        val step = object : Runnable { override fun run() { if (connected || again++ > if (run == "wait" || testState == "wait") 40 else 5) return; look(); clock.postDelayed(this, 7000) } }
        step.run()
        if (connected) look()
    }

    fun paired() { app.mainExecutor.execute { say("Paired"); marked["pair"] = true; look() } }

    /** The state of a setup step, read from the device where that is possible. */
    fun stepState(id: String): String = when (id) {
        "unlock" -> if (connected || debugging || Settings.Global.getInt(app.contentResolver, Settings.Global.DEVELOPMENT_SETTINGS_ENABLED, 0) == 1) "done" else "open"
        "wireless" -> if (connected || debugging) "done" else "open"
        "pair" -> if (connected) "done" else "open"
        "limits" -> when (device?.text("limits")) { "accepted" -> "done"; "refused" -> "bad"; else -> if (marked[id] == true) "done" else "open" }
        else -> if (ready) "done" else "open"
    }
    val current get() = guide.firstOrNull { stepState(it.getString("id")) != "done" }?.getString("id") ?: ""

    fun doctor(done: () -> Unit = {}) = call("doctor") { checked(it as JSONObject); done() }
    fun checked(d: JSONObject) {
        d.optJSONArray("managed")?.let { managed = it.getJSONObject(0); sheet = "managed"; return }
        if (sheet == "managed") sheet = ""
        useDevice(d.getJSONObject("device"))
        if (device?.text("limits") == "refused") say("The device is ready, but it refuses limits", true) else say("${device?.text("name")} is ready")
    }

    fun openDeveloperOptions() {
        val i = Intent(Settings.ACTION_APPLICATION_DEVELOPMENT_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        runCatching { app.startActivity(i) }.onFailure { runCatching { app.startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } }
    }

    fun openSettings() { app.startActivity(Intent(Settings.ACTION_DEVICE_INFO_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }

    /** Opens a page and loads what it shows. Pages that need a device lead to Setup without one. */
    fun go(p: String) {
        if (run == "going" || run == "restart") { say("Molt is still working"); return }
        if (testState in listOf("going", "restart", "wait")) { say("The test is still running"); sheet = "test"; return }
        if (run == "wait") run = ""
        if (p in listOf("apps", "tweaks", "repair", "undo") && !ready) { say(if (connected) "Finish the setup first" else "Molt is not connected"); page = "setup"; return }
        if (run != "") { run = ""; review = null }
        if (p == "help") { help(); return }
        if (p == "about") { about(); return }
        if (p == "get" && page != "get") beforeGet = page
        page = p
        when (p) {
            "apps" -> if (apps.isEmpty() && busy["check"] != true) readApps()
            "undo" -> { history = null; call("history") { history = (it as JSONArray).objects() } }
            "repair" -> { drift = null; call("repair_check") { drift = it as JSONObject } }
            "tweaks" -> { if (sets.isEmpty()) call("tweak_sets") { sets = (it as JSONArray).objects() }; if (tweaks.isEmpty()) call("tweaks") { tweaks = (it as JSONArray).objects() } }
            "get" -> if (official.isEmpty()) call("official") { official = (it as JSONArray).objects() }
        }
    }

    // ---------------------------------------------------------------- help, files
    /** Opens the manual at the chapter for the page that is on the screen. */
    fun help() { helpAt = chapters.optString(page); aside("help") }
    fun tools() = aside("tools")
    fun about() = aside("about")
    private fun aside(p: String) { sheet = ""; if (page !in listOf("help", "tools", "about")) before = page; page = p }
    var before = "home"
    var beforeGet = "home"

    /** The engine writes into a private file, and that file goes to the place that the user picked. */
    private fun save(command: String, data: JSONObject, to: android.net.Uri, said: (Any?) -> String) {
        val file = java.io.File(app.cacheDir, "out-$command")
        call(command, data.put("path", file.path)) { d ->
            Thread {
                val fault = runCatching { app.contentResolver.openOutputStream(to, "wt")!!.use { out -> file.inputStream().use { it.copyTo(out) } } }.exceptionOrNull()
                file.delete()
                app.mainExecutor.execute { if (fault == null) say(said(d)) else say("The file could not be written: ${fault.message}", true) }
            }.start()
        }
    }
    fun share(to: android.net.Uri, own: Boolean) = save("share", JSONObject().put("own", own), to) { val n = (it as JSONObject).optInt("new_apps"); if (n == 1) "Saved with 1 unknown app" else "Saved with $n unknown apps" }
    /** An export of any other installation, or a device test. */
    fun importData(from: android.net.Uri) {
        val file = java.io.File(app.cacheDir, "in-data.zip")
        runCatching { app.contentResolver.openInputStream(from)!!.use { i -> file.outputStream().use { i.copyTo(it) } } }.onFailure { say("The file could not be read: ${it.message}", true); return }
        call("import_data", JSONObject().put("path", file.path), wrong = { file.delete(); say(it, true) }) { file.delete(); imported(it as JSONObject, "") }
    }
    private fun imported(d: JSONObject, start: String) {
        val names = d.optJSONArray("names").strings().joinToString(", "); val n = d.optInt("entries")
        if (d.optInt("new") == 0) { if (start.isEmpty()) say("Molt has this data already"); return }
        say(start.ifEmpty { "Imported: ${names.ifEmpty { "no device" }}" } + if (n > 0) ", with $n new " + (if (n == 1) "description" else "descriptions") else "")
        if (n > 0 && apps.isNotEmpty()) call("apps") { takeApps(it as JSONObject) }
    }

    // ---------------------------------------------------------------- the device test
    var testState by mutableStateOf("")              // "", going, restart, wait, done, stopped
    val testSteps = mutableStateListOf<JSONObject>()
    var testLine by mutableStateOf("")
    var testResult by mutableStateOf<JSONObject?>(null)
    private var openTest = ""                        // the test whose second half waits for the restart
    fun startTest(restart: Boolean) {
        testSteps.clear(); testLine = ""; testResult = null; testState = "going"; WorkService.start(app)
        call("test", JSONObject().put("changes", true).put("restart", restart), wrong = { testState = "stopped"; testLine = it; WorkService.stop(app) }) { tested(it as JSONObject) }
    }
    private fun tested(d: JSONObject) {
        WorkService.stop(app); testResult = d; apps = emptyList()
        if (d.optBoolean("open")) { openTest = d.getString("id"); restarted = false; testState = "restart" } else { openTest = ""; testState = "done" }
    }
    private fun finishTest() {
        val id = openTest; openTest = ""; testState = "going"
        call("test_finish", JSONObject().put("id", id), wrong = { testState = "stopped"; testLine = it }) { tested(it as JSONObject) }
    }
    fun saveTest(to: android.net.Uri) = save("test_save", JSONObject().put("id", testResult!!.getString("id")).put("device_id", testResult!!.getString("device_id")), to) { sheet = ""; testState = ""; "Saved" }

    var lifting by mutableStateOf<JSONObject?>(null)  // the locked app that the sheet asks about
    fun lift(pkg: String) = call("lift", JSONObject().put("package", pkg)) { val keep = sel.toMap(); takeApps(it as JSONObject); sel.clear(); sel.putAll(keep); level = -1; sheet = ""; query = pkg; say("Allowed. It is under Unknown apps now") }

    fun saveState(to: android.net.Uri) = save("export", JSONObject(), to) { "Saved" }
    fun useState(from: android.net.Uri) {
        val file = java.io.File(app.cacheDir, "in-state")
        runCatching { app.contentResolver.openInputStream(from)!!.use { i -> file.outputStream().use { i.copyTo(it) } } }.onFailure { say("The file could not be read: ${it.message}", true); return }
        val go = { call("import", JSONObject().put("path", file.path)) {
            val d = it as JSONObject; val take = d.getJSONObject("choices"); file.delete()
            sel.clear(); take.keys().forEach { p -> sel[p] = take.getString(p) }; level = -1; page = "apps"
            say("${take.length()} changes selected. ${d.getJSONArray("skipped").length()} apps are not on this device or protected.")
        } }
        if (apps.isNotEmpty()) go() else { page = "apps"; call("check") { takeApps(it as JSONObject); go() } }
    }

    // ---------------------------------------------------------------- apps
    fun readApps() { page = "apps"; call("check") { takeApps(it as JSONObject) } }

    /** Takes over a new list of apps and selects the low level. */
    fun takeApps(d: JSONObject) {
        apps = d.getJSONArray("apps").objects().map { a ->
            Item(a.getString("package"), a.getString("name"), a.text("does"), a.text("lose"), a.getString("group"), a.getInt("level"), a.text("action"), a.getJSONArray("options").strings(), a.text("careful"), a.text("needs"),
                a.text("refuse"), a.text("note"), a.text("evidence"), a.text("state"), a.text("by"), a.optBoolean("twin"), a.text("local"), a.text("free"), a.text("free_id"), a.optBoolean("lift"), a.text("page"))
        }
        locked = d.getJSONArray("locked").objects()
        titles = d.getJSONObject("titles")
        prompt = d.getString("prompt")
        pickLevel(1)
    }

    /** Selects what belongs to a level. Apps with a warning, own apps and unknown apps are never part of it. */
    fun pickLevel(n: Int) {
        level = n
        val want = apps.filter { it.level in 1..n && it.options.isNotEmpty() && it.needs.isEmpty() && it.state == "on" }.associate { it.pkg to it.action }
        sel.keys.filter { it !in want }.forEach { sel.remove(it) }
        sel.putAll(want)
    }

    /** One switch. The level then counts as an own choice. */
    fun choose(pkg: String, action: String?) { if (action == null) sel.remove(pkg) else sel[pkg] = action; level = -1 }

    // ---------------------------------------------------------------- the run
    fun makeReview() {
        review = null; run = ""; page = "review"
        call("review", JSONObject().put("choices", JSONObject(sel.toMap())), wrong = { page = "apps"; say(it, true) }) { review = it as JSONObject }
    }

    /** Starts the run. The service keeps the app alive when the user leaves it. */
    fun apply() {
        val id = review!!.getString("run")
        run = "going"; total = review!!.getInt("total"); at = 0; phase = "changes"
        WorkService.start(app)
        call("apply", JSONObject().put("run", id), wrong = { run = "stopped"; WorkService.stop(app); say(it, true) }) { run = "restart"; unfinished = id; restarted = false; WorkService.stop(app) }
    }

    /** Ends the app too. begin() finds the run again and goes on. */
    fun restart() { restarted = true; call("restart") }

    /** The check after the restart. */
    fun finish(id: String) {
        run = "going"; page = "review"; total = 1; at = 1; phase = "check"; review = JSONObject().put("run", id).put("items", JSONArray()).put("total", 1)
        call("finish", JSONObject().put("run", id), wrong = { run = "restart"; unfinished = id; say(it, true) }) {
            result = it as JSONObject; run = "done"; unfinished = ""; sel.clear(); apps = emptyList()
            call("device") { d -> useDevice(d as JSONObject) }
        }
    }

    /** Brings apps back. */
    fun undo(packages: List<String>) = call("undo", JSONObject().put("packages", JSONArray(packages))) {
        val d = it as JSONObject
        history = d.getJSONArray("history").objects(); apps = emptyList()
        val failed = d.getJSONArray("failed").objects()
        if (failed.isNotEmpty()) say(failed[0].getString("why"), true) else say(if (packages.size == 1) "Undone" else "${packages.size} changes undone")
    }

    /** Makes the approved changes again that an update undid. */
    fun repair() { run = "going"; page = "review"; total = drift!!.getJSONArray("items").length(); at = 0; phase = "changes"; review = JSONObject().put("run", "").put("items", JSONArray()).put("total", total)
        call("repair", wrong = { run = ""; page = "repair"; say(it, true) }) { unfinished = (it as JSONObject).getString("run"); if (unfinished.isEmpty()) { run = ""; page = "device" } else { restarted = false; run = "restart" } } }

    // ---------------------------------------------------------------- tweaks and other apps
    fun tweak(id: String, value: String) = call("tweak", JSONObject().put("id", id).put("value", value)) {
        val d = it as JSONObject
        tweaks = tweaks.map { t -> if (t.getString("id") == id) JSONObject(t.toString()).put("now", d.opt("now")).put("mine", d.getString("status") == "done" || t.optBoolean("mine")) else t }
        if (d.getString("status") !in listOf("done", "already")) say(d.getJSONArray("notes").strings().firstOrNull() ?: "The device kept the old value", true)
    }

    fun useSet(s: JSONObject) = call("tweak_set", JSONObject().put("id", s.getString("id"))) {
        val d = it as JSONObject
        tweaks = d.getJSONArray("tweaks").objects()
        val failed = d.getJSONArray("failed").strings(); val n = d.getJSONArray("done").length()
        if (failed.isNotEmpty()) say("The $kind refused ${failed.joinToString(" and ")}", true) else say("${s.getString("name")}: " + if (n == 1) "1 tweak is set" else "$n tweaks are set")
    }

    fun undoTweak(id: String) = call("tweak_undo", JSONObject().put("id", id)) { tweaks = (it as JSONObject).getJSONArray("tweaks").objects() }

    val getting = mutableStateMapOf<String, String>()
    /** Loads an app of another developer. Its signature is checked before anything is installed. */
    fun getOfficial(id: String) {
        getting[id] = "Loading"
        call("official_get", JSONObject().put("id", id), wrong = { getting.remove(id); say(it, true) }) {
            val d = it as JSONObject
            if (d.getJSONObject("check").getBoolean("confirm")) { getting.remove(id); trust = d; sheet = "trust" } else putOfficial(d, "")
        }
    }

    fun putOfficial(d: JSONObject, accept: String) {
        val id = d.getJSONObject("release").getString("id")
        getting[id] = "Installing"
        call("official_install", JSONObject().put("id", id).put("apk", d.getString("apk")).put("accept", accept), wrong = { getting.remove(id); say(it, true) }) {
            getting.remove(id); say("Installed"); call("official") { l -> official = (l as JSONArray).objects() }
        }
    }

    fun loadBoards() { boards = null; call("keyboards") { boards = it as JSONObject } }
}
