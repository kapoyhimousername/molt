package com.vinceretutal.molt.ui

import android.content.Context
import android.content.Intent
import androidx.compose.foundation.background
import androidx.compose.foundation.relocation.BringIntoViewRequester
import androidx.compose.foundation.relocation.bringIntoViewRequester
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.vinceretutal.molt.Actions
import com.vinceretutal.molt.Clock
import com.vinceretutal.molt.Rule
import com.vinceretutal.molt.Store
import com.vinceretutal.molt.molt
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

private val WHEN = listOf("gesture" to "A gesture", "time" to "A time of day", "app" to "An app is open", "charging" to "Charging", "battery" to "Low battery", "wifi" to "On Wi-Fi", "locked" to "Screen is locked")
private val GESTURES = listOf("hold" to "Hold two fingers", "up" to "Three fingers up", "down" to "Three fingers down", "left" to "Three fingers left", "right" to "Three fingers right",
    "circle" to "Draw a circle", "tick" to "Draw a tick", "z" to "Draw a Z", "roof" to "Draw a roof", "power2" to "Press power twice")
private val PRESETS = listOf(
    Rule(0, true, "gesture", "hold", "circle", "", false), Rule(0, true, "time", "22:30-07:00", "sound", "SILENT", true), Rule(0, true, "time", "22:30-07:00", "dark", "on", true),
    Rule(0, true, "wifi", "", "data", "off", true), Rule(0, true, "battery", "20", "saver", "on", true), Rule(0, true, "gesture", "down", "press", "120", false))

private fun name(c: Context, pkg: String) = runCatching { c.packageManager.run { getApplicationLabel(getApplicationInfo(pkg, 0)).toString() } }.getOrDefault(pkg)
/** The first half of a rule as a sentence. */
private fun whenText(c: Context, r: Rule) = when (r.whenIs) {
    "gesture" -> GESTURES.firstOrNull { it.first == r.value }?.second ?: r.value
    "time" -> r.value.split("-").let { "From ${it[0]} to ${it.getOrElse(1) { "" }}" }
    "app" -> "${name(c, r.value)} is open"
    "battery" -> "Battery below ${r.value}%"
    else -> WHEN.first { it.first == r.whenIs }.second
}
/** The second half of a rule as a sentence. */
private fun doText(c: Context, r: Rule): String {
    val a = Actions.ALL.firstOrNull { it.first == r.todo } ?: return r.todo
    val to = a.third.firstOrNull { it.first == r.to }?.second
    return when { r.todo == "open" -> "Opens ${name(c, r.to)}"; to == null -> a.second; r.todo in listOf("media", "press") -> to; else -> "${a.second}: $to" }
}

