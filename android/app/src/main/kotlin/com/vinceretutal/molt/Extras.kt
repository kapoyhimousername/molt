package com.vinceretutal.molt

import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.media.AudioManager
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.os.BatteryManager
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.provider.Settings
import android.service.quicksettings.TileService
import android.util.Log
import android.view.Gravity
import android.view.MotionEvent
import android.view.WindowManager
import android.widget.TextView
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.OutputStream
import java.net.InetAddress
import java.net.Socket
import java.security.SecureRandom
import java.util.Calendar
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import kotlin.concurrent.thread

/** One rule: when something happens, do something. "back" restores the old value when the state ends. */
data class Rule(val id: Long, val on: Boolean, val whenIs: String, val value: String, val todo: String, val to: String, val back: Boolean) {
    fun json(): JSONObject = JSONObject().put("id", id).put("on", on).put("when", whenIs).put("value", value).put("do", todo).put("to", to).put("back", back)
    companion object { fun of(o: JSONObject) = Rule(o.getLong("id"), o.getBoolean("on"), o.getString("when"), o.text("value"), o.getString("do"), o.text("to"), o.optBoolean("back")) }
}

/** What the user chose for the extras, kept in one file. */
class Extras(private val app: App) {
    private val file = File(app.filesDir, "extras.json")
    private val o = runCatching { JSONObject(file.readText()) }.getOrDefault(JSONObject())

    var counter by mutableStateOf(o.optBoolean("counter"))
        private set
    var circle by mutableStateOf(o.optBoolean("circle"))
        private set
    var rates by mutableStateOf(pairs(o.optJSONObject("rates")))
        private set
    var together by mutableStateOf(o.optJSONArray("together").strings())
        private set
    var rules by mutableStateOf(o.optJSONArray("rules").objects().map(Rule::of))
        private set
    /** Values that were there before an extra changed them. They are written back when the extra ends. */
    val old = ConcurrentHashMap(pairs(o.optJSONObject("old")))
    var state by mutableStateOf("off")   // off, starting, on, no wifi, failed
    var circleFault by mutableStateOf("")   // why Circle to Search did not open the last time

    val used get() = counter || circle || rates.isNotEmpty() || rules.any { it.on }

    private fun pairs(j: JSONObject?): Map<String, String> = j?.keys()?.asSequence()?.associateWith { j.getString(it) } ?: emptyMap()

    /** Writes a second file first, so that an end of the app in the middle never leaves half a file. */
    @Synchronized
    fun save() {
        val part = File(file.path + ".part")
        part.writeText(JSONObject().put("counter", counter).put("circle", circle).put("rates", JSONObject(rates)).put("together", JSONArray(together)).put("rules", JSONArray(rules.map { it.json() })).put("old", JSONObject(old.toMap())).toString())
        part.renameTo(file)
    }

    /** The service runs only while at least one extra is on. */
    private fun changed() { save(); if (used) ExtrasService.start(app) else ExtrasService.stop(app) }

    fun useCounter(on: Boolean) { counter = on; changed() }
    fun useCircle(on: Boolean) { circle = on; circleFault = ""; changed() }
    fun rate(pkg: String, hertz: String?) { rates = if (hertz == null) rates - pkg else rates + (pkg to hertz); changed() }
    fun put(r: Rule) { rules = if (rules.any { it.id == r.id }) rules.map { if (it.id == r.id) r else it } else rules + r; changed() }
    fun remove(r: Rule) { rules = rules.filter { it.id != r.id }; changed() }
    /** The app-op TAKE_AUDIO_FOCUS decides whether an app may pause the sound of others. */
    fun playTogether(pkg: String, on: Boolean) {
        thread {
            val r = app.host.shell.let { if (it.reconnect()) it.exec("cmd appops set --user 0 $pkg TAKE_AUDIO_FOCUS ${if (on) "ignore" else "default"}", 20000) else null }
            app.mainExecutor.execute {
                if (r?.code == 0) { together = if (on) (together + pkg).distinct() else together - pkg; save() } else app.store.say("The device did not accept the change", true)
            }
        }
    }
}

