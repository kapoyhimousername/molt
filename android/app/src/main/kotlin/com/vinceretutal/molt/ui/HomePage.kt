package com.vinceretutal.molt.ui

import android.graphics.BitmapFactory
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import com.chaquo.python.Python
import com.vinceretutal.molt.R
import com.vinceretutal.molt.Store
import com.vinceretutal.molt.text
import java.io.File
import kotlin.math.roundToInt

/** What each entry of the menu does: page, a text for a whole line, a short one for the narrow places above the bar. */
private val LINES = listOf(
    Triple("device", "Connection, storage and last run", "Connection, storage, last run"),
    Triple("apps", "Silence, limit, turn off or uninstall apps", "Turn off or limit apps"),
    Triple("tweaks", "Change settings, one by one or as a set", "Settings"),
    Triple("repair", "Find what a system update brought back", "After updates"),
    Triple("undo", "Bring back what Molt changed", "Bring apps back"),
    Triple("setup", "Connect Molt, step by step", "Connect Molt, step by step"),
    Triple("help", "Manual, export and device test", ""),
    Triple("about", "Version, colors and source code", ""))
private fun entry(page: String) = PAGES.firstOrNull { it.first == page } ?: if (page == "help") Triple(page, "Help", "blue") else Triple(page, "About", "green")
private fun shut(s: Store, page: String) = page in listOf("apps", "tweaks", "repair", "undo") && !s.ready
/** The entry that is useful next. It is marked. */
private fun next(s: Store) = if (s.ready) "apps" else "setup"

/**
 * The page that opens at every start: a greeting, the next useful step, and what each entry of the menu does.
 * With a rail and enough room, each line stands at the height of its entry, and its arrow points there.
 * On a phone, the lines stand above the bar, and their arrows go down to the entries. Without the room, the lines are a list.
 */
@Composable
fun HomePage(s: Store) {
    val room = LocalRoom.current
    val places = LocalPlaces.current
    val plain = LocalDensity.current.fontScale <= 1.15f
    val home = places["home"]; val setup = places["setup"]
    val bar = home != null && setup != null && setup.left > home.left
    val fits = with(LocalDensity.current) { (places["about"]?.bottom ?: Float.MAX_VALUE) < room.height.toPx() - 8.dp.toPx() && (places["about"]?.height ?: 0f) >= 40.dp.toPx() * fontScale }        // a low window has low entries, and two lines of text do not fit beside them
    when {
        bar && plain && room.width >= 350.dp && room.height >= 760.dp -> AboveBar(s)
        home != null && !bar && fits && plain && room.width >= 690.dp -> BesideRail(s)
        else -> Page(hello(s)) {
            P(listOf("Tap a name in the menu, or tap a line here."))
            Next(s)
            Panel { LINES.forEachIndexed { i, l -> if (i > 0) Line(56.dp); Entry(s, l, Modifier.fillMaxWidth().heightIn(min = 58.dp), if (bar) 'd' else 'l') } }
            More(s)
        }
    }
}

private fun hello(s: Store) = if (s.known) "Welcome back" else "Welcome to Molt"

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun More(s: Store, modifier: Modifier = Modifier) = FlowRow(modifier, Arrangement.spacedBy(4.dp)) {
    Btn("Get apps", tiny = true, quiet = true, tone = look.blue) { s.go("get") }
    Btn("Introduction", tiny = true, quiet = true, tone = look.blue) { s.intro(0) }
    Btn("About Molt", tiny = true, quiet = true, tone = look.blue) { s.about() }
}

