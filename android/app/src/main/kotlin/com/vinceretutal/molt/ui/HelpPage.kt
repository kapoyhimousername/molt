package com.vinceretutal.molt.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInParent
import androidx.compose.ui.unit.dp
import com.vinceretutal.molt.Store
import com.vinceretutal.molt.objects
import com.vinceretutal.molt.strings
import org.json.JSONArray
import org.json.JSONObject
import java.time.LocalDate

private val PARTS = mapOf("all" to "Molt", "phone" to "Android app", "test" to "Test a version")

@Composable
private fun Tabs(s: Store, now: Int) = Seg(listOf("Manual", "Tools"), now, Modifier.widthIn(max = 320.dp).fillMaxWidth()) { s.page = if (it == 0) "help" else "tools" }

/** The manual, docs/guide.md. The engine reads it (helptext.py), so both apps show the same text. */
@Composable
fun HelpPage(s: Store) {
    var q by remember { mutableStateOf("") }
    val open = remember { mutableStateMapOf<String, Boolean>() }
    val places = remember { HashMap<String, Int>() }
    val scroll = rememberScrollState()
    LaunchedEffect(s.helpAt, s.manual.size) {
        val id = s.helpAt
        if (id.isEmpty() || s.manual.isEmpty()) return@LaunchedEffect
        open.clear(); open[id] = true
        kotlinx.coroutines.delay(320)                       // the page and the chapter open first
        places[id]?.let { scroll.animateScrollTo(it) }
        s.helpAt = ""
    }
    Page("Help", most = 760.dp, state = scroll, end = null) {
        Tabs(s, 0)
        Field(q, "Search the manual", Modifier.fillMaxWidth(), "find") { q = it }
        val found = s.manual.filter { q.isBlank() || q.trim().lowercase() in it.getString("words") }
        if (found.isEmpty()) T(if (s.manual.isEmpty()) "Loading" else "The manual does not contain this word", tone = look.tx2)
        found.forEachIndexed { i, c ->
            val id = c.getString("id"); val part = c.getString("part")
            key(id) { Column(Modifier.onGloballyPositioned { places[id] = it.positionInParent().y.toInt() }) {
                if (i == 0 || found[i - 1].getString("part") != part) T(PARTS[part] ?: "", 14.5f, 600, modifier = Modifier.padding(start = 12.dp, top = if (i == 0) 0.dp else 8.dp, bottom = 8.dp))
                Panel {
                    Row(Modifier.fillMaxWidth().glass(18.dp, spot = .1f, give = .99f).press(c.getString("title")) { open[id] = open[id] != true }.padding(16.dp, 13.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
                        val turn by animateFloatAsState(if (open[id] == true) 180f else 0f, label = "turn")
                        T(c.getString("title"), 15.5f, 600, modifier = Modifier.weight(1f)); Glyph("down", 18.dp, look.tx2, 2.4f, Modifier.rotate(turn))
                    }
                    Fold(open[id] == true) { Blocks(c.getJSONArray("blocks"), Modifier.padding(start = 16.dp, end = 16.dp, bottom = 16.dp)) }
                }
            } }
        }
    }
}

/** Paragraphs, steps, points and tables. A table has columns in a wide window. In a narrow one, each row is a small block. */
@Composable
private fun Blocks(blocks: JSONArray, modifier: Modifier) = Column(modifier, verticalArrangement = Arrangement.spacedBy(12.dp)) {
    val wide = LocalRoom.current.width >= 640.dp
    blocks.objects().forEach { b -> when (b.getString("kind")) {
        "text" -> P(b.getJSONArray("lines").strings())
        "steps", "points" -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            val items = b.getJSONArray("items")
            for (n in 0 until items.length()) Row { T(if (b.getString("kind") == "steps") "${n + 1}" else "\u2022", 14.5f, 650, look.tx3, Modifier.width(24.dp)); P(items.getJSONArray(n).strings(), Modifier.weight(1f)) }
        }
        "table" -> {
            val head = b.getJSONArray("head").strings(); val rows = b.getJSONArray("rows")
            Column {
                for (n in 0 until rows.length()) {
                    val r = rows.getJSONArray(n).strings()
                    if (n > 0) Box(Modifier.fillMaxWidth().height(1.dp).background(look.line))
                    if (wide) Row(Modifier.padding(vertical = 8.dp), Arrangement.spacedBy(14.dp)) { r.forEachIndexed { i, x -> P(listOf(x), Modifier.weight(if (head[0] == "No." && i == 0) .22f else if (i == 0) .8f else 1.4f), 13.5f, if (i == 0) look.tx else look.tx2) } }
                    else Column(Modifier.padding(vertical = 9.dp), Arrangement.spacedBy(3.dp)) { r.forEachIndexed { i, x -> if (i == 0) T(x.replace("*", ""), 14f, 600) else P(listOf(if (head.size > 2 && head[i].isNotEmpty()) "*${head[i]}*  $x" else x), size = 13.5f) } }
                }
            }
        }
    } }
}

