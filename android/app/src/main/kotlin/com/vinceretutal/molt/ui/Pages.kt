package com.vinceretutal.molt.ui

import android.content.Intent
import android.net.Uri
import android.os.Build
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.dp
import com.vinceretutal.molt.Item
import com.vinceretutal.molt.Store
import com.vinceretutal.molt.objects
import com.vinceretutal.molt.strings
import com.vinceretutal.molt.text
import org.json.JSONObject

private val VERBS = mapOf("uninstall" to "Uninstall", "disable" to "Turn off", "suspend" to "Suspend", "mute" to "Silence", "restrict_overlay" to "No pop-ups", "bg_restrict" to "Limit")
private val WILLS = mapOf("uninstall" to "Will be uninstalled", "disable" to "Will turn off", "suspend" to "Will be suspended", "mute" to "Will be silenced", "restrict_overlay" to "No pop-ups", "bg_restrict" to "Will be limited")
private val TONES = mapOf("uninstall" to "orange", "mute" to "green", "restrict_overlay" to "green")
private fun tone(action: String) = TONES[action] ?: "blue"
private fun how(action: String, kind: String) = when (action) {
    "uninstall" -> "Molt removes the app and its data for you. The install file stays on the system partition, so Undo can bring most system apps back. If the $kind refuses, Molt turns the app off."
    "disable" -> "Molt turns the app off. If the $kind refuses, Molt suspends the app or limits it."
    "suspend" -> "The icon turns grey. The app does not open and does not send notifications."
    "mute" -> "Molt blocks its notifications. The app stays and opens normally."
    "bg_restrict" -> "Molt stops its background work. The app stays and opens normally."
    else -> ""
}