/** What to do next, in words and as one button. */
@Composable
private fun Next(s: Store) = Panel(pad = 18.dp) {
    val name = s.device?.text("name") ?: ""
    T("Next step", 13.5f, 600, look.blue)
    val title: String; val lines: List<String>; val button: String; val act: () -> Unit
    when {
        s.ready -> { title = "Check the $name"; lines = listOf("Molt reads the preinstalled apps and shows which ones you can do without.", "Nothing changes until you press *Apply*."); button = "Check for bloat"; act = { if (s.apps.isEmpty()) s.readApps() else s.go("apps") } }
        s.connected -> { title = "Finish the setup"; lines = listOf("Molt is connected. Only the check of the device is left."); button = "Continue setup"; act = { s.go("setup") } }
        s.known -> { title = "Connect again"; lines = listOf("Molt is not connected to Wireless debugging.", "The device needs a Wi-Fi network."); button = "Connect"; act = { s.connectNow() } }
        else -> { title = "Set up Molt"; lines = listOf("Setup shows each step for this device. You need it once."); button = "Start setup"; act = { s.go("setup") } }
    }
    T(title, 21f, 640); Spacer(Modifier.height(5.dp)); P(lines); Spacer(Modifier.height(13.dp))
    Btn(button, Modifier.fillMaxWidth(), main = true, busy = s.busy["check"] == true) { act() }
}

