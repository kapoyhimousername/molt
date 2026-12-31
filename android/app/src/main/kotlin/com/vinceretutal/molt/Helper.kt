package com.vinceretutal.molt

import android.os.Binder
import android.os.Bundle
import android.os.IBinder
import android.os.Parcel
import android.os.SystemClock
import org.json.JSONArray
import org.json.JSONObject
import java.io.DataInputStream
import java.io.FileInputStream
import java.io.OutputStream
import java.lang.reflect.Proxy
import java.net.InetAddress
import java.net.ServerSocket
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec
import kotlin.concurrent.thread
import kotlin.system.exitProcess

/**
 * The part of the extras that runs as the shell user, started over ADB with app_process from the APK of Molt.
 * It reads which app is open, the frame rate and the touch screen, and runs the commands of the app.
 * Only the app can talk to it: both sides prove that they know the key that ADB handed over.
 */
object Helper {
    private var out: OutputStream? = null
    private var watch = JSONObject()
    private var front = ""
    private var task = -1
    private val fps = Fps()
    private val work = Executors.newCachedThreadPool()

    /** Starts as the shell user through app_process, without an installation. The arguments are the port, and the key comes in a variable, because other apps can read arguments. */
    @JvmStatic
    fun main(args: Array<String>) {
        val key = System.getenv("MOLT_KEY")?.toByteArray() ?: exitProcess(2)
        val apk = java.io.File(System.getenv("CLASSPATH") ?: "")
        val server = ServerSocket(args[0].toInt(), 1, InetAddress.getByName("127.0.0.1"))
        println("ready")
        Executors.newSingleThreadScheduledExecutor().scheduleWithFixedDelay({ runCatching { if (!apk.exists()) exitProcess(0); look() }.onFailure { complain("open app", it) } }, 500, 700, TimeUnit.MILLISECONDS)
        while (true) runCatching {
            server.accept().use { s ->
                s.soTimeout = 5000
                val from = s.getInputStream().bufferedReader(); val to = s.getOutputStream()
                val mine = Key.nonce()
                to.write("$mine\n".toByteArray())
                val answer = from.readLine() ?: return@use; val theirs = from.readLine() ?: return@use
                if (!Key.same(answer, Key.sign(key, "app$mine"))) return@use
                to.write((Key.sign(key, "helper$theirs") + "\n").toByteArray())
                s.soTimeout = 0
                out = to; front = ""
                while (true) { val line = from.readLine() ?: break; runCatching { take(JSONObject(line)) }.onFailure { complain("request", it) } }
            }
            out = null; watch = JSONObject(); fps.follow(-1); Buttons.wanted(emptySet(), false)
        }
    }

    /** Each kind of fault goes into the log once. The methods of Android's services are looked up in the public interface, because the class behind it is hidden. */
    private val told = HashSet<String>()
    private fun complain(what: String, e: Throwable) { val text = "$what: ${e.cause ?: e}"; if (synchronized(told) { told.add(text) }) println(text) }

    /** Sends one line to the app. */
    private fun tell(o: JSONObject) { val t = out ?: return; synchronized(this) { runCatching { t.write((o.toString() + "\n").toByteArray()); t.flush() } } }

    private fun take(d: JSONObject) {
        when (d.getString("do")) {
            "watch" -> { watch = d; front = ""; if (!d.optBoolean("fps")) fps.follow(-1); val g = d.optJSONArray("touch") ?: JSONArray(); Buttons.wanted(List(g.length()) { g.getString(it) }.toSet(), d.optBoolean("power")) }
            "run" -> work.execute { val (code, text) = run(d.getString("command")); tell(JSONObject().put("id", d.getInt("id")).put("code", code).put("out", text)) }
            "circle" -> work.execute { tell(JSONObject().put("id", d.getInt("id")).put("code", 0).put("out", circle())) }
            "stop" -> exitProcess(0)
        }
    }

    /** One command as the shell user. */
    private fun run(command: String): Pair<Int, String> = try {
        val p = ProcessBuilder("sh", "-c", command).redirectErrorStream(true).start()
        p.outputStream.close()
        val text = p.inputStream.bufferedReader().readText()
        p.waitFor() to text.take(20000)
    } catch (e: Exception) { 1 to (e.message ?: "") }

