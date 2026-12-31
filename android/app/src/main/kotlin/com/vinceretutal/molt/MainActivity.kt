package com.vinceretutal.molt

import android.Manifest
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import com.vinceretutal.molt.ui.Window

/** The one screen of the app. Rotation, folding and split screen do not start it again (configChanges in the manifest). */
class MainActivity : ComponentActivity() {
    private val ask = registerForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { got ->
        if (got.values.any { !it }) molt.store.say("Molt needs both permissions to pair and to find the port", true)
        else { PairingService.start(this); molt.store.openDeveloperOptions() }
    }

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        enableEdgeToEdge()
        molt.store.opened()
        setContent { Window(molt.store, ::pair) }
    }

    /** Asks for what this Android version wants before an app may find the debugging port, and starts the notification for the code. */
    private fun pair() {
        val need = buildList {
            if (Build.VERSION.SDK_INT >= 33) { add(Manifest.permission.POST_NOTIFICATIONS); add(Manifest.permission.NEARBY_WIFI_DEVICES) }
            if (Build.VERSION.SDK_INT >= 37) add("android.permission.ACCESS_LOCAL_NETWORK")
        }.filter { checkSelfPermission(it) != android.content.pm.PackageManager.PERMISSION_GRANTED }
        if (need.isEmpty()) { PairingService.start(this); molt.store.openDeveloperOptions() } else ask.launch(need.toTypedArray())
    }

    override fun onResume() { super.onResume(); visible = true; molt.store.watch(true) }
    override fun onPause() { super.onPause(); visible = false; molt.store.watch(false) }

    companion object { var visible = false }        // the messages of Molt are on the screen
}