/** The list of apps. In a wide window the details stand beside it. The header and the pill float over the list as glass. */
@Composable
fun AppsPage(s: Store) {
    val reading = s.busy["check"] == true || s.busy["answer"] == true
    val open = remember { mutableStateMapOf<String, Boolean>() }
    var lockedOpen by remember { mutableStateOf(false) }
    val q = s.query.trim().lowercase()
    val groups = listOf("A1", "A2", "A3", "A4", "R", "C", "V", "K", "Y", "E", "U", "done")
    val shown by remember(s.apps, q) { derivedStateOf { groups.map { g -> g to s.apps.filter { it.group == g && (q.isEmpty() || q in "${it.name} ${it.pkg} ${it.local}".lowercase()) } }.filter { it.second.isNotEmpty() } } }
    val room = LocalRoom.current; val below = LocalBelow.current
    val two = room.width >= 860.dp && room.height >= 480.dp         // the details stand beside the list
    var picked by remember { mutableStateOf("") }
    val glass = rememberBackdrop()
    val density = LocalDensity.current
    var head by remember { mutableIntStateOf(with(density) { 126.dp.roundToPx() }) }        // the height of the header, about right before it is measured
    val list = rememberLazyListState()
    LaunchedEffect(head) { if (list.firstVisibleItemIndex == 0) list.scrollToItem(0) }      // else the first rows stay below the header
    Row(Modifier.fillMaxSize(), Arrangement.Center) {
        Box(Modifier.weight(1.25f, false).widthIn(max = 760.dp).fillMaxHeight()) {
            if (!reading) LazyColumn(Modifier.fillMaxSize().under(glass, look.bg), list, PaddingValues(16.dp, with(density) { head.toDp() }, 16.dp, 90.dp + below)) {
                shown.forEach { (g, rows) ->
                    item("h$g") {
                        val n = rows.count { it.pkg in s.sel }
                        Row(Modifier.padding(start = 12.dp, top = 16.dp, bottom = 8.dp), Arrangement.spacedBy(8.dp), Alignment.Bottom) { T(when (g) { "done" -> "Already changed"; "A4" -> "App stores"; "E" -> "Only if you know why"; else -> s.titles.optString(g, g) }, 14.5f, 600); T(if (g == "done") "${rows.size}" else "$n of ${rows.size}", 13f, tone = look.tx3) }
                    }
                    if (g == "U" && q.isEmpty()) item("ask") { Ask(s) }
                    items(rows, { it.pkg }) { a ->
                        val i = rows.indexOf(a)
                        AppRow(s, a, i == 0 && !(g == "U" && q.isEmpty()), i == rows.size - 1, !two && open[a.pkg] == true, two && picked == a.pkg) { if (two) picked = if (picked == a.pkg) "" else a.pkg else open[a.pkg] = open[a.pkg] != true }
                    }
                }
                val shut = s.locked.filter { q.isEmpty() || q in (it.getString("name") + it.getString("package")).lowercase() }
                if (shut.isNotEmpty()) {
                    item("locked") { Row(Modifier.padding(top = 18.dp).fillMaxWidth().glass(18.dp).clip(RoundedCornerShape(18.dp)).background(look.pane).press { lockedOpen = !lockedOpen }.padding(16.dp), Arrangement.spacedBy(14.dp), Alignment.CenterVertically) { Glyph("lock", 20.dp, look.tx2); T("${shut.size} protected apps. The ${s.kind} needs them, or their names look like it.", 13.5f, tone = look.tx2, modifier = Modifier.weight(1f)); Glyph("down", 18.dp, look.tx2) } }
                    if (lockedOpen || q.isNotEmpty()) items(shut, { "l" + it.getString("package") }) { a -> Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { AppIcon(a.getString("package"), 36.dp); Column(Modifier.weight(1f)) { T(a.getString("name"), 14.5f, 600, lines = 1); T(a.getString("why"), 13f, tone = look.tx2) }; if (a.optBoolean("lift")) Btn("Allow", tiny = true) { s.lifting = a; s.sheet = "lift" } } }
                }
            } else Column(Modifier.fillMaxSize().padding(40.dp), Arrangement.spacedBy(16.dp, Alignment.CenterVertically), Alignment.CenterHorizontally) {
                T(mapOf("apps" to "Reading the list of apps", "details" to "Reading each app", "roles" to "Reading the default apps", "measure" to "Reading battery and storage", "present" to "Reading what is off already", "names" to "Reading the names")[s.phase] ?: "Reading the ${s.kind}", 17f, 600)
                Track(null, Modifier.fillMaxWidth())
            }
            // The list scrolls under this header. At the top of the list there is nothing below it, so the glass is not drawn.
            val over by remember { derivedStateOf { list.firstVisibleItemIndex > 0 || list.firstVisibleItemScrollOffset > 8 } }
            CompositionLocalProvider(LocalBackdrop provides glass) {
                Column(Modifier.padding(horizontal = 8.dp).then(if (over && !reading) Modifier.pane(22.dp, .78f, look.bg, 12.dp, 0.dp) else Modifier).padding(8.dp).onSizeChanged { head = it.height + with(density) { 16.dp.roundToPx() } }, Arrangement.spacedBy(10.dp)) {
                    Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
                        T("Apps", 27f, 640, modifier = Modifier.padding(end = 4.dp)); Field(s.query, "Name or package", Modifier.weight(1f), "find") { s.query = it }
                        Box(Modifier.size(42.dp).glass(14.dp, idle = .3f).clip(RoundedCornerShape(14.dp)).background(look.up).tap("Read the device again", enabled = !reading) { s.readApps() }, Alignment.Center) { Glyph("repair", 20.dp, look.tx2) }
                        HelpKey()
                    }
                    Seg(listOf("None", "Low", "Medium", "High"), s.level, Modifier.widthIn(max = 520.dp).fillMaxWidth()) { s.pickLevel(it) }
                    if (s.apps.isNotEmpty() && room.height > 430.dp) T(when (s.level) { 0 -> "Keeps the device as it is now"; 1 -> "Selects lock screen ads, ad services and store offers"; 2 -> "Selects also telemetry, leftovers and test tools"; 3 -> "Selects also features that few people use"; else -> "Your own selection" }, 13f, tone = look.tx2, modifier = Modifier.padding(start = 6.dp))
                }
                androidx.compose.animation.AnimatedVisibility(!reading && s.sel.isNotEmpty(), Modifier.align(Alignment.BottomCenter).padding(bottom = below + 4.dp), fadeIn() + scaleIn(spring(.6f, 400f), .8f), fadeOut(tween(120)) + scaleOut(tween(160), .9f)) {
                    Row(Modifier.pane(31.dp, .56f, look.up, 9.dp, 16.dp).padding(start = 22.dp, end = 5.dp, top = 5.dp, bottom = 5.dp), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
                        Roll(s.sel.size); T(if (s.sel.size == 1) "change" else "changes", 15f, 600); Spacer(Modifier.width(10.dp)); Btn("Review", main = true) { s.makeReview() }
                    }
                }
            }
        }
        if (two) Column(Modifier.weight(1f, false).widthIn(max = 460.dp).fillMaxWidth().fillMaxHeight().padding(top = 10.dp, end = 16.dp).verticalScroll(rememberScrollState()).padding(bottom = 12.dp + below)) {
            val a = s.apps.firstOrNull { it.pkg == picked }
            Panel(pad = 20.dp) {
                if (a == null) { T("Details", 18f, 600); Spacer(Modifier.height(6.dp)); P(listOf("Press an app in the list.", "This side then shows what it does, what stops without it, and other actions.")) }
                else { Row(Modifier.padding(bottom = 14.dp), Arrangement.spacedBy(14.dp), Alignment.CenterVertically) { AppIcon(a.pkg, 56.dp); T(a.name, 20f, 640) }; Details(s, a) }
            }
        }
    }
}

/** A number whose digits roll. */
@Composable
fun Roll(n: Int) = Row { n.toString().padStart(2, ' ').forEachIndexed { i, c -> key(i) { androidx.compose.animation.AnimatedContent(c, transitionSpec = { androidx.compose.animation.ContentTransform(androidx.compose.animation.slideInVertically(spring(.6f, 420f)) { it } + fadeIn(), androidx.compose.animation.slideOutVertically(spring(.9f, 420f)) { -it } + fadeOut()) }, label = "digit") { T(it.toString().trim(), 26f, 640) } } } }