/** An arrow to the left ('l') or down ('d'). */
@Composable
private fun Arrow(way: Char, tone: androidx.compose.ui.graphics.Color, bold: Boolean, length: Dp = 40.dp) = Canvas(if (way == 'l') Modifier.size(length, 16.dp) else Modifier.size(16.dp, 26.dp)) {
    val h = 6.dp.toPx(); val e = 2.dp.toPx()
    val p = if (way == 'l') Path().apply { val m = size.height / 2; moveTo(size.width - e, m); lineTo(e, m); moveTo(e + h, m - h); lineTo(e, m); lineTo(e + h, m + h) }
    else Path().apply { val m = size.width / 2; val b = size.height - e; moveTo(m, e); lineTo(m, b); moveTo(m - h, b - h); lineTo(m, b); lineTo(m + h, b - h) }
    drawPath(p, tone, style = Stroke((if (bold) 2.8f else 2f).dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
}

/** One entry of the menu as a line that can be tapped. */
@Composable
private fun Entry(s: Store, l: Triple<String, String, String>, modifier: Modifier, way: Char, glyph: Boolean = true) {
    val e = entry(l.first); val tone = look.tone(e.third); val now = next(s) == l.first
    Row(modifier.glass(16.dp, tone.copy(alpha = .5f), spot = .1f, give = .99f).clip(RoundedCornerShape(16.dp)).then(if (now) Modifier.background(tone.copy(alpha = .16f)) else Modifier).press(e.second) { s.go(l.first) }.padding(horizontal = 12.dp, vertical = 4.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
        Arrow(way, tone, now)
        if (glyph) Glyph(l.first, 21.dp, tone)
        Column(Modifier.weight(1f)) { T(e.second, 14.5f, 600, lines = 1); T(l.second + if (glyph && shut(s, l.first)) ". Opens after Setup" else "", 13f, if (now) 550 else 400, if (now) look.tx else look.tx2, lines = if (glyph) 8 else 1) }
    }
}

/** The device in the space that is left, or the logo. */
@Composable
private fun Picture(s: Store, modifier: Modifier) {
    val picture = s.picture()
    val bitmap = remember(picture?.text("file")) { picture?.text("file")?.let { f -> runCatching { BitmapFactory.decodeFile(File(Python.getInstance().getModule("molt.core")["DATA_DIR"].toString(), f).path)?.asImageBitmap() }.getOrNull() } }
    Box(modifier, Alignment.Center) { if (bitmap != null) Image(bitmap, null, Modifier.fillMaxSize(), contentScale = ContentScale.Fit) else Image(painterResource(R.drawable.icon_front), null, Modifier.fillMaxSize(), contentScale = ContentScale.Fit) }
}

/** A window with a rail: each line at the height of its entry, the next step at the right. */
@Composable
private fun BesideRail(s: Store) {
    val places = LocalPlaces.current; val density = LocalDensity.current
    var origin by remember { mutableStateOf(Offset.Zero) }
    Row(Modifier.fillMaxSize().padding(start = 10.dp, end = 22.dp), Arrangement.spacedBy(22.dp)) {
        Box(Modifier.weight(1.12f).fillMaxHeight().onGloballyPositioned { origin = it.positionInRoot() }) {
            places["home"]?.let { r -> Column(Modifier.offset { IntOffset(12.dp.roundToPx(), (r.top - origin.y).roundToInt()) }.height(with(density) { r.height.toDp() }).wrapContentHeight(unbounded = true)) { T(hello(s), 24f, 640, lines = 1); T("Tap a name in the menu, or a line here.", 13f, tone = look.tx2, lines = 1) } }
            LINES.forEach { l -> places[l.first]?.let { r -> Entry(s, l, Modifier.offset { IntOffset(0, (r.top - origin.y).roundToInt()) }.fillMaxWidth().height(with(density) { r.height.toDp() }), 'l', glyph = false) } }
        }
        Column(Modifier.weight(1f).fillMaxHeight().padding(vertical = 16.dp), Arrangement.spacedBy(12.dp)) {
            Picture(s, Modifier.weight(1f).fillMaxWidth())
            Next(s); More(s)
        }
    }
}

/**
 * A phone: the lines stand like stairs above the bar, and each one sends an arrow down to its entry.
 * They alternate from both sides to the middle, so that no arrow crosses a text: the text of a line ends where the arrows of the lines above it go down.
 */
@Composable
private fun AboveBar(s: Store) {
    val places = LocalPlaces.current; val density = LocalDensity.current; val look = look
    var origin by remember { mutableStateOf(Offset.Zero) }
    val stairs = listOf("device", "setup", "apps", "undo", "tweaks", "repair")
    val step = 38.dp
    Column(Modifier.fillMaxSize()) {
        Column(Modifier.weight(1f).padding(horizontal = 16.dp).padding(top = 10.dp), Arrangement.spacedBy(12.dp)) {
            Row(Modifier.fillMaxWidth().heightIn(min = 42.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { T(hello(s), 27f, 640, modifier = Modifier.weight(1f)); HelpKey() }
            Next(s); More(s)
            Picture(s, Modifier.weight(1f).fillMaxWidth())
        }
        T("Tap a name in the menu below, or a line here.", 13f, tone = look.tx2, modifier = Modifier.padding(start = 18.dp, bottom = 8.dp))
        BoxWithConstraints(Modifier.padding(bottom = LocalBelow.current - 4.dp).fillMaxWidth().height(step * stairs.size + 14.dp).onGloballyPositioned { origin = it.positionInRoot() }) {
            val at = stairs.map { p -> with(density) { ((places[p]?.center?.x ?: 0f) - origin.x).toDp() } }
            Canvas(Modifier.matchParentSize()) {
                stairs.forEachIndexed { i, p ->
                    val x = at[i].toPx(); val b = size.height - 2.dp.toPx(); val h = 5.5f.dp.toPx(); val top = (step * i).toPx() + if (i == stairs.lastIndex) step.toPx() - 1.dp.toPx() else 5.dp.toPx()
                    drawPath(Path().apply { moveTo(x, top); lineTo(x, b); moveTo(x - h, b - h); lineTo(x, b); lineTo(x + h, b - h) }, look.tone(entry(p).third), style = Stroke((if (next(s) == p) 2.8f else 1.8f).dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
                }
            }
            stairs.forEachIndexed { i, p ->
                val e = entry(p); val l = LINES.first { it.first == p }; val now = next(s) == p
                val last = i == stairs.lastIndex; val right = i % 2 == 1 && !last
                // the arrows of the lines above limit the room on both sides
                val from = if (last) at[4] + 5.dp else if (right) at[i - 1] + 7.dp else at[i] + 7.dp
                val to = if (last) at[3] - 5.dp else if (right) at[i] - 7.dp else if (i == 0) maxWidth - 12.dp else at[i - 1] - 7.dp
                Column(Modifier.offset(x = from, y = step * i).width((to - from).coerceAtLeast(20.dp)).height(step).press(e.second) { s.go(p) }, horizontalAlignment = if (last) Alignment.CenterHorizontally else if (right) Alignment.End else Alignment.Start) {
                    T(e.second, 13f, 650, look.tone(e.third), lines = 1)
                    T(l.third, 12f, if (now) 600 else 450, if (now) look.tx else look.tx2, lines = 1, align = if (last) TextAlign.Center else if (right) TextAlign.End else TextAlign.Start)
                }
            }
        }
    }
}

/** The introduction in three steps. It opens by itself until it was read or closed once. */
@Composable
fun Intro(s: Store) {
    val at = s.introStep
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) { T("Step ${at + 1} of 3", 13.5f, 600, look.blue, Modifier.weight(1f)); Btn("Skip", tiny = true, quiet = true, tone = look.tx2) { s.sheet = "" } }
    Column(Modifier.fillMaxWidth().heightIn(min = 330.dp), Arrangement.spacedBy(13.dp)) {      // one height for all steps, so that the buttons stay in their place
        Row(horizontalArrangement = Arrangement.spacedBy(14.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(44.dp, 72.dp), Alignment.Center) { Image(painterResource(R.drawable.icon_front), null, Modifier.requiredSize(118.dp)) }      // the picture has a wide empty edge
            T(if (at == 0) "Welcome to Molt" else if (at == 1) "ADB is already here" else if (s.ready) "Molt is ready" else "Connect Molt", 25f, 640, modifier = Modifier.weight(1f))
        }
        when (at) {
            0 -> {
                P(listOf("Molt manages the preinstalled apps of this device. It needs no PC and no root."), size = 15f)
                Point("apps", look.orange, "Choose per app", "Silence, limit, turn off or uninstall. Molt says what each app does.")
                Point("check", look.blue, "See every change first", "Nothing changes until you press *Apply*.")
                Point("undo", look.green, "Take changes back", "Molt saves how to undo a change before it makes the change.")
            }
            1 -> {
                P(listOf("ADB is the service of Android that lets a program manage apps. Molt works through it."), size = 15f)
                Point("check", look.green, "Nothing to download", "Android contains ADB, and Molt contains its own connection to it.")
                Point("setup", look.orange, "Turned on by you", "The service is off until you turn on *Wireless debugging*. Android asks for this on the screen, so Molt cannot do it for you.")
                Point("lock", look.blue, "Only this device", "Molt connects to the device that it runs on.")
            }
            else -> if (s.ready) P(listOf("It is connected and set up."), size = 15f) else {
                P(listOf("Setup opens the right page of Android for each step.", "The device has to be in a Wi-Fi network."), size = 15f)
                listOf("Turn on *Wireless debugging*.", "Pair Molt once with six digits. You type them into a notification.", "Press *Check the device*. Then all pages of Molt open.").forEachIndexed { i, x -> Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) { T("${i + 1}", 14.5f, 650, look.tx3); P(listOf(x)) } }
            }
        }
    }
    val back: @Composable () -> Unit = { if (at > 0) Btn("Back", quiet = true, tone = look.tx2) { s.introStep-- } }
    val on: @Composable (Modifier) -> Unit = { m ->
        if (at < 2) Btn("Next", m, main = true) { s.introStep++ }
        else Btn(if (s.ready) "Open Molt" else "Start setup", m, main = true) { if (s.ready) s.sheet = "" else { s.sheet = ""; s.go("setup") } }
    }
    if (tight()) { on(Modifier.fillMaxWidth()); back() } else Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) { back(); on(Modifier.weight(1f)) }
}

@Composable
private fun Point(glyph: String, tone: androidx.compose.ui.graphics.Color, title: String, text: String) = Row(horizontalArrangement = Arrangement.spacedBy(14.dp)) {
    Glyph(glyph, 22.dp, tone, modifier = Modifier.padding(top = 2.dp)); Column { T(title, 15f, 600); P(listOf(text), size = 13.5f) }
}