/** What belongs to no other page: the export, the saved state, the helper. */
@Composable
fun ToolsPage(s: Store) {
    var own by remember { mutableStateOf(true) }
    val export = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/zip")) { to -> to?.let { s.share(it, own) } }
    val save = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("application/json")) { to -> to?.let { s.saveState(it) } }
    val load = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { from -> from?.let { s.useState(it) } }
    val data = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { from -> from?.let { s.importData(it) } }
    Page("Help", most = 760.dp, end = null) {
        Tabs(s, 1)
        Panel {
            Tool("Export for an AI", "Saves everything that Molt learned since it was installed in one ZIP file: apps, runs, tests, answers and imported data. An AI can improve Molt with it. Serial numbers, accounts and network names are left out.") { Btn("Export", tiny = true, main = true, busy = s.busy["share"] == true) { export.launch("Molt export ${LocalDate.now()}.zip") } }
            Line(16.dp)
            Tool("Include the apps that I installed", "They complete the library. Turn this off before you give the file to a stranger, because they show which apps you use.") { Sw(own, "Include the apps that I installed") { own = !own } }
            Line(16.dp)
            Tool("Import", "Takes over an export or a device test from a PC or another device. It changes nothing on this device. With a PC that has Molt, this happens by itself over the cable or Wi-Fi.") { Btn("Choose", tiny = true, busy = s.busy["import_data"] == true) { data.launch(arrayOf("application/zip", "application/octet-stream", "application/x-zip-compressed")) } }
        }
        Panel { Tool("Test this device", "Tries what the ROM of this device allows. The result helps to improve Molt for it.") { Btn(if (s.testState.isEmpty()) "Test" else "Show", tiny = true, enabled = s.connected || s.testState.isNotEmpty()) { s.sheet = "test" } } }
        Panel {
            Tool("Save the approved state", "Writes your choices for this device to a file, for a second device or a later reset.") { Btn("Save", tiny = true, enabled = s.device != null) { save.launch("Molt state ${LocalDate.now()}.json") } }
            Line(16.dp)
            Tool("Use a saved state", "Selects the same apps on this device. You see a review before anything changes.") { Btn("Choose", tiny = true, enabled = s.ready) { load.launch(arrayOf("application/json", "application/octet-stream", "text/plain")) } }
        }
        Panel {
            Tool("Remove Molt's helper from the device", "The helper is a small file in the temporary folder. Molt copies it again when it needs it.") { Btn("Remove", tiny = true, enabled = s.connected) { s.call("cleanup", JSONObject()) { s.say("The helper is removed") } } }
            Line(16.dp)
            Tool("Log", "Shows every command and its answer.") { Btn("Open", tiny = true) { s.page = "log" } }
        }
    }
}

@Composable
private fun Tool(title: String, text: String, end: @Composable () -> Unit) = Row(Modifier.fillMaxWidth().padding(16.dp, 12.dp), Arrangement.spacedBy(14.dp), Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T(title, 15f, 600); T(text, 13f, tone = look.tx2) }; end() }