/** The connection to the helper that runs as the shell user. It starts the helper over ADB when it does not answer. */
class HelperLink(private val app: App, private val heard: (JSONObject) -> Unit, private val lost: () -> Unit) {
    private val prefs = app.getSharedPreferences("helper", Context.MODE_PRIVATE)
    private var socket: Socket? = null
    private var out: OutputStream? = null
    private val waits = ConcurrentHashMap<Int, java.util.concurrent.ArrayBlockingQueue<Pair<Int, String>>>()
    private var next = 1

    /** The secret that both sides prove to know. It is made once and handed to the helper over ADB. */
    private fun key() = prefs.getString("key", null) ?: Key.sign(ByteArray(32).also { SecureRandom().nextBytes(it) }, "key").also { prefs.edit().putString("key", it).commit() }

    /** "on", "no wifi" or "failed". Called from a worker thread. */
    @Synchronized
    fun open(): String {
        if (socket?.isConnected == true) return "on"
        if (talk(prefs.getInt("port", 0))) return "on"
        val shell = app.host.shell
        if (!shell.reconnect()) return "no wifi"
        val port = 20000 + SecureRandom().nextInt(30000)
        val apk = app.applicationInfo.sourceDir
        shell.exec("pkill -f '^molt-helper'", 10000)
        // setsid takes the helper out of the session of this command, so it goes on when the command and the connection end.
        shell.exec("mkdir -p /data/local/tmp/molt; MOLT_KEY=${key()} CLASSPATH='$apk' setsid app_process /system/bin --nice-name=molt-helper com.vinceretutal.molt.Helper $port </dev/null >/data/local/tmp/molt/helper.log 2>&1 &", 10000)
        for (n in 0 until 20) { Thread.sleep(300); if (talk(port)) { prefs.edit().putInt("port", port).apply(); return "on" } }
        Log.w("Molt", "helper: " + String(shell.exec("cat /data/local/tmp/molt/helper.log", 10000).out).take(2000))
        return "failed"
    }

    /** Connects to a helper that runs already. Both sides prove that they know the key before anything else is said, because every app can open this port. */
    private fun talk(port: Int): Boolean {
        if (port == 0) return false
        return try {
            val s = Socket(InetAddress.getByName("127.0.0.1"), port)
            s.soTimeout = 3000
            val from = s.getInputStream().bufferedReader(); val to = s.getOutputStream()
            val key = key().toByteArray(); val mine = Key.nonce(); val theirs = from.readLine() ?: return false
            to.write((Key.sign(key, "app$theirs") + "\n$mine\n").toByteArray())
            if (!Key.same(from.readLine() ?: "", Key.sign(key, "helper$mine"))) { s.close(); return false }
            s.soTimeout = 0; socket = s; out = to
            thread(isDaemon = true) {
                runCatching { while (true) { val d = JSONObject(from.readLine() ?: break); if (d.has("id")) waits.remove(d.getInt("id"))?.offer(d.getInt("code") to d.getString("out")) else heard(d) } }
                socket = null; out = null; runCatching { s.close() }; waits.keys.toList().forEach { waits.remove(it)?.offer(1 to "") }; lost()
            }
            true
        } catch (_: Exception) { false }
    }

    /** Android forbids network traffic on the main thread, also inside the device, so one thread writes everything in order. */
    private val writer = Executors.newSingleThreadExecutor()
    /** Sends a request without waiting for an answer. */
    fun tell(o: JSONObject): Boolean {
        val t = out ?: return false
        writer.execute { runCatching { t.write((o.toString() + "\n").toByteArray()); t.flush() }.onFailure { Log.w("Molt", "helper link", it) } }
        return true
    }

    /** The exit code and the text of a command, or null when the helper is gone. */
    fun run(command: String) = ask(JSONObject().put("do", "run").put("command", command))

    /** Sends a request and waits for its answer. */
    fun ask(o: JSONObject): Pair<Int, String>? {
        val id = synchronized(this) { next++ }
        val wait = java.util.concurrent.ArrayBlockingQueue<Pair<Int, String>>(1).also { waits[id] = it }
        if (!tell(o.put("id", id))) { waits.remove(id); return null }
        return wait.poll(20, java.util.concurrent.TimeUnit.SECONDS)
    }

    fun close() { runCatching { socket?.close() }; writer.shutdown() }
}

