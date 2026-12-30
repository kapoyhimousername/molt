package com.vinceretutal.molt.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.vinceretutal.molt.Store
import com.vinceretutal.molt.strings
import com.vinceretutal.molt.text
import org.json.JSONObject

/** Apps by other developers and free replacements. Molt loads them itself and checks the signature. Without ADB, Android's own installer asks once. */
@Composable
fun GetPage(s: Store) {
    var q by remember { mutableStateOf("") }
    val wide = LocalRoom.current.width >= 760.dp
    Page("", most = 1080.dp) {
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { T("Get apps", 27f, 640); Field(q, "Search", Modifier.weight(1f), "find") { q = it }; HelpKey() }
        if (s.official.isEmpty()) Track(null, Modifier.fillMaxWidth())
        val hits = s.official.filter { q.isBlank() || q.trim().lowercase() in (it.getString("name") + " " + it.getString("does")).lowercase() }
        val brand = hits.filter { it.getString("kind") == "official" && it.getBoolean("fits") }
        val free = hits.filter { it.getString("kind") == "free" }
        if (brand.isNotEmpty()) Offers("For this ${s.kind}", brand, s, Modifier.fillMaxWidth())
        if (free.isNotEmpty()) Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            if (!wide) Offers("Free apps without ads", free, s, Modifier.weight(1f))
            else { Offers("Free apps without ads", free.filterIndexed { i, _ -> i % 2 == 0 }, s, Modifier.weight(1f)); Offers("", free.filterIndexed { i, _ -> i % 2 == 1 }, s, Modifier.weight(1f)) }
        }
        if (s.official.isNotEmpty() && hits.isEmpty()) T("No app has this name", tone = look.tx2)
        P(listOf("Molt loads these apps from GitHub and F-Droid, compares their signature and installs them.", if (s.connected) "They are not part of Molt. Each app belongs to its developer." else "Without Wireless debugging, Android asks you before each installation."), size = 13f)
    }
}

@Composable
private fun Offers(title: String, list: List<JSONObject>, s: Store, modifier: Modifier) = Column(modifier) {
    T(title.ifEmpty { " " }, 14.5f, 600, modifier = Modifier.padding(start = 12.dp, bottom = 8.dp))
    Panel { list.forEachIndexed { i, o ->
        if (i > 0) Line(16.dp)
        val id = o.getString("id"); val have = o.text("installed"); val now = s.getting[id]
        Row(Modifier.fillMaxWidth().padding(16.dp, 11.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                T(o.getString("name"), 15f, 600); T(o.getString("does") + o.text("needs").let { if (it.isEmpty()) "" else " $it" }, 13f, tone = look.tx2)
                T(if (have.isNotEmpty()) "Version $have is installed" else "${maxOf(1, o.optLong("size") / 1_000_000)} MB", 12.5f, tone = if (have.isNotEmpty()) look.green else look.tx3)
            }
            if (o.text("starts").isNotEmpty() && have.isNotEmpty() && s.connected) Btn("Start", tiny = true, busy = s.busy["official_start"] == true) { s.call("official_start", JSONObject().put("id", id)) { s.say("Shizuku is running") } }
            Btn(now ?: if (have.isEmpty()) "Install" else "Update", tiny = true, busy = now != null) { s.getOfficial(id) }
        }
    } }
}

/** The question before a lock is lifted that is only a guess. */
@Composable
fun LiftSheet(s: Store) {
    val a = s.lifting ?: return
    T("Allow ${a.getString("name")}?", 22f, 640)
    Facts(listOf(Triple("Reason", a.getString("why").replace("hard denylist", "Rule"), null), Triple("Package", a.getString("package"), null)))
    P(listOf("This lock comes from a rule or from the name of the app. Nobody has checked this app on your device.", "Molt offers only *Limit* and *Turn off* for it, and both can be undone.", "Change it alone, restart, and test calls, camera and lock screen."))
    P(listOf("If the ${s.kind} does not start afterwards and does not answer ADB, only a factory reset helps. That deletes your data."), tone = look.orange, strong = look.orange)
    Btn("Allow this app", Modifier.fillMaxWidth(), main = true, busy = s.busy["lift"] == true) { s.lift(a.getString("package")) }
    Btn("Keep it locked", Modifier.fillMaxWidth()) { s.sheet = "" }
}

