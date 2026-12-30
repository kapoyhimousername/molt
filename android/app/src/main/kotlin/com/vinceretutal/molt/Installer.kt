package com.vinceretutal.molt

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageInstaller
import android.os.Build
import java.io.File
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/** Installs an APK with Android's own installer. Android shows its question, and the user answers it once. Used when ADB is not connected or refuses. */
object Installer {
    private const val ACTION = "com.vinceretutal.molt.INSTALLED"

    /** Waits for the answer. "Success" or one line with the reason in the words of "pm install". */
    fun install(context: Context, path: String, millis: Long): String {
        val file = File(path)
        val service = context.packageManager.packageInstaller
        val params = PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL).apply {
            setSize(file.length())
            if (Build.VERSION.SDK_INT >= 31) setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED)  // an update of an app that Molt installed needs no question
        }
        val id = service.createSession(params)
        val done = CountDownLatch(1)
        var answer = "Failure [INSTALL_FAILED_ABORTED: no answer]"
        val hear = object : BroadcastReceiver() {
            override fun onReceive(c: Context, i: Intent) {
                if (i.getIntExtra(PackageInstaller.EXTRA_SESSION_ID, -1) != id) return
                when (val state = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE)) {
                    PackageInstaller.STATUS_PENDING_USER_ACTION -> {
                        @Suppress("DEPRECATION") val question = i.getParcelableExtra<Intent>(Intent.EXTRA_INTENT)
                        if (question != null) runCatching { context.startActivity(question.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }.onFailure { answer = "Failure [INSTALL_FAILED_ABORTED: ${it.message}]"; done.countDown() }
                    }
                    PackageInstaller.STATUS_SUCCESS -> { answer = "Success"; done.countDown() }
                    else -> { answer = "Failure [${i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE) ?: "status $state"}]"; done.countDown() }
                }
            }
        }
        if (Build.VERSION.SDK_INT >= 33) context.registerReceiver(hear, IntentFilter(ACTION), Context.RECEIVER_NOT_EXPORTED) else @Suppress("UnspecifiedRegisterReceiverFlag") context.registerReceiver(hear, IntentFilter(ACTION))
        try {
            service.openSession(id).use { s ->
                s.openWrite("app", 0, file.length()).use { out -> file.inputStream().use { it.copyTo(out) }; s.fsync(out) }
                // The installer adds its answer to this intent, so it has to be mutable. It names only this app.
                val back = PendingIntent.getBroadcast(context, id, Intent(ACTION).setPackage(context.packageName), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_MUTABLE)
                s.commit(back.intentSender)
            }
            done.await(millis, TimeUnit.MILLISECONDS)
        } catch (e: Exception) {
            runCatching { service.abandonSession(id) }
            answer = "Failure [${e.message}]"
        } finally {
            context.unregisterReceiver(hear)
        }
        return answer
    }
}