/** One app. Its switch selects the suggested action. */
@Composable
private fun AppRow(s: Store, a: Item, first: Boolean, last: Boolean, open: Boolean, chosen: Boolean, toggle: () -> Unit) {
    val look = look
    val action = s.sel[a.pkg]
    val on = action != null
    val done = a.group == "done"
    val c = look.tone(tone(action ?: a.action))
    val back by animateColorAsState(if (chosen) look.up else if (on) mix(c, look.pane, .12f) else look.pane, tween(300), label = "row")
    val r = 20.dp
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(if (first) r else 0.dp, if (first) r else 0.dp, if (last) r else 0.dp, if (last) r else 0.dp)).background(back)) {
        if (!first) Line()
        Row(Modifier.fillMaxWidth().glass(18.dp, spot = .10f, give = .99f).press("Details of ${a.name}", onClick = toggle).padding(12.dp, 9.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
            AppIcon(a.pkg, 40.dp, on || done && a.state != "Not installed", on || done)
            Column(Modifier.weight(1f)) {
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) { T(a.name, 15f, 600, lines = 1, modifier = Modifier.weight(1f, false)); if (a.careful.isNotEmpty() && !done) Glyph("warn", 16.dp, look.orange); if (a.needs.isNotEmpty()) Glyph("lock", 15.dp, look.tx3) }
                T(if (done) a.state + if (a.by.isNotEmpty()) ", by Molt" else "" else if (on) WILLS[action] ?: "" else if (a.twin) a.pkg else a.does, 13f, if (on) 550 else 400, if (on) c else look.tx2, lines = 1)
            }
            if (done) { if (a.by.isNotEmpty()) Btn("Undo", tiny = true, quiet = true, tone = look.green, busy = s.busy["undo"] == true) { s.undo(listOf(a.pkg)) } }
            else if (a.options.isNotEmpty()) Sw(on, "${VERBS[a.action]} ${a.name}", c, a.needs.isEmpty()) { s.choose(a.pkg, if (on) null else a.action) }
        }
        Fold(open) { Box(Modifier.padding(start = 16.dp, end = 16.dp, bottom = 16.dp)) { Details(s, a) } }
    }
}

/** What an app does, what stops without it, and the other actions. Below the row, or beside the list in a wide window. */
@Composable
private fun Details(s: Store, a: Item) = Column(verticalArrangement = Arrangement.spacedBy(11.dp)) {
    val action = s.sel[a.pkg]
    if (a.careful.isNotEmpty()) P(listOf(a.careful), tone = look.orange, strong = look.orange, size = 13.5f)
    if (a.needs.isNotEmpty()) P(listOf(a.needs), size = 13.5f)
    if (a.group == "K") Btn("Replace the keyboard", tiny = true) { s.sheet = "keyboard"; s.loadBoards() }
    val act = action ?: a.action
    if (a.options.size > 1 && a.needs.isEmpty()) Seg(a.options.map { VERBS[it]!! }, a.options.indexOf(act), Modifier.fillMaxWidth()) { s.choose(a.pkg, a.options[it]) }
    Facts(listOf(Triple("What it does", a.does, null), Triple("You lose", a.lose, null), Triple("What changes", if (a.options.isNotEmpty()) how(act, s.kind) else "", null), Triple("On this ROM", a.refuse, null), Triple("Note", a.note, null), Triple("Evidence", a.evidence.replaceFirstChar { it.uppercase() }, null), Triple("Package", a.pkg, null)))
    if (a.free.isNotEmpty()) Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) { T("Free replacement: ${a.free}", 13.5f, tone = look.tx2, modifier = Modifier.weight(1f)); Btn(s.getting[a.freeId] ?: "Install", tiny = true, busy = s.getting[a.freeId] != null) { s.getOfficial(a.freeId) } }
    if (a.page.isNotEmpty()) { P(listOf(a.page), size = 13.5f); Btn("Open the switch", tiny = true) { s.call("open_page", JSONObject().put("package", a.pkg)) {} } }
    if (a.lift) Btn("Allow this app", tiny = true) { s.lifting = JSONObject().put("name", a.name).put("package", a.pkg).put("why", a.needs); s.sheet = "lift" }
}

/** The question about unknown apps for an AI, and its answer. */
@Composable
private fun Ask(s: Store) {
    val context = LocalContext.current
    var answer by remember { mutableStateOf<String?>(null) }
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(20.dp, 20.dp)).background(look.pane).padding(16.dp), Arrangement.spacedBy(10.dp)) {
        P(listOf("Molt has no description for these, so they stay on.", "An AI with web search can look them up for you."), size = 13.5f)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { Btn("Copy question", tiny = true) { copy(context, s.prompt); s.say("Question copied") }; Btn("Paste answer", tiny = true) { answer = pasted(context) } }
        answer?.let { t -> Field(t, "Paste the whole answer here", Modifier.fillMaxWidth(), mono = true, lines = 5) { answer = it }; Btn("Add to library", tiny = true, main = true, enabled = t.isNotBlank()) { s.call("answer", JSONObject().put("text", t)) { d -> s.takeApps((d as JSONObject).getJSONObject("apps")); answer = null; s.say("Answer added") } } }
    }
}