/** The device test. The restart ends the app, so the second half starts when Molt is opened again. */
@Composable
fun TestSheet(s: Store) {
    var restart by remember { mutableStateOf(true) }
    val save = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/zip")) { to -> to?.let { s.saveTest(it) } }
    val state = s.testState
    T(when (state) { "going" -> "Testing the ${s.kind}"; "restart" -> "Restart once"; "wait" -> "Waiting for Wi-Fi"; "done" -> "The test is done"; "stopped" -> "The test stopped"; else -> "Test this ${s.kind}" }, 22f, 640)
    when (state) {
        "" -> {
            P(listOf("The test reads the ${s.kind} and tries each kind of change on a few harmless apps. It undoes every change right away.", "It also turns system apps without an icon off and on again, to find out which ones the ROM protects.", "The result becomes part of the export. You can also save it as a file of its own."))
            Row(verticalAlignment = Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T("Restart once", 15f, 600); T("Shows which changes survive a restart. The whole test takes about 12 minutes, and 6 without it.", 13f, tone = look.tx2) }; Sw(restart, "Restart once") { restart = !restart } }
        }
        "going" -> P(listOf("Keep Molt on the screen until this part is over."))
        "restart" -> P(listOf("Four changes are made. The ${s.kind} has to restart now, to show which ones stay.", "Unlock it afterwards, wait for Wi-Fi, and open Molt. Molt then undoes the four changes and finishes the test."))
        "wait" -> P(listOf("Molt turns Wireless debugging on again and goes on by itself.", "Connect the ${s.kind} to Wi-Fi if it does not do that alone."))
        "stopped" -> P(listOf(s.testLine, "Run the test again. It undoes the changes that are still open before it does anything else."), tone = look.orange)
        "done" -> { val bad = s.testResult?.optJSONArray("failed").strings(); P(listOf(if (s.testResult?.optBoolean("managed") == true) "An app manages this device, so the test changed nothing." else if (bad.isEmpty()) "Every part worked, and every change is undone." else "These parts failed, and the result says why: ${bad.joinToString(", ")}.")) }
    }
    if (state.isNotEmpty()) Column(verticalArrangement = Arrangement.spacedBy(7.dp)) {
        s.testSteps.forEach { t -> Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Box(Modifier.size(20.dp), Alignment.Center) { when (t.getString("state")) { "run" -> Spin(16.dp, look.blue); "ok" -> Glyph("check", 17.dp, look.green, 2.4f); else -> Glyph("warn", 17.dp, look.orange) } }
            Column { T(t.getString("name"), 14.5f); if (t.text("note").isNotEmpty()) T(t.text("note"), 13f, tone = look.tx2) }
        } }
        if (state == "going" && s.testLine.isNotEmpty()) T(s.testLine, 13f, tone = look.tx2)
    }
    when (state) {
        "", "stopped" -> Btn(if (state.isEmpty()) "Start the test" else "Test again", Modifier.fillMaxWidth(), main = true, enabled = s.connected) { s.startTest(restart) }
        "restart" -> Btn("Restart now", Modifier.fillMaxWidth(), main = true) { s.restart() }
        "wait" -> Btn("Connect now", Modifier.fillMaxWidth(), main = true) { s.connectNow() }
        "done" -> { Btn("Save the result", Modifier.fillMaxWidth(), main = true) { save.launch(s.testResult!!.getString("file")) }; Btn("Done", Modifier.fillMaxWidth()) { s.sheet = ""; s.testState = "" } }
    }
}