    private var beat = 0
    private fun look() {
        if (out == null || !(watch.optBoolean("app") || watch.optBoolean("fps") || watch.optBoolean("heat"))) return
        val (pkg, id) = top() ?: return
        if (pkg != front) { front = pkg; tell(JSONObject().put("app", pkg)) }
        if (watch.optBoolean("fps")) { if (id != task) { task = id; fps.follow(id) }; fps.value?.let { tell(JSONObject().put("fps", it)) } }
        if (watch.optBoolean("heat") && beat++ % 6 == 0) heat()?.let { tell(JSONObject().put("heat", it.toDouble())) }
    }

    private fun service(name: String, type: String): Any {
        val binder = Class.forName("android.os.ServiceManager").getMethod("getService", String::class.java).invoke(null, name) as IBinder
        return Class.forName("$type\$Stub").getMethod("asInterface", IBinder::class.java).invoke(null, binder)!!
    }

    private val tasks by lazy { service("activity_task", "android.app.IActivityTaskManager") }
    private fun top(): Pair<String, Int>? {
        val m = Class.forName("android.app.IActivityTaskManager").methods.firstOrNull { it.name == "getFocusedRootTaskInfo" || it.name == "getFocusedStackInfo" } ?: return null
        val info = m.invoke(tasks) ?: return null
        val name = info.javaClass.getField("topActivity").get(info) as? android.content.ComponentName ?: return null
        val id = runCatching { info.javaClass.getField("taskId").getInt(info) }.getOrDefault(-1)
        return name.packageName to id
    }

    /** The temperature under the surface in degrees, as the maker reports it. */
    private fun heat(): Float? = Regex("mValue=([0-9.]+), mType=3,").find(run("dumpsys thermalservice").second.substringAfter("Current temperatures from HAL"))?.groupValues?.get(1)?.toFloatOrNull()

    /**
     * Opens Circle to Search of the Google app: the assistant session, with the entry that Google's own launcher uses.
     * Returns "ok", "no service" (Android runs no voice service, so it cannot show a session), "off" (Google says that this model has no
     * Circle to Search), or the error of Android.
     */
    private fun circle(): String = runCatching {
        val began = java.text.SimpleDateFormat("MM-dd HH:mm:ss.SSS", java.util.Locale.ROOT).format(java.util.Date())
        val s = service("voiceinteraction", "com.android.internal.app.IVoiceInteractionManagerService")
        val m = Class.forName("com.android.internal.app.IVoiceInteractionManagerService").methods.first { it.name == "showSessionFromSession" }
        val args = Bundle().apply { putLong("invocation_time_ms", SystemClock.elapsedRealtime()); putInt("omni.entry_point", 1) }
        val values = m.parameterTypes.mapIndexed { i, t -> when { t == Bundle::class.java -> args; t == Int::class.javaPrimitiveType -> 7; t == String::class.java && i > 0 -> "com.android.shell"; else -> null } }
        if (m.invoke(s, *values.toTypedArray()) == false) "no service" else {
            // The Google app opens its session and closes it again without a picture when Google has not turned the function on for the model. Only the log says so.
            Thread.sleep(1500)
            if (Circle.OFF in run("logcat -d -t '$began' 2>/dev/null | grep -F '${Circle.OFF}'").second) "off" else "ok"
        }
    }.getOrElse { complain("circle", it); (it.cause ?: it).toString() }

    /** The frame rate that Android itself counts for one task (Android 13 and newer). */
    private class Fps {
        @Volatile var value: Int? = null
        private val type = runCatching { Class.forName("android.window.ITaskFpsCallback") }.getOrNull()
        private val windows by lazy { service("window", "android.view.IWindowManager") }
        private var now: Any? = null

        fun follow(task: Int) {
            val type = type ?: return
            runCatching { now?.let { n -> Class.forName("android.view.IWindowManager").getMethod("unregisterTaskFpsCallback", type).invoke(windows, n) } }
            now = null; value = null
            if (task < 0) return
            val binder = object : Binder() {
                override fun onTransact(code: Int, data: Parcel, reply: Parcel?, flags: Int): Boolean {
                    if (code != FIRST_CALL_TRANSACTION) return super.onTransact(code, data, reply, flags)
                    data.enforceInterface("android.window.ITaskFpsCallback")
                    value = Math.round(data.readFloat())
                    return true
                }
            }
            val face = Proxy.newProxyInstance(type.classLoader, arrayOf(type)) { _, m, _ -> if (m.name == "asBinder") binder else null }
            runCatching { Class.forName("android.view.IWindowManager").getMethod("registerTaskFpsCallback", Int::class.javaPrimitiveType, type).invoke(windows, task, face); now = face }.onFailure { complain("frame rate", it) }
        }
    }