/** Every change before it is made, the progress, and the wait for the restart. */
@Composable
fun ReviewPage(s: Store) {
    val rv = s.review
    val by = remember(s.apps) { s.apps.associateBy { it.pkg } }
    if (s.run == "done") { Done(s); return }
    Column(Modifier.fillMaxSize()) {
        Page(if (s.run == "wait") "Waiting for Wi-Fi" else if (rv == null) "Preparing" else if (s.run == "restart") "Restart once" else if (s.run == "going" && s.total == 1 && s.phase != "changes") "Checking" else if (rv.getInt("total") == 1) "1 change" else "${rv.getInt("total")} changes", Modifier.weight(1f), below = false) {
            if (rv == null) Track(null, Modifier.fillMaxWidth())
            if (s.run == "wait") P(listOf("The ${s.kind} restarted, and the changes are made.", "Molt checks them as soon as Wireless debugging is on.", "Connect to the Wi-Fi network of the setup. If Android asks, tick *Always allow on this network* and tap *Allow*."))
            if (s.run == "restart") {
                P(listOf("The changes are made.", "Restart the ${s.kind} now, so that every app starts in its new state.", "Unlock it, connect to Wi-Fi and open Molt again. Molt then checks each change."))
            }
            Column(Modifier.clip(RoundedCornerShape(20.dp))) {
                rv?.optJSONArray("items").objects().forEachIndexed { i, r ->
                    val p = r.getString("package"); val a = by[p]; val act = s.sel[p] ?: ""
                    val got = s.statusOf[p] ?: ""; val bad = got == "failed" || got == "error"
                    AnimatedVisibility(s.run == "" || s.run == "stopped" || got.isEmpty() || bad, exit = slideOutHorizontally(tween(420)) { it / 3 } + fadeOut(tween(320)) + shrinkVertically(tween(360, 200))) {
                        Column(Modifier.background(look.pane)) {
                            if (i > 0) Line()
                            Row(Modifier.fillMaxWidth().padding(12.dp, 9.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
                                AppIcon(p, 40.dp, true)
                                Column(Modifier.weight(1f)) { T(a?.name ?: p, 15f, 600, lines = 1); T(r.text("forecast").ifEmpty { a?.does ?: "" }.replaceFirstChar { it.uppercase() }, 13f, tone = if (r.text("forecast").isNotEmpty()) look.orange else look.tx2, lines = 2) }
                                T(if (bad) "Failed" else VERBS[act] ?: "", 14f, 600, if (bad) look.red else look.tone(tone(act)))
                            }
                        }
                    }
                }
            }
        }
        Column(Modifier.align(Alignment.CenterHorizontally).widthIn(max = 720.dp).fillMaxWidth().padding(horizontal = 16.dp).padding(top = 10.dp, bottom = 6.dp + LocalBelow.current), Arrangement.spacedBy(12.dp)) {
            when (s.run) {
                "going" -> { Row { T(if (s.phase == "check" || s.phase == "measure" || s.at >= s.total) "Checking the result" else "Change ${s.at + 1} of ${s.total}", 15f, 600, modifier = Modifier.weight(1f)) }; Track(if (s.phase == "check") null else s.at / (s.total + 1f), Modifier.fillMaxWidth()) }
                "wait" -> { Btn("Connect", Modifier.fillMaxWidth(), main = true) { s.connectNow() }; Btn("Open Setup", Modifier.fillMaxWidth(), quiet = true, tone = look.tx2) { s.go("setup") } }
                "restart" -> { Btn("Restart now", Modifier.fillMaxWidth(), main = true, busy = s.busy["restart"] == true) { s.restart() }; Btn("Check without a restart", Modifier.fillMaxWidth(), quiet = true, tone = look.tx2) { s.finish(s.unfinished) } }
                else -> if (rv != null) { P(listOf("The ${s.kind} has to restart once at the end.", "Molt asks you before."), size = 13.5f); Btn(if (s.run == "stopped") "Try again" else "Apply", Modifier.fillMaxWidth(), main = true, enabled = rv.getInt("total") > 0) { s.apply() } }
            }
        }
    }
}

/** The result of a run. */
@Composable
private fun Done(s: Store) {
    val r = s.result ?: return
    val bad = r.getJSONArray("bad").objects()
    val good = r.getInt("good")
    Page("") {
        Spacer(Modifier.height(20.dp))
        T(if (good == 1) "1 change made" else "$good changes made", 36f, 640)
        P(listOf("Molt read the ${s.kind} again.", if (bad.isEmpty()) "Every change is in place." else if (bad.size == 1) "One change is not in place." else "${bad.size} changes are not in place."), size = 16f)
        if (bad.isNotEmpty()) Panel(pad = 16.dp) { bad.forEach { b -> T(b.getString("name"), 15f, 600); P(listOf(b.getJSONArray("notes").strings().firstOrNull() ?: "The ${s.kind} kept the old state."), size = 13f); Spacer(Modifier.height(8.dp)) } }
        val other = r.optJSONArray("other").objects()
        if (other.isNotEmpty()) Panel(pad = 16.dp) { T("Done in another way", 15f, 600); Spacer(Modifier.height(6.dp)); other.take(12).forEach { o -> T(o.getString("name"), 14f, 600); P(listOf(o.getString("text")), size = 13f); Spacer(Modifier.height(8.dp)) }; if (other.size > 12) T("${other.size - 12} more are in the report", 13f, tone = look.tx2) }
        Panel(pad = 16.dp) { T("Turn Developer options off", 18f, 600); Spacer(Modifier.height(6.dp)); P(listOf("Some banking apps do not open while they are on.", "Turn off the switch at the top of that page.", "Turn it on again before you use Molt the next time.")); Spacer(Modifier.height(10.dp)); Btn("Open Developer options", tiny = true) { s.openDeveloperOptions() } }
        Btn("Done", Modifier.fillMaxWidth(), main = true) { s.go("device") }
        Btn("Something broke", Modifier.fillMaxWidth()) { s.go("undo") }
        T("Try these once", 15f, 600)
        r.getJSONArray("checks").strings().forEach { c -> var ok by remember { mutableStateOf(false) }; Row(Modifier.fillMaxWidth().press(c) { ok = !ok }.padding(vertical = 5.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { Box(Modifier.size(24.dp).clip(RoundedCornerShape(8.dp)).background(if (ok) look.green else look.well), Alignment.Center) { if (ok) Glyph("check", 17.dp, look.bg, 3f) }; T(c, 14f, tone = if (ok) look.tx3 else look.tx2) } }
    }
}

@Composable
private fun Rows(list: List<JSONObject>, sub: (JSONObject) -> String, peeled: Boolean, end: @Composable (JSONObject) -> Unit = {}) = Panel {
    list.forEachIndexed { i, r -> if (i > 0) Line(); Row(Modifier.fillMaxWidth().padding(12.dp, 9.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { AppIcon(r.getString("package"), 40.dp, peeled); Column(Modifier.weight(1f)) { T(r.getString("name"), 15f, 600, lines = 1); T(sub(r), 13f, tone = look.tx2, lines = 1) }; end(r) } }
}

/** All runs with their changes. */
@Composable
fun UndoPage(s: Store) = Page("Undo") {
    val h = s.history
    if (h == null) Track(null, Modifier.fillMaxWidth())
    else if (h.isEmpty()) P(listOf("There is nothing to undo on this ${s.kind}."))
    else h.forEach { run ->
        val items = run.getJSONArray("items").objects()
        Row(Modifier.fillMaxWidth().padding(start = 12.dp), verticalAlignment = Alignment.CenterVertically) { T(run.getString("at").take(16).replace("T", ", "), 14.5f, 600, modifier = Modifier.weight(1f)); if (items.size > 1) Btn("Undo all", tiny = true, busy = s.busy["undo"] == true) { s.undo(items.map { it.getString("package") }) } }
        Rows(items, { it.getString("state") }, true) { Btn(if (it.getString("state") == "Changed") "Undo" else "Bring back", tiny = true, quiet = true, tone = look.green, enabled = s.busy["undo"] != true) { s.undo(listOf(it.getString("package"))) } }
    }
}

/** What an update brought back. */
@Composable
fun RepairPage(s: Store) {
    val d = s.drift
    val items = d?.getJSONArray("items").objects()
    Page(if (d == null) "Comparing" else if (items.isEmpty()) "Nothing to repair" else if (items.size == 1) "1 app came back" else "${items.size} apps came back") {
        if (d == null) Track(null, Modifier.fillMaxWidth())
        else if (items.isEmpty()) P(listOf(if (d.getBoolean("never")) "Molt has not changed anything on this ${s.kind} yet." else "Every app is as you left it."))
        else { P(listOf("An update can undo your changes.", "Repair makes them again.")); Rows(items, { if (it.getString("action") == "mute") "Can send notifications again" else "On again" }, false); Btn("Repair", Modifier.fillMaxWidth(), main = true) { s.repair() } }
        val fresh = d?.optJSONArray("new").objects()
        if (fresh.isNotEmpty()) { T(if (fresh.size == 1) "1 app is new since the last run" else "${fresh.size} apps are new since the last run", 17f, 600); T(fresh.take(30).joinToString(", ") { it.getString("name") }, 13.5f, tone = look.tx2); Btn("Look at them in Apps", tiny = true) { s.readApps() } }
    }
}

/** Settings of the device, in two columns when there is room. */
@Composable
fun TweaksPage(s: Store) {
    val wide = LocalRoom.current.width >= 760.dp
    var q by remember { mutableStateOf("") }
    Page("", most = 1080.dp) {
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { T("Tweaks", 27f, 640); Field(q, "Search", Modifier.weight(1f), "find") { q = it }; HelpKey() }
        if (q.isBlank()) Row(Modifier.fillMaxWidth().glass(20.dp, idle = .4f).clip(RoundedCornerShape(20.dp)).background(look.pane).press("Extras") { s.page = "extras" }.padding(16.dp, 13.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { Glyph("tweaks", 24.dp, look.orange); Column(Modifier.weight(1f)) { T("Extras", 16f, 600); T("Circle to Search, gestures, rules, refresh rate per app, frame rate", 13f, tone = look.tx2) }; Glyph("back", 18.dp, look.tx2, modifier = Modifier.rotate(180f)) }
        if (q.isBlank()) Row(Modifier.fillMaxWidth().glass(20.dp, idle = .4f).clip(RoundedCornerShape(20.dp)).background(look.pane).press("Get apps") { s.go("get") }.padding(16.dp, 13.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { Glyph("get", 24.dp, look.orange); Column(Modifier.weight(1f)) { T("Get apps", 16f, 600); T("Apps by other developers and free replacements", 13f, tone = look.tx2) }; Glyph("back", 18.dp, look.tx2, modifier = Modifier.rotate(180f)) }
        if (s.tweaks.isEmpty()) Track(null, Modifier.fillMaxWidth())
        val groups = listOf("Display", "Games", "Look", "Controls", "Battery", "Privacy", "System").map { g -> g to s.tweaks.filter { it.getString("group") == g && it.opt("fits") == true && (q.isBlank() || q.lowercase() in (it.getString("name") + it.getString("text")).lowercase()) } }.filter { it.second.isNotEmpty() }
        val half = if (wide) { var left = 0; var right = 0; groups.partition { if (left <= right) { left += it.second.size + 1; true } else { right += it.second.size + 1; false } } } else groups to emptyList()
        Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            listOf(half.first, half.second).filter { it.isNotEmpty() }.forEachIndexed { n, side ->
                Column(Modifier.weight(1f), Arrangement.spacedBy(16.dp)) {
                    if (n == 0 && s.sets.isNotEmpty() && s.tweaks.isNotEmpty() && q.isBlank()) Column {
                        T("Several at once", 14.5f, 600, modifier = Modifier.padding(start = 12.dp, bottom = 8.dp))
                        Panel { s.sets.forEachIndexed { i, o ->
                            if (i > 0) Line(16.dp)
                            Row(Modifier.fillMaxWidth().padding(16.dp, 11.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T(o.getString("name"), 15f, 600); T(o.getString("text"), 13f, tone = look.tx2) }; Btn("Use", tiny = true, busy = s.busy["tweak_set"] == true) { s.useSet(o) } }
                        } }
                    }
                    side.forEach { (g, list) -> Column { T(g, 14.5f, 600, modifier = Modifier.padding(start = 12.dp, bottom = 8.dp)); Panel { list.forEachIndexed { i, t -> if (i > 0) Line(16.dp); Tweak(s, t) } } } }
                }
            }
        }
    }
}

/** One setting with its value on the device. A dangerous one asks first. */
@Composable
private fun Tweak(s: Store, t: JSONObject) {
    val id = t.getString("id")
    val now = t.optJSONObject("now")?.text("value") ?: ""
    if (t.text("needs") == "app") {
        Row(Modifier.fillMaxWidth().padding(16.dp, 11.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T(t.getString("name"), 15f, 600); T(t.text("note").ifEmpty { t.getString("text") }, 13f, tone = look.tx2) }; Btn("Open", tiny = true) { s.page = "extras" } }
        return
    }
    val dead = now == "unreadable"
    val danger = t.text("danger")
    var open by remember(id) { mutableStateOf(false) }
    var asked by remember(id) { mutableStateOf<String?>(null) }
    val change = { v: String -> if (danger.isNotEmpty()) { asked = v; open = true } else s.tweak(id, v) }
    val labels = if (t.getString("kind") == "choice") t.getJSONArray("values").objects().map { it.getString("label") } else emptyList()
    Column {
        Row(Modifier.fillMaxWidth().glass(16.dp, spot = .1f, give = .99f).press("Details of ${t.getString("name")}") { open = !open }.padding(16.dp, 11.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) { T(t.getString("name"), 15f, 600); T(if (dead) "This ROM does not show the value" else if (labels.isNotEmpty()) (if (now in labels) now else if (now == "missing") "The ROM decides" else "Own value") else t.getString("text"), 13f, tone = if (labels.isNotEmpty() && now in labels) look.blue else look.tx2) }
            if (t.optBoolean("mine")) Box(Modifier.size(38.dp).glass(12.dp).tap("Undo ${t.getString("name")}") { s.undoTweak(id) }, Alignment.Center) { Glyph("undo", 19.dp, look.green) }
            if (!dead && labels.isEmpty()) Sw(now == "on", t.getString("name")) { change(if (now == "on") "off" else "on") } else if (!dead) { val turn by animateFloatAsState(if (open) 180f else 0f, label = "turn"); Glyph("down", 18.dp, look.tx2, 2.4f, Modifier.rotate(turn)) }
        }
        Fold(open) { Column(Modifier.padding(start = 16.dp, end = 16.dp, bottom = 14.dp), Arrangement.spacedBy(10.dp)) {
            if (labels.isNotEmpty() && !dead) FlowRow(horizontalArrangement = Arrangement.spacedBy(7.dp), verticalArrangement = Arrangement.spacedBy(7.dp)) { labels.forEach { l -> Btn(l, tiny = true, fill = if (l == now) mix(look.blue, look.up, .3f) else look.up, tone = if (l == now) look.blue else look.tx) { change(l) } } }
            if (danger.isNotEmpty()) P(listOf(danger), tone = look.orange, strong = look.orange, size = 13.5f)
            asked?.let { v -> Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { Btn("Change anyway", tiny = true, main = true) { s.tweak(id, v); asked = null }; Btn("Keep it", tiny = true) { asked = null } } }
            P(listOf(t.getString("text"), t.text("note")).filter { it.isNotEmpty() }, size = 13.5f)
        } }
    }
}

/** The setup steps. */
@Composable
fun SetupPage(s: Store, pair: () -> Unit) = Page(if (s.ready) "${s.device?.text("name")} is set up" else "Set up Molt") {
    P(if (s.ready) listOf("Molt connects by itself when you open it.") else listOf("You need this once.", "No PC is needed. The device has to be in a Wi-Fi network."))
    if (!s.ready && s.works.isNotEmpty()) Panel(pad = 16.dp) { T("Devices that work", 15f, 600); Spacer(Modifier.height(6.dp)); P(s.works) }
    var chosen by remember(s.current) { mutableStateOf(s.current) }
    Panel {
        s.guide.forEachIndexed { i, g ->
            val id = g.getString("id"); val state = s.stepState(id); val now = s.current == id
            if (i > 0) Line()
            Column {
                Row(Modifier.fillMaxWidth().glass(18.dp, spot = .1f, give = .99f).press(g.getString("title")) { chosen = if (chosen == id) "" else id }.padding(14.dp, 12.dp), Arrangement.spacedBy(14.dp), Alignment.CenterVertically) {
                    val back by animateColorAsState(if (state == "done") look.green.copy(alpha = .24f) else if (state == "bad") look.orange.copy(alpha = .26f) else if (now) look.act else look.well, label = "step")
                    Box(Modifier.size(32.dp).clip(RoundedCornerShape(16.dp)).background(back), Alignment.Center) { if (state == "done") Glyph("check", 19.dp, look.green, 2.6f) else if (state == "bad") Glyph("warn", 18.dp, look.orange) else T("${i + 1}", 14f, 650, if (now) Color.White else look.tx2) }
                    T(g.getString("title"), 15.5f, 600, modifier = Modifier.weight(1f)); if (state == "done") T("Done", 13f, 600, look.green) else if (state == "bad") T("Refused", 13f, 600, look.orange)
                }
                Fold(chosen == id) { Column(Modifier.padding(start = 18.dp, end = 16.dp, bottom = 16.dp), Arrangement.spacedBy(10.dp)) {
                    val lines = g.getJSONArray("lines").strings()
                    lines.forEachIndexed { n, l -> Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) { if (lines.size > 1) T("${'a' + n}", 14f, 650, look.tx3); P(listOf(l)) } }
                    Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) { Glyph("check", 18.dp, look.green, 2.6f); P(listOf(g.getString("check")), size = 13.5f) }
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) { when (id) {
                        "unlock" -> Btn("Open Settings", tiny = true, main = true) { s.openSettings() }
                        "wireless" -> Btn("Open Developer options", tiny = true, main = true) { s.openDeveloperOptions() }
                        "pair" -> { Btn("Start pairing", tiny = true, main = true, onClick = pair); Btn("Connect", tiny = true) { s.connectNow() } }
                        "limits" -> { Btn("Open Developer options", tiny = true, main = true) { s.openDeveloperOptions() }; if (s.connected) Btn("Test it now", tiny = true, busy = s.busy["doctor"] == true) { s.doctor() } else Btn("Next step", tiny = true) { s.marked["limits"] = true } }
                        "read" -> Btn(if (state == "done") "Check again" else "Check the device", tiny = true, main = true, busy = s.busy["doctor"] == true, enabled = s.connected) { s.doctor() }
                    } }
                } }
            }
        }
    }
    if (s.after.isNotEmpty()) Panel(pad = 16.dp) { T("After you are done", 15f, 600); Spacer(Modifier.height(6.dp)); P(s.after) }
}

/** What opens over the page: About, a managed device, the first installation of an app, keyboards. */
@Composable
fun Sheets(s: Store) = AnimatedVisibility(s.sheet.isNotEmpty(), Modifier.fillMaxSize(), fadeIn(tween(180)) + scaleIn(spring(.7f, 420f), .93f), fadeOut(tween(150)) + scaleOut(tween(180), .96f)) {
    var kept by remember { mutableStateOf(s.sheet) }
    if (s.sheet.isNotEmpty()) kept = s.sheet
    val context = LocalContext.current
    Box(Modifier.fillMaxSize().systemBarsPadding().padding(18.dp), Alignment.Center) {
        Column(Modifier.widthIn(max = 480.dp).fillMaxWidth().pane(28.dp, .90f, frost = 8.dp, lift = 26.dp).glass(28.dp, idle = .8f, give = 1f, spot = .08f).clip(RoundedCornerShape(28.dp)).verticalScroll(rememberScrollState()).padding(22.dp), Arrangement.spacedBy(13.dp)) {
            when (kept) {
                "about" -> {
                    T("Molt ${s.version.substringBefore(".dev").removeSuffix(".0")}", 25f, 640); T("by Vince Retutal", 15f, tone = look.tx2)
                    Row(verticalAlignment = Alignment.CenterVertically) { T("Colors", 15f, 600, modifier = Modifier.weight(1f)); Seg(listOf("System", "Light", "Dark"), listOf("auto", "light", "dark").indexOf(s.colors), Modifier.width(230.dp)) { s.useColors(listOf("auto", "light", "dark")[it]) } }
                    Row(verticalAlignment = Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T("Glass", 15f, 600); T(if (Build.VERSION.SDK_INT < 31) "Needs Android 12" else "Solid uses less power", 13f, tone = look.tx2) }; Seg(listOf("Glass", "Solid"), if (s.glass && Build.VERSION.SDK_INT >= 31) 0 else 1, Modifier.width(154.dp)) { s.useGlass(it == 0) } }
                    var h17 by remember { mutableStateOf(false) }
                    LaunchedEffect(Unit) { s.call("option", JSONObject().put("key", "android17_uninstall")) { h17 = it == true } }
                    Row(verticalAlignment = Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T("Uninstall helper for Android 17", 15f, 600); T("Asks the package service directly. Tested on a OnePlus Pad Pro with ColorOS 17.", 13f, tone = look.tx2) }; Sw(h17, "Uninstall helper for Android 17", look.orange) { s.call("option", JSONObject().put("key", "android17_uninstall").put("value", !h17)) { h17 = it == true } } }
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) { Btn("Manual", tiny = true) { s.help() }; Btn("Tools", tiny = true) { s.tools() }; Btn("Log", tiny = true) { s.sheet = ""; s.page = "log" } }
                    Btn("Source code on GitHub", tiny = true) { context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("https://github.com/kapoyhimousername/molt"))) }
                    T("GPL-3.0-or-later", 11.5f, tone = look.tx3)
                }
                "managed" -> {
                    val m = s.managed ?: JSONObject(); val yours = m.optBoolean("yours")
                    T("An app manages this device", 22f, 640); Facts(listOf(Triple("App", m.text("company").ifEmpty { m.text("package").ifEmpty { "Not readable" } }, null), Triple("Package", m.text("package"), null)))
                    P(if (yours) listOf("On a work or school device, stop here and ask the IT department.", "On your own device, open this app and remove its device owner or work mode there.", "Then press *Check again*.") else listOf("This device belongs to a company or school.", "Molt does not change it. Ask the IT department."))
                    Btn("Check again", Modifier.fillMaxWidth(), main = true, busy = s.busy["doctor"] == true) { s.doctor() }
                    if (yours) Btn("This is my own device", Modifier.fillMaxWidth(), busy = s.busy["owner"] == true) { s.call("owner", JSONObject().put("package", m.text("package"))) { s.checked(it as JSONObject) } }
                }
                "trust" -> s.trust?.let { d ->
                    val r = d.getJSONObject("release"); val c = d.getJSONObject("check")
                    T("Install ${r.getString("name")}", 22f, 640); P(listOf("Molt installs this app for the first time and does not know its signature yet.", "If the developer publishes the fingerprint, compare it. Molt remembers it and refuses an update with another one."))
                    Facts(listOf(Triple("Version", r.getString("version"), null), Triple("Fingerprint", c.getString("certificate").chunked(8).joinToString(" "), null), Triple("Package", c.getString("package"), null)))
                    Btn("Install", Modifier.fillMaxWidth(), main = true) { s.sheet = ""; s.putOfficial(d, c.getString("certificate")) }
                }
                "keyboard" -> Boards(s)
                "lift" -> LiftSheet(s)
                "test" -> TestSheet(s)
            }
        }
    }
}