/** Runs the extras that the user turned on: watches what happens, and changes the values. */
class ExtrasService : Service() {
    private val main = Handler(Looper.getMainLooper())
    private val work = Executors.newSingleThreadExecutor()
    private lateinit var link: HelperLink
    private val extras get() = molt.extras
    private var front = ""
    private val active = HashSet<Long>()           // rules whose state holds now
    private var pill: TextView? = null
    private var fps: Int? = null
    private var heat: Double? = null
    private var charge = -1
    private var plugged = false
    private var wifi = false
    private var tries = 0

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        running = this
        getSystemService(NotificationManager::class.java).createNotificationChannel(NotificationChannel("extras", "Extras", NotificationManager.IMPORTANCE_MIN).apply { setShowBadge(false) })
        startForeground(9, Notification.Builder(this, "extras").setSmallIcon(R.drawable.icon_line).setContentTitle("Extras of Molt are on")
            .setContentIntent(PendingIntent.getActivity(this, 4, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)).setOngoing(true).build())
        link = HelperLink(molt, { d -> main.post { heard(d) } }, {
            main.post { if (running === this) { extras.state = "starting"; main.postDelayed({ connect() }, 3000) } }
            Unit
        })
        val filter = IntentFilter(Intent.ACTION_BATTERY_CHANGED).apply { addAction(Intent.ACTION_SCREEN_OFF); addAction(Intent.ACTION_USER_PRESENT); addAction(ALARM) }
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(events, filter, RECEIVER_NOT_EXPORTED) else @Suppress("UnspecifiedRegisterReceiverFlag") registerReceiver(events, filter)
        getSystemService(ConnectivityManager::class.java).registerNetworkCallback(NetworkRequest.Builder().addTransportType(NetworkCapabilities.TRANSPORT_WIFI).build(), network)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, id: Int): Int { connect(); return START_STICKY }

    override fun onDestroy() {
        running = null
        unregisterReceiver(events)
        getSystemService(ConnectivityManager::class.java).unregisterNetworkCallback(network)
        hide()
        main.removeCallbacksAndMessages(null)
        extras.state = "off"
        // Everything goes back to what it was, and the helper ends.
        work.execute { extras.old.keys.toList().forEach { restore(it) }; link.tell(JSONObject().put("do", "stop")); Thread.sleep(300); link.close() }
        work.shutdown()
        super.onDestroy()
    }

    /** Tries to reach the helper, in the worker thread. */
    private fun connect() { work.execute(::reach) }

    private fun reach() {
        if (running !== this) return
        main.post { if (extras.state != "on") extras.state = "starting" }
        val got = link.open()
        main.post {
            extras.state = got
            if (got == "on") { tries = 0; ready() } else if (got == "failed" && tries++ < 5) main.postDelayed({ connect() }, 15000L * tries)
        }
    }

    /** Also called after each change of the choice. */
    private fun ready() {
        val gestures = extras.rules.filter { it.on && it.whenIs == "gesture" }.map { it.value }.toMutableSet()
        if (extras.circle) gestures.add("hold")
        link.tell(JSONObject().put("do", "watch").put("app", extras.rates.isNotEmpty() || extras.rules.any { it.on && it.whenIs == "app" }).put("fps", extras.counter).put("heat", extras.counter)
            .put("touch", JSONArray(gestures - "power2")).put("power", "power2" in gestures))
        work.execute {
            // Android stops an app in the background sooner or later when nobody asks it not to.
            link.run("cmd deviceidle whitelist +$packageName; cmd appops set --user 0 $packageName RUN_ANY_IN_BACKGROUND allow; cmd appops set --user 0 $packageName SYSTEM_ALERT_WINDOW allow")
            if (extras.circle || extras.rules.any { it.on && it.todo == "circle" }) assistant() else { restore("assistant"); restore("voice_interaction_service"); restore("assist_structure_enabled"); restore("assist_screenshot_enabled") }
            if (extras.rates.isEmpty()) { restore("peak_refresh_rate"); restore("min_refresh_rate") }
            if ("power2" in gestures) change("camera_double_tap_power_gesture_disabled", "1") else restore("camera_double_tap_power_gesture_disabled")
            main.post { if (extras.counter) show() else hide(); judge(); alarm(); val on = active.toSet(); work.execute { extras.old.keys.filter { it.startsWith("rule:") && it.removePrefix("rule:").toLong() !in on }.forEach { restore(it) } } }
        }
    }

    /** What the helper reports: the app on the screen, the frame rate, the temperature, a gesture. */
    private fun heard(d: JSONObject) {
        when {
            d.has("app") -> { front = d.getString("app"); val hertz = extras.rates[front]; work.execute { refresh(hertz) }; judge() }
            d.has("fps") -> { fps = d.getInt("fps"); draw() }
            d.has("heat") -> { heat = d.getDouble("heat"); draw() }
            d.has("touch") -> { val g = d.getString("touch"); val hit = extras.rules.filter { it.on && it.whenIs == "gesture" && it.value == g }; if (hit.isNotEmpty()) hit.forEach { act(it) } else if (g == "hold" && extras.circle) circle() }
        }
    }

    /**
     * Opens Circle to Search. From the tile, the panel of the quick settings has to close first.
     *
     * Android shows a session only while a voice service runs. ColorOS leaves the setting of that service empty, and empties it again at each restart,
     * although the Google app is the assistant (OnePlus Pad Pro, ColorOS 17, 2027-01-01: "No active implementation"). So a refusal sets it again and
     * waits up to 4 seconds until Android has started the service.
     */
    fun circle(panel: Boolean = false) {
        work.execute {
            if (panel) { link.run("cmd statusbar collapse"); Thread.sleep(400) }
            fun open() = link.ask(JSONObject().put("do", "circle"))?.second
            var got = open()
            var taken = true
            if (got == "no service") {
                taken = assistant()
                for (n in 0 until 10) { if (!taken || got != "no service") break; Thread.sleep(400); got = open() }
            }
            if (got == null) { main.post { fault("The helper of the extras does not answer. Open Molt and look at Extras") }; return@execute }
            val why = Circle.why(got, got == "ok" || google(), taken)
            if (why.isNotEmpty()) Log.w("Molt", "circle: $got")
            main.post { if (why.isEmpty()) extras.circleFault = "" else fault(why) }
        }
    }

    /** The message of the store shows only inside Molt, and the user is in another app when a gesture fails. The page Extras keeps the reason. */
    private fun fault(text: String) {
        extras.circleFault = text
        if (MainActivity.visible) molt.store.say(text, true) else android.widget.Toast.makeText(this, text, android.widget.Toast.LENGTH_LONG).show()
    }

    // ---------------------------------------------------------------- values that are remembered and restored
    private val places = mapOf("peak_refresh_rate" to "system", "min_refresh_rate" to "system", "camera_double_tap_power_gesture_disabled" to "secure", "voice_interaction_service" to "secure", "assist_structure_enabled" to "secure", "assist_screenshot_enabled" to "secure")

    /** Writes a value and remembers the one from before, once. A second change must not overwrite the first old value. */
    private fun change(key: String, value: String) {
        val ns = places.getValue(key)
        val now = link.run("settings get $ns $key")?.second?.trim() ?: return
        if (now == value) return
        if (extras.old.putIfAbsent(key, now) == null) extras.save()
        link.run("settings put $ns $key $value")
    }

    /** Writes the remembered value back and forgets it only after the device accepted it. */
    private fun restore(key: String) {
        val old = extras.old[key] ?: return
        val command = when {
            key == "assistant" && (old == "null" || old.isEmpty()) -> "cmd role remove-role-holder --user 0 android.app.role.ASSISTANT ${Circle.GOOGLE}"
            key == "assistant" -> if (old.matches(NAME)) "cmd role add-role-holder --user 0 android.app.role.ASSISTANT $old" else "true"
            key.startsWith("rule:") -> old
            old == "null" || old.isEmpty() -> "settings delete ${places.getValue(key)} $key"
            else -> "settings put ${places.getValue(key)} $key '${old.replace("'", "")}'"
        }
        if (link.run(command)?.first == 0) { extras.old.remove(key); extras.save() }
    }

    /** The refresh rate for the app on the screen, or the old one. */
    private fun refresh(hertz: String?) { if (hertz == null) { restore("peak_refresh_rate"); restore("min_refresh_rate") } else { change("peak_refresh_rate", "$hertz.0"); change("min_refresh_rate", "$hertz.0") } }

    /** Whether the Google app is installed and turned on. */
    private fun google() = link.run("pm list packages --user 0 -e ${Circle.GOOGLE}")?.second?.lines()?.any { it.trim() == "package:${Circle.GOOGLE}" } != false

    /** Circle to Search needs the Google app as the assistant and as the voice service. Returns whether the device kept both. */
    private fun assistant(): Boolean {
        if (!google()) { main.post { extras.circleFault = Circle.why("no service", there = false, taken = false) }; return false }
        var now = link.run("cmd role get-role-holders --user 0 android.app.role.ASSISTANT")?.second?.trim() ?: return false
        // Android 12 answers "Unknown command", and that text was kept as the old assistant. The setting names the app there.
        if (now.isNotEmpty() && !now.lines().first().matches(NAME)) now = link.run("settings get secure assistant")?.second?.trim()?.substringBefore("/") ?: return false
        if (Circle.GOOGLE !in now) { if (extras.old.putIfAbsent("assistant", now.lines().first()) == null) extras.save(); link.run("cmd role add-role-holder --user 0 android.app.role.ASSISTANT ${Circle.GOOGLE}") }
        change("assist_structure_enabled", "1"); change("assist_screenshot_enabled", "1")
        fun service() = link.run("settings get secure voice_interaction_service")?.second?.trim() ?: ""
        if (service().startsWith(Circle.GOOGLE + "/")) return true
        change("voice_interaction_service", Circle.SERVICE)
        return service().startsWith(Circle.GOOGLE + "/")
    }

    // ---------------------------------------------------------------- rules
    private val events = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) {
            when (i.action) {
                Intent.ACTION_BATTERY_CHANGED -> { charge = i.getIntExtra(BatteryManager.EXTRA_LEVEL, -1) * 100 / i.getIntExtra(BatteryManager.EXTRA_SCALE, 100).coerceAtLeast(1); plugged = i.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0) != 0 }
                Intent.ACTION_SCREEN_OFF -> dark = true
                Intent.ACTION_USER_PRESENT -> dark = false
                ALARM -> alarm()
            }
            judge()
        }
    }
    private var dark = false
    private val network = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(n: Network) { main.post { wifi = true; if (extras.state != "on") connect() else judge() } }
        override fun onLost(n: Network) { main.post { wifi = false; judge() } }
    }

    /** Whether the state of a rule is true now. */
    private fun holds(r: Rule): Boolean = when (r.whenIs) {
        "app" -> front == r.value
        "charging" -> plugged
        "battery" -> charge in 0..(r.value.toIntOrNull() ?: 20) && !plugged
        "wifi" -> wifi
        "locked" -> dark
        "time" -> Clock.inside(r.value, Calendar.getInstance().run { get(Calendar.HOUR_OF_DAY) * 60 + get(Calendar.MINUTE) })
        else -> false
    }

    /** Finds the rules whose state began or ended. */
    private fun judge() {
        if (extras.state != "on" || charge < 0) return
        for (r in extras.rules) {
            val now = r.on && holds(r)
            if (now && active.add(r.id)) act(r) else if (!now && active.remove(r.id) && r.back) work.execute { restore("rule:${r.id}") }
        }
        active.retainAll(extras.rules.map { it.id }.toSet())
    }

    /** Does what a rule says, and notes the old value first when the rule goes back. */
    private fun act(r: Rule) {
        if (r.todo == "circle") { circle(); return }
        if (r.todo == "open") { packageManager.getLaunchIntentForPackage(r.to)?.component?.let { c -> work.execute { link.run("am start --user 0 -n '${c.flattenToString().replace("$", "\\$")}'") } }; return }
        val command = Actions.command(r.todo, r.to) ?: return
        work.execute {
            if (r.back && r.whenIs != "gesture") Actions.present(r.todo) { link.run(it)?.second?.trim() }?.let { old -> if (extras.old.putIfAbsent("rule:${r.id}", old) == null) extras.save() }
            link.run(command)
        }
    }

    /** Wakes the service at the next minute that begins or ends a time rule. */
    private fun alarm() {
        val alarms = getSystemService(AlarmManager::class.java)
        val intent = PendingIntent.getBroadcast(this, 5, Intent(ALARM).setPackage(packageName), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val now = Calendar.getInstance(); val minute = now.get(Calendar.HOUR_OF_DAY) * 60 + now.get(Calendar.MINUTE)
        val wait = extras.rules.filter { it.on && it.whenIs == "time" }.mapNotNull { Clock.next(it.value, minute) }.minOrNull()
        alarms.cancel(intent)
        if (wait != null) alarms.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, System.currentTimeMillis() + wait * 60_000L - now.get(Calendar.SECOND) * 1000L + 1000, intent)
    }

    // ---------------------------------------------------------------- the small field with the frame rate
    private fun show() {
        if (pill != null || !Settings.canDrawOverlays(this)) return
        val dp = resources.displayMetrics.density
        val place = getSharedPreferences("field", MODE_PRIVATE)
        val v = TextView(this).apply {
            setTextColor(0xFFFFFFFF.toInt()); textSize = 12f; setPadding((10 * dp).toInt(), (4 * dp).toInt(), (10 * dp).toInt(), (4 * dp).toInt()); fontFeatureSettings = "tnum"
            background = GradientDrawable().apply { cornerRadius = 14 * dp; setColor(0xB3101214.toInt()); setStroke((1 * dp).toInt(), 0x40FFFFFF) }
        }
        val p = WindowManager.LayoutParams(-2, -2, WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN, PixelFormat.TRANSLUCENT).apply { gravity = Gravity.TOP or Gravity.START; x = place.getInt("x", (12 * dp).toInt()); y = place.getInt("y", (40 * dp).toInt()); title = "Molt frame rate" }
        var dx = 0f; var dy = 0f
        @Suppress("ClickableViewAccessibility")
        v.setOnTouchListener { _, e ->  // the field can be dragged to another place
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { dx = p.x - e.rawX; dy = p.y - e.rawY }
                MotionEvent.ACTION_MOVE -> { p.x = (e.rawX + dx).toInt(); p.y = (e.rawY + dy).toInt(); getSystemService(WindowManager::class.java).updateViewLayout(v, p) }
                MotionEvent.ACTION_UP -> place.edit().putInt("x", p.x).putInt("y", p.y).apply()
            }
            true
        }
        runCatching { getSystemService(WindowManager::class.java).addView(v, p); pill = v; draw() }.onFailure { Log.w("Molt", "overlay", it) }
    }
    private fun draw() { pill?.text = listOfNotNull(fps?.let { "$it fps" }, heat?.let { "%.0f °C".format(it) }).joinToString("   ").ifEmpty { "Measuring" } }
    private fun hide() { pill?.let { runCatching { getSystemService(WindowManager::class.java).removeView(it) } }; pill = null }

    companion object {
        private const val ALARM = "com.vinceretutal.molt.ALARM"
        private val NAME = Regex("[A-Za-z0-9_]+(\\.[A-Za-z0-9_]+)+")
        var running: ExtrasService? = null
        fun start(c: Context) { running?.let { it.connect(); return }; runCatching { c.startForegroundService(Intent(c, ExtrasService::class.java)) }.onFailure { Log.w("Molt", "extras", it) } }
        fun stop(c: Context) { c.stopService(Intent(c, ExtrasService::class.java)) }
    }
}