    /** Reads the touch screen and the power key directly. It only listens, so apps get the same events. */
    private object Buttons {
        private var power = false
        private var touch: Touch? = null
        private var last = 0L
        private var started = false

        @Synchronized
        fun wanted(gestures: Set<String>, power: Boolean) {
            this.power = power
            if (!started && (gestures.isNotEmpty() || power)) { started = true; open() }
            touch?.wanted = gestures
        }

        private fun open() {
            for (part in run("getevent -p").second.split("add device").drop(1).sortedBy { "INPUT_PROP_DIRECT" !in it }) {
                val path = Regex("/dev/input/event\\d+").find(part)?.value ?: continue
                val x = Regex("0035\\s*: value -?\\d+, min -?\\d+, max (\\d+)").find(part); val y = Regex("0036\\s*: value -?\\d+, min -?\\d+, max (\\d+)").find(part)
                val keys = part.substringAfter("KEY (0001):", "").substringBefore("(00")
                if (x != null && y != null && touch == null) {
                    val t = Touch(x.groupValues[1].toInt(), y.groupValues[1].toInt()) { tell(JSONObject().put("touch", it)) }
                    touch = t
                    read(path) { type, code, value -> t.event(type, code, value, SystemClock.elapsedRealtime()) }
                    thread(isDaemon = true) { while (true) { Thread.sleep(if (t.wanted.isEmpty()) 2000 else 60); if (t.wanted.isNotEmpty()) t.frame(SystemClock.elapsedRealtime()) } }
                }
                if (Regex("\\b0074\\b").containsMatchIn(keys)) read(path) { type, code, value ->
                    if (type == 1 && code == 116 && value == 1 && power) { val now = SystemClock.elapsedRealtime(); if (now - last < 400) { last = 0; tell(JSONObject().put("touch", "power2")) } else last = now }
                }
            }
        }

        private fun read(path: String, event: (Int, Int, Int) -> Unit) = thread(isDaemon = true) {
            val size = if (android.os.Process.is64Bit()) 24 else 16
            runCatching { DataInputStream(FileInputStream(path)).use { from ->
                val b = ByteBuffer.allocate(size).order(ByteOrder.LITTLE_ENDIAN)
                while (true) { from.readFully(b.array()); event(b.getShort(size - 8).toInt() and 0xFFFF, b.getShort(size - 6).toInt() and 0xFFFF, b.getInt(size - 4)) }
            } }
        }
    }
}

/** What both sides know about Circle to Search. */
object Circle {
    const val GOOGLE = "com.google.android.googlequicksearchbox"
    const val SERVICE = "$GOOGLE/com.google.android.voiceinteraction.GsaVoiceInteractionService"
    const val OFF = "Omni invocation failed"

    /** What the user reads when it did not open. there: whether the Google app is installed and turned on. taken: whether the device kept the setting of the voice service. */
    fun why(answer: String, there: Boolean, taken: Boolean): String = when {
        answer == "ok" -> ""
        !there -> "Circle to Search needs the Google app. Install it or turn it on"
        answer == "off" -> "Google has not turned on Circle to Search for this model"
        answer == "no service" && !taken -> "The device did not accept the Google app as its voice service"
        answer == "no service" -> "The Google app did not start. Allow it to start by itself (auto launch) in the settings"
        else -> "Circle to Search did not open: ${answer.lineSequence().first().take(140)}"
    }
}

/** The proof that both sides know the same key, without sending it. */
object Key {
    fun nonce() = hex(ByteArray(16).also { SecureRandom().nextBytes(it) })
    fun sign(key: ByteArray, text: String) = hex(Mac.getInstance("HmacSHA256").run { init(SecretKeySpec(key, "HmacSHA256")); doFinal(text.toByteArray()) })
    fun same(a: String, b: String) = MessageDigest.isEqual(a.toByteArray(), b.toByteArray())
    private fun hex(b: ByteArray) = b.joinToString("") { "%02x".format(it) }
}