/** The installed keyboards. The test on the lock screen needs the PC. */
@Composable
private fun Boards(s: Store) {
    val b = s.boards
    T("Replace the keyboard", 22f, 640)
    P(listOf("Android needs a keyboard that works before the first unlock after a restart.", "Without one, a password on the lock screen cannot be typed.", "The test of the new keyboard needs a restart that Molt watches from outside, so it runs in Molt on a PC."))
    if (b == null) Track(null, Modifier.fillMaxWidth())
    else {
        Panel { b.getJSONArray("keyboards").objects().forEachIndexed { i, k -> if (i > 0) Line(16.dp); Row(Modifier.fillMaxWidth().padding(14.dp, 10.dp), verticalAlignment = Alignment.CenterVertically) { Column(Modifier.weight(1f)) { T(k.getString("name"), 15f, 600); T(if (k.getBoolean("direct_boot")) "Can start before the first unlock" else "Starts only after the first unlock", 13f, tone = if (k.getBoolean("direct_boot")) look.tx2 else look.orange) }; if (k.getBoolean("selected")) T("In use", 13f, 600, look.green) else if (k.getString("kind") == "replacement" && k.getBoolean("direct_boot")) Btn("Use", tiny = true) { s.call("keyboard_use", JSONObject().put("package", k.getString("package"))) { s.boards = it as JSONObject } } } } }
        P(listOf(b.getString("text")), tone = look.tx)
    }
}