/** What a rule can do, as a command of the shell, and how the present value is written back. */
object Actions {
    val ALL: List<Triple<String, String, List<Pair<String, String>>>> = listOf(
        Triple("circle", "Open Circle to Search", emptyList()), Triple("open", "Open an app", emptyList()),
        Triple("sound", "Sound", listOf("NORMAL" to "Ring", "VIBRATE" to "Vibrate", "SILENT" to "Silent")), Triple("dnd", "Do not disturb", onOff), Triple("dark", "Dark mode", onOff),
        Triple("saver", "Battery saver", onOff), Triple("wifi", "Wi-Fi", onOff), Triple("data", "Mobile data", onOff), Triple("bluetooth", "Bluetooth", onOff),
        Triple("rate", "Refresh rate", listOf("60" to "60 Hz", "90" to "90 Hz", "120" to "120 Hz", "144" to "144 Hz")), Triple("volume", "Media volume", listOf("0" to "0%", "25" to "25%", "50" to "50%", "75" to "75%", "100" to "100%")),
        Triple("media", "Music", listOf("85" to "Play or pause", "87" to "Next title", "88" to "Previous title")), Triple("press", "Press a key", listOf("120" to "Screenshot", "223" to "Screen off", "3" to "Home", "187" to "Recent apps")))
    private val onOff get() = listOf("on" to "On", "off" to "Off")