@Composable
private fun Chips(list: List<Pair<String, String>>, now: String, pick: (String) -> Unit) = FlowRow(horizontalArrangement = Arrangement.spacedBy(7.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) {
    list.forEach { (id, text) -> val on = id == now; Btn(text, tiny = true, fill = if (on) mix(look.blue, look.up, .3f) else look.up, tone = if (on) look.blue else look.tx) { pick(id) } }
}

@Composable
private fun Head(text: String) = T(text, 14.5f, 600, modifier = Modifier.padding(start = 12.dp, bottom = 8.dp))

@Composable
private fun Choice(title: String, text: String, on: Boolean, toggle: () -> Unit) = Row(Modifier.fillMaxWidth().padding(16.dp, 11.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T(title, 15f, 600); T(text, 13f, tone = look.tx2) }; Sw(on, title) { toggle() } }

/** What needs a helper that runs all the time. Every part is off until the user turns it on. */
@Composable
fun ExtrasPage(s: Store) {
    val context = LocalContext.current
    val x = context.molt.extras
    var picking by remember { mutableStateOf("") }          // "rate" or "together"
    var draft by remember { mutableStateOf<Rule?>(null) }
    Page("Extras") {
        P(listOf("These run in the background, so *Developer options* and *Wireless debugging* have to stay on for them.", "Turn an extra off, and Molt writes the old values back."))
        if (x.used) Row(Modifier.padding(start = 4.dp), Arrangement.spacedBy(9.dp), Alignment.CenterVertically) {
            val (color, text) = when (x.state) { "on" -> look.green to "Running"; "no wifi" -> look.orange to "Waiting for Wi-Fi. After a restart, the start needs a Wi-Fi network once."; "failed" -> look.red to "The helper did not start. Check the device in Setup."; "starting" -> look.blue to "Starting"; else -> look.tx3 to "Not running" }
            if (x.state == "starting") Spin(14.dp, color) else Box(Modifier.size(9.dp).clip(RoundedCornerShape(5.dp)).background(color)); T(text, 14f, 600, color)
        }
        Column { Head("On the screen"); Panel {
            Choice("Circle to Search", "Hold two fingers on the screen. A tile for the quick settings opens it too. The Google app becomes the assistant.", x.circle) { x.useCircle(!x.circle) }
            if (x.circle && x.circleFault.isNotEmpty()) T(x.circleFault, 13f, tone = look.orange, modifier = Modifier.padding(start = 16.dp, end = 16.dp, bottom = 11.dp))
            Line(16.dp)
            Choice("Frame rate and temperature", if (android.os.Build.VERSION.SDK_INT >= 33) "Shows both in a small field over every app. Drag it to another place." else "Shows the temperature over every app. The frame rate needs Android 13.", x.counter) { x.useCounter(!x.counter) }
        } }
        Column { Head("Refresh rate per app"); Panel {
            x.rates.forEach { (pkg, hertz) -> Column(Modifier.padding(14.dp, 11.dp), Arrangement.spacedBy(9.dp)) {
                Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { AppIcon(pkg, 36.dp); T(name(context, pkg), 15f, 600, modifier = Modifier.weight(1f), lines = 1); Box(Modifier.size(38.dp).glass(12.dp).tap("Remove ${name(context, pkg)}") { x.rate(pkg, null) }, Alignment.Center) { Glyph("close", 18.dp, look.tx2) } }
                Seg(listOf("60", "90", "120", "144", "165"), listOf("60", "90", "120", "144", "165").indexOf(hertz), Modifier.fillMaxWidth()) { x.rate(pkg, listOf("60", "90", "120", "144", "165")[it]) }
            }; Line(16.dp) }
            Box(Modifier.padding(14.dp, 11.dp)) { Btn("Add an app", tiny = true) { picking = if (picking == "rate") "" else "rate" } }
            Fold(picking == "rate") { AppList { x.rate(it, "60"); picking = "" } }
        } }
        Column { Head("Rules and gestures"); Panel {
            x.rules.forEach { r -> Row(Modifier.fillMaxWidth().glass(16.dp, spot = .1f, give = .99f).press("Change this rule") { draft = r }.padding(16.dp, 11.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T(whenText(context, r), 15f, 600); T(doText(context, r) + if (r.back) ", then back" else "", 13f, tone = look.tx2) }; Sw(r.on, whenText(context, r)) { x.put(r.copy(on = !r.on)) } }; Line(16.dp) }
            draft.let { d -> if (d == null) Column(Modifier.padding(14.dp, 11.dp), Arrangement.spacedBy(9.dp)) {
                Btn("New rule", tiny = true, main = true) { draft = Rule(System.currentTimeMillis(), true, "gesture", "up", "circle", "", false) }
                val left = PRESETS.filter { p -> x.rules.none { it.whenIs == p.whenIs && it.value == p.value && it.todo == p.todo } }
                if (left.isNotEmpty()) { T("Ready to add", 13f, tone = look.tx2); left.forEach { p -> Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(look.well).press("Add") { x.put(p.copy(id = System.currentTimeMillis())) }.padding(13.dp, 9.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T(whenText(context, p), 14f, 600); T(doText(context, p) + if (p.back) ", then back" else "", 13f, tone = look.tx2) }; T("Add", 13.5f, 600, look.blue) } } }
            } else Editor(d, x.rules.any { it.id == d.id }, { draft = it }, { x.put(d); draft = null }, { x.remove(d); draft = null }, { draft = null }) }
        } }
        Column { Head("Play together"); Panel {
            P(listOf("These apps do not pause the sound of others, and others do not pause them."), Modifier.padding(start = 16.dp, end = 16.dp, top = 12.dp), size = 13.5f)
            x.together.forEach { pkg -> Row(Modifier.fillMaxWidth().padding(14.dp, 7.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { AppIcon(pkg, 36.dp); T(name(context, pkg), 15f, 600, modifier = Modifier.weight(1f), lines = 1); Box(Modifier.size(38.dp).glass(12.dp).tap("Remove ${name(context, pkg)}") { x.playTogether(pkg, false) }, Alignment.Center) { Glyph("close", 18.dp, look.tx2) } } }
            Box(Modifier.padding(14.dp, 11.dp)) { Btn("Add an app", tiny = true) { picking = if (picking == "together") "" else "together" } }
            Fold(picking == "together") { AppList { x.playTogether(it, true); picking = "" } }
        } }
    }
}

/** Makes or changes a rule. Save is possible when every part has a value. */
@Composable
private fun Editor(r: Rule, known: Boolean, change: (Rule) -> Unit, save: () -> Unit, remove: () -> Unit, close: () -> Unit) {
    Column(Modifier.background(look.up.copy(alpha = .35f)).padding(14.dp), Arrangement.spacedBy(11.dp)) {
        T("When", 14.5f, 600)
        Chips(WHEN, r.whenIs) { w -> if (w != r.whenIs) change(r.copy(whenIs = w, value = when (w) { "gesture" -> "up"; "time" -> "22:30-07:00"; "battery" -> "20"; else -> "" }, back = w != "gesture" && r.todo !in ONCE)) }
        when (r.whenIs) {
            "gesture" -> { Chips(GESTURES, r.value) { change(r.copy(value = it)) }; T("Shapes are drawn with two fingers side by side.", 13f, tone = look.tx2) }
            "time" -> { val p = r.value.split("-"); Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) { Field(p[0], "22:30", Modifier.width(96.dp)) { change(r.copy(value = "$it-${p.getOrElse(1) { "" }}")) }; T("to"); Field(p.getOrElse(1) { "" }, "07:00", Modifier.width(96.dp)) { change(r.copy(value = "${p[0]}-$it")) } } }
            "battery" -> Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) { T("Below"); Field(r.value, "20", Modifier.width(76.dp), options = KeyboardOptions(keyboardType = KeyboardType.Number)) { change(r.copy(value = it.filter(Char::isDigit).take(2))) }; T("percent") }
            "app" -> if (r.value.isEmpty()) AppList { change(r.copy(value = it)) } else Picked(r.value) { change(r.copy(value = "")) }
        }
        T("Do", 14.5f, 600)
        Chips(Actions.ALL.map { it.first to it.second }, r.todo) { a -> if (a != r.todo) change(r.copy(todo = a, to = Actions.ALL.first { it.first == a }.third.firstOrNull()?.first ?: "", back = r.whenIs != "gesture" && a !in ONCE)) }
        val values = Actions.ALL.first { it.first == r.todo }.third
        if (values.isNotEmpty()) Chips(values, r.to) { change(r.copy(to = it)) }
        if (r.todo == "open") { if (r.to.isEmpty()) AppList { change(r.copy(to = it)) } else Picked(r.to) { change(r.copy(to = "")) } }
        if (r.whenIs != "gesture" && r.todo !in ONCE) Row(verticalAlignment = Alignment.CenterVertically) { T("Go back to the old value afterwards", 14f, modifier = Modifier.weight(1f)); Sw(r.back, "Go back afterwards") { change(r.copy(back = !r.back)) } }
        val whole = (r.whenIs != "time" || Clock.valid(r.value)) && (r.whenIs !in listOf("app", "battery") || r.value.isNotEmpty()) && (r.todo != "open" || r.to.isNotEmpty())
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) { Btn("Save", tiny = true, main = true, enabled = whole, onClick = save); Btn("Cancel", tiny = true, onClick = close); if (known) Btn("Delete", tiny = true, tone = look.red, onClick = remove) }
    }
}
private val ONCE = listOf("circle", "open", "media", "press")

