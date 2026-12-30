package com.vinceretutal.molt

import android.app.Application
import android.content.Context
import android.content.pm.PackageManager
import android.os.Handler
import android.os.Looper
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import org.json.JSONObject
import org.lsposed.hiddenapibypass.HiddenApiBypass
import java.io.File
import java.util.concurrent.Executors

/** The process of the app. The engine, the state of the screens and the extras live here, so a new screen after a rotation finds them again. */
class App : Application() {
    lateinit var host: Host
        private set
    lateinit var store: Store
        private set
    val extras by lazy { Extras(this) }

    override fun attachBaseContext(base: Context) {
        super.attachBaseContext(base)
        // The encrypted connection of ADB needs one function of Android's own TLS library that is not public.
        HiddenApiBypass.addHiddenApiExemptions("Lcom/android/org/conscrypt/")
    }

    override fun onCreate() {
        super.onCreate()
        store = Store(this)
        host = Host(this)
        host.start()
        if (extras.used) ExtrasService.start(this)
    }
}

val Context.molt get() = applicationContext as App

/** The link between the Python engine and the app. Python calls the public functions by name. */
class Host(private val app: App) {
    private val main = Handler(Looper.getMainLooper())
    private val worker = Executors.newSingleThreadExecutor()
    val shell by lazy { Shell(app) }

    private val started = java.util.concurrent.CountDownLatch(1)
    /** Waits until Python runs. SyncProvider can be the first thing that starts the app. */
    fun ready(millis: Long) = started.await(millis, java.util.concurrent.TimeUnit.MILLISECONDS)

    fun start() = worker.execute {
        try {
            if (!Python.isStarted()) Python.start(AndroidPlatform(app))
            Python.getInstance().getModule("molt_phone").callAttr("start", this, File(app.filesDir, "molt").path)
            started.countDown()
            main.post { app.store.begin() }
        } catch (e: Throwable) {
            main.post { app.store.fatal = e.message ?: e.javaClass.simpleName }
        }
    }

    fun call(name: String, number: Int, text: String) = worker.execute { Python.getInstance().getModule("molt_phone").callAttr("call", name, number, text) }

    // ---- called by Python
    fun connected() = shell.isConnected
    fun reconnect() = shell.reconnect()
    fun exec(command: String, millis: Int) = shell.exec(command, millis)
    fun open(command: String) = shell.open(command)
    fun emit(kind: String, text: String) { main.post { app.store.arrived(kind, text) } }
    /** Name and version of every package, from Android itself. The PC needs a helper for that. */
    fun labels(): String {
        val pm = app.packageManager
        val all = JSONObject()
        @Suppress("DEPRECATION")
        for (i in pm.getInstalledApplications(PackageManager.MATCH_DISABLED_COMPONENTS or PackageManager.MATCH_UNINSTALLED_PACKAGES)) {
            val version = runCatching { pm.getPackageInfo(i.packageName, PackageManager.MATCH_UNINSTALLED_PACKAGES).versionName }.getOrNull()
            all.put(i.packageName, JSONObject().put("label", i.loadLabel(pm).toString()).put("version", version ?: ""))
        }
        return all.toString()
    }
    fun about(): String = JSONObject().put("brand", "${android.os.Build.BRAND} ${android.os.Build.MANUFACTURER}").put("sdk", android.os.Build.VERSION.SDK_INT).put("abi", android.os.Build.SUPPORTED_ABIS[0]).toString()
    fun versionOf(name: String): String = runCatching { app.packageManager.getPackageInfo(name, 0).versionName ?: "?" }.getOrDefault("")
    fun install(path: String, millis: Int): String = Installer.install(app, path, millis.toLong())
    /** Copies a file to a folder that the shell user can read, for "pm install". */
    fun share(path: String): String {
        val copy = File(app.getExternalFilesDir(null), File(path).name)
        File(path).copyTo(copy, overwrite = true)
        return copy.path
    }
}