    fun command(what: String, to: String): String? {
        val on = to == "on"
        return when (what) {
            "sound" -> "cmd audio set-ringer-mode ${to.takeIf { it in listOf("NORMAL", "VIBRATE", "SILENT") } ?: return null}"
            "dnd" -> "cmd notification set_dnd ${if (on) "priority" else "off"}"
            "dark" -> "cmd uimode night ${if (on) "yes" else "no"}"
            "saver" -> "cmd power set-mode ${if (on) 1 else 0}"
            "wifi" -> "svc wifi ${if (on) "enable" else "disable"}"
            "data" -> "svc data ${if (on) "enable" else "disable"}"
            "bluetooth" -> "svc bluetooth ${if (on) "enable" else "disable"}"
            "rate" -> { val n = to.toIntOrNull() ?: return null; "settings put system peak_refresh_rate $n.0; settings put system min_refresh_rate $n.0" }
            "volume" -> { val n = to.toIntOrNull()?.coerceIn(0, 100) ?: return null; "m=\$(cmd audio get-max-volume 3 | grep -oE '[0-9]+' | tail -1); cmd audio set-volume 3 \$((m * $n / 100))" }
            "media", "press" -> "input keyevent ${to.toIntOrNull() ?: return null}"
            else -> null
        }
    }

