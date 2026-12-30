package com.vinceretutal.molt

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.RemoteInput
import android.app.Service
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import kotlin.concurrent.thread

/**
 * Android shows the pairing code only while its own page is open, and closes it when another app comes to the front.
 * So the user types the code into a notification of Molt.
 */
class PairingService : Service() {
    private var finder: Shell.Finder? = null

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        getSystemService(NotificationManager::class.java).createNotificationChannel(NotificationChannel(CHANNEL, "Pairing", NotificationManager.IMPORTANCE_HIGH).apply { setSound(null, null) })
    }

    override fun onStartCommand(intent: Intent?, flags: Int, id: Int): Int {
        when (intent?.action) {
            START -> {
                show(note("Waiting for the pairing code", "Tap \"Pair device with pairing code\" on the page Wireless debugging."))
                finder?.stop()
                var seen = false
                finder = Shell.Finder(this, "_adb-tls-pairing._tcp").also { it.start { host, port -> seen = true; ask(host, port) } }
                // Without an announcement, the code can still be typed. Molt then tries the ports that are in use.
                Handler(Looper.getMainLooper()).postDelayed({ if (!seen && finder != null) ask("127.0.0.1", 0) }, 25000)
            }
            REPLY -> {
                val code = RemoteInput.getResultsFromIntent(intent)?.getCharSequence(CODE)?.filter { it.isDigit() }?.toString() ?: ""
                val host = intent.getStringExtra(HOST) ?: "127.0.0.1"
                val port = intent.getIntExtra(PORT, 0)
                show(note("Pairing", "This takes a few seconds."))
                thread {
                    val error = try {
                        if (if (port > 0) molt.host.shell.pair(host, port, code) else molt.host.shell.used().any { p -> runCatching { molt.host.shell.pair(host, p, code) }.getOrDefault(false) }) "" else "The device refused the pairing."
                    } catch (e: Exception) {
                        if (code.length != 6) "The code has six digits." else "The code is wrong or its page was closed. Open the page again and type the new code."
                    }
                    if (error.isEmpty()) {
                        finder?.stop(); finder = null
                        show(note("Paired", "Open Molt again.", open = true))
                        molt.store.paired()
                    } else ask(host, port, error)
                }
            }
            else -> { stopForeground(STOP_FOREGROUND_REMOVE); stopSelf() }
        }
        return START_NOT_STICKY
    }

    override fun onDestroy() { finder?.stop(); finder = null; super.onDestroy() }

    private fun show(n: Notification) = startForeground(NUMBER, n)

    private fun note(title: String, text: String, open: Boolean = false, action: Notification.Action? = null) = Notification.Builder(this, CHANNEL)
        .setSmallIcon(R.drawable.icon_line).setContentTitle(title).setContentText(text).setStyle(Notification.BigTextStyle().bigText(text))
        .setContentIntent(PendingIntent.getActivity(this, 1, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)).setAutoCancel(open)
        .apply { if (action != null) addAction(action) }.build()

    /** The notification with the field for the digits. */
    private fun ask(host: String, port: Int, error: String = "") {
        val reply = PendingIntent.getService(this, 2, Intent(this, PairingService::class.java).setAction(REPLY).putExtra(HOST, host).putExtra(PORT, port),
            PendingIntent.FLAG_UPDATE_CURRENT or if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0)
        val action = Notification.Action.Builder(null, "Type the code", reply).addRemoteInput(RemoteInput.Builder(CODE).setLabel("Six digits").build()).build()
        show(note(error.ifEmpty { "Type the pairing code" }, "Pull this notification down, tap \"Type the code\" and enter the six digits that Android shows.", action = action))
    }

    companion object {
        private const val CHANNEL = "pairing"
        private const val NUMBER = 7
        private const val START = "start"
        private const val REPLY = "reply"
        private const val CODE = "code"
        private const val HOST = "host"
        private const val PORT = "port"
        fun start(c: Context) { c.startForegroundService(Intent(c, PairingService::class.java).setAction(START)) }
        fun stop(c: Context) { c.stopService(Intent(c, PairingService::class.java)) }
    }
}

/** Keeps the process alive while changes are made. */
class WorkService : Service() {
    override fun onBind(intent: Intent?): IBinder? = null
    override fun onStartCommand(intent: Intent?, flags: Int, id: Int): Int {
        getSystemService(NotificationManager::class.java).createNotificationChannel(NotificationChannel("work", "Changes", NotificationManager.IMPORTANCE_LOW))
        startForeground(8, Notification.Builder(this, "work").setSmallIcon(R.drawable.icon_line).setContentTitle("Molt changes your apps")
            .setContentIntent(PendingIntent.getActivity(this, 3, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)).build())
        return START_NOT_STICKY
    }
    companion object {
        fun start(c: Context) { c.startForegroundService(Intent(c, WorkService::class.java)) }
        fun stop(c: Context) { c.stopService(Intent(c, WorkService::class.java)) }
    }
}