@Composable
private fun Picked(pkg: String, clear: () -> Unit) { val c = LocalContext.current; Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { AppIcon(pkg, 36.dp); T(name(c, pkg), 15f, 600, modifier = Modifier.weight(1f), lines = 1); Btn("Change", tiny = true, onClick = clear) } }

/** The apps with an icon on the home screen, with a search. */
@Composable
private fun AppList(pick: (String) -> Unit) {
    val context = LocalContext.current
    var q by remember { mutableStateOf("") }
    val all by produceState(emptyList<Pair<String, String>>()) { value = withContext(Dispatchers.IO) { val pm = context.packageManager; pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0).map { it.activityInfo.packageName to it.loadLabel(pm).toString() }.distinctBy { it.first }.sortedBy { it.second.lowercase() } } }
    val hits = all.filter { q.isBlank() || q.lowercase() in it.second.lowercase() }
    // The keyboard takes half of the screen, so the page moves until the hits are above it.
    val seen = remember { BringIntoViewRequester() }
    LaunchedEffect(q, hits.size) { if (q.isNotBlank()) { kotlinx.coroutines.delay(300); seen.bringIntoView() } }
    Column(Modifier.bringIntoViewRequester(seen).padding(horizontal = 14.dp).padding(bottom = 12.dp), Arrangement.spacedBy(4.dp)) {
        Field(q, "Name of the app", Modifier.fillMaxWidth(), "find") { q = it }
        hits.take(if (q.isBlank()) 6 else 10).forEach { (pkg, label) -> Row(Modifier.fillMaxWidth().glass(12.dp, spot = .12f).press(label) { pick(pkg) }.padding(6.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { AppIcon(pkg, 34.dp); T(label, 14.5f, 500, lines = 1) } }
        if (hits.size > 6 && q.isBlank()) T("Type a name to see the other ${hits.size - 6}.", 13f, tone = look.tx2)
    }
}