    /** The command that brings back what the device has now. */
    fun present(what: String, ask: (String) -> String?): String? {
        fun number(key: String): String? = ask("settings get global $key")
        return when (what) {
            "sound" -> number("mode_ringer")?.let { mapOf("0" to "SILENT", "1" to "VIBRATE", "2" to "NORMAL")[it] }?.let { command(what, it) }
            "dnd" -> number("zen_mode")?.let { command(what, if (it == "0" || it == "null") "off" else "on") }
            "dark" -> ask("cmd uimode night")?.substringAfter(": ")?.trim()?.takeIf { it in listOf("yes", "no", "auto") }?.let { "cmd uimode night $it" }
            "saver" -> number("low_power")?.let { command(what, if (it == "1") "on" else "off") }
            "wifi" -> number("wifi_on")?.let { command(what, if (it == "0") "off" else "on") }
            "data" -> number("mobile_data")?.let { command(what, if (it == "0") "off" else "on") }
            "bluetooth" -> number("bluetooth_on")?.let { command(what, if (it == "0") "off" else "on") }
            "rate" -> listOf("peak_refresh_rate", "min_refresh_rate").map { it to ask("settings get system $it") }.takeIf { l -> l.all { it.second != null } }
                ?.joinToString("; ") { (k, v) -> if (Regex("[0-9.]+").matches(v!!)) "settings put system $k $v" else "settings delete system $k" }
            "volume" -> ask("cmd audio get-stream-volume 3 | grep -oE '[0-9]+' | tail -1")?.toIntOrNull()?.let { "cmd audio set-volume 3 $it" }
            else -> null
        }
    }
}

/** Times of day as "22:30-07:00", in minutes. */
object Clock {
    private fun parts(span: String): Pair<Int, Int>? = span.split("-").mapNotNull { t -> val p = t.split(":").mapNotNull { it.trim().toIntOrNull() }; if (p.size == 2 && p[0] in 0..23 && p[1] in 0..59) p[0] * 60 + p[1] else null }.takeIf { it.size == 2 }?.let { it[0] to it[1] }
    fun valid(span: String) = parts(span)?.let { it.first != it.second } == true
    fun inside(span: String, now: Int): Boolean { val (a, b) = parts(span) ?: return false; return if (a < b) now in a until b else now >= a || now < b }
    fun next(span: String, now: Int): Int? { val (a, b) = parts(span) ?: return null; return listOf(a, b).minOf { (it - now + 1440) % 1440 }.let { if (it == 0) 1 else it } }
}

/** The extras start again after a restart of the device. */
class BootReceiver : BroadcastReceiver() {
    override fun onReceive(c: Context, i: Intent) { if (i.action == Intent.ACTION_BOOT_COMPLETED || i.action == Intent.ACTION_MY_PACKAGE_REPLACED) if (c.molt.extras.used) ExtrasService.start(c) }
}

/** A tile in the quick settings that opens Circle to Search. */
class CircleTile : TileService() {
    override fun onClick() {
        val s = ExtrasService.running
        if (s == null || !molt.extras.circle) { molt.extras.useCircle(true); android.widget.Toast.makeText(this, "Circle to Search is on now. Tap the tile again to open it", android.widget.Toast.LENGTH_LONG).show(); return }
        // The panel closes first, so that the search sees the app behind it.
        s.circle(panel = true)
    }
}
