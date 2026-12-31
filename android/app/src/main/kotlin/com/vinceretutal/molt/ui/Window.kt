package com.vinceretutal.molt.ui

import android.graphics.BitmapFactory
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.SizeTransform
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.scaleIn
import androidx.compose.animation.scaleOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.ScrollState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.chaquo.python.Python
import com.vinceretutal.molt.R
import com.vinceretutal.molt.Store
import com.vinceretutal.molt.objects
import com.vinceretutal.molt.strings
import com.vinceretutal.molt.text
import kotlinx.coroutines.delay
import org.json.JSONObject
import java.io.File

val PAGES = listOf(Triple("home", "Home", "green"), Triple("device", "Device", "blue"), Triple("apps", "Apps", "orange"), Triple("tweaks", "Tweaks", "blue"), Triple("repair", "Repair", "green"), Triple("undo", "Undo", "green"), Triple("setup", "Setup", "orange"))

/** The rail has room for two more. The bar does not, so on a phone the question mark and Home lead to them. */
private val RAIL = PAGES + listOf(Triple("help", "Help", "blue"), Triple("about", "About", "green"))

/** Where the entries of the menu are on the screen, for the arrows of the page Home. */
val LocalPlaces = staticCompositionLocalOf<androidx.compose.runtime.snapshots.SnapshotStateMap<String, androidx.compose.ui.geometry.Rect>> { mutableStateMapOf() }

/** The entry of the picture table for a model. */
fun Store.picture(): JSONObject? {
    val d = device ?: return null
    val all = pictures.optJSONArray("devices").objects()
    val hit = all.firstOrNull { d.text("model") in it.optJSONArray("models").strings() } ?: all.firstOrNull { it.text("name") == d.text("name") } ?: return null
    val colors = hit.getJSONArray("colors").objects().filter { it.has("file") }
    return colors.getOrNull(d.optInt("color").coerceAtMost(colors.size - 1))
}

/** The room for a page, without the bar or the rail. */
class Room(val width: Dp, val height: Dp)
val LocalRoom = compositionLocalOf { Room(400.dp, 800.dp) }

/** Whether the picture of the device stands beside the words. On a tablet that stands, it is above them. */
private fun beside(width: Dp, height: Dp) = width >= 560.dp && width > height * .95f

/** The height of what floats over the lower end of a page. Pages keep that much free space after their last element. */
val LocalBelow = compositionLocalOf { 0.dp }

/** Opens the manual at the chapter for this page. */
val LocalHelp = staticCompositionLocalOf<() -> Unit> { {} }

private val ORDER = listOf("home", "device", "apps", "review", "tweaks", "extras", "get", "repair", "undo", "setup", "log", "help", "tools", "about")
private val LOCKED = listOf("apps", "tweaks", "repair", "undo")

/**
 * The screen has one of three forms. It depends on the size of the window, and not on the kind of device, so split
 * screen, foldables and free windows get the right one too:
 *   bar          narrower than 600 dp          a bar of glass floats at the bottom, and the pages scroll under it
 *   small rail   600 to 999 dp, or very low    pictures (with a word when there is height) at the left side
 *   wide rail    1000 dp and more              pictures and words at the left side
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun Window(s: Store, pair: () -> Unit) {
    val light = s.picture()?.text("light")?.ifEmpty { null } ?: "#6D8BD0"
    val dark = when (s.colors) { "light" -> false; "dark" -> true; else -> isSystemInDarkTheme() }
    Bars(dark)
    CompositionLocalProvider(LocalLook provides rememberLook(Color(android.graphics.Color.parseColor(light)), dark), LocalGlass provides s.glass, LocalHelp provides s::help, LocalPlaces provides remember { mutableStateMapOf() }) {
        val look = look
        val veiled = s.opening || s.sheet.isNotEmpty()
        val veil by animateFloatAsState(if (veiled) 1f else 0f, tween(if (veiled) 260 else 400), label = "veil")
        BackHandler(s.sheet.isNotEmpty() || (s.page != "home" && s.run != "going")) {
            if (s.sheet.isNotEmpty()) s.sheet = ""
            else if (s.page == "extras") s.page = "tweaks"
            else if (s.page == "get") s.page = s.beforeGet
            else if (s.page == "help" || s.page == "tools" || s.page == "about") s.page = s.before
            else if (s.page == "review" && s.run == "") s.page = "apps"
            else if (s.run != "restart") s.go("home")
        }
        val pageGlass = rememberBackdrop()      // the pages: seen through the bar
        val all = rememberBackdrop()            // the pages and the bar: seen through sheets and the toast
        BoxWithConstraints(Modifier.fillMaxSize().background(look.bg)) {
            val low = maxHeight < 480.dp
            val rail = maxWidth >= 600.dp || low && maxWidth > maxHeight
            val words = maxWidth >= 1000.dp && !low
            val railWidth = if (!rail) 0.dp else if (words) 190.dp else if (low) 68.dp else 88.dp
            val beside = beside(maxWidth - railWidth, maxHeight)
            val typing = WindowInsets.isImeVisible
            val foot = WindowInsets.navigationBars.asPaddingValues().calculateBottomPadding()
            val below = foot + if (!rail && !typing) BAR + 14.dp else 8.dp
            val glow by animateFloatAsState(if (s.page == "home" || s.page == "device" || s.run == "done" || s.opening) 1f else 0f, tween(600), label = "glow")
            Box(Modifier.fillMaxSize().under(all, look.bg).then(if (veil > .01f && !calm()) Modifier.blur((18 * veil).dp) else Modifier)) {
                Box(Modifier.fillMaxSize().under(pageGlass, look.bg).drawBehind {
                    if (glow > 0) drawRect(Brush.radialGradient(0f to look.dev.copy(alpha = (.40f + .14f * (1 - look.k)) * glow), .55f to look.dev.copy(alpha = .15f * glow), 1f to look.dev.copy(alpha = 0f), center = Offset(railWidth.toPx() + (size.width - railWidth.toPx()) * if (beside) .75f else .5f, size.height * if (beside) .42f else .2f), radius = maxOf(size.width * .6f, size.height * .42f)))
                }) {
                    Row(Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.systemBars.only(WindowInsetsSides.Top + WindowInsetsSides.Horizontal)).displayCutoutPadding().imePadding()) {
                        if (rail) Rail(s, railWidth, words, low)
                        CompositionLocalProvider(LocalRoom provides Room(this@BoxWithConstraints.maxWidth - railWidth, this@BoxWithConstraints.maxHeight), LocalBelow provides below, LocalBackdrop provides null) { Pages(s, pair, Modifier.weight(1f).fillMaxHeight()) }
                    }
                }
                if (!rail && !typing) CompositionLocalProvider(LocalBackdrop provides pageGlass) { Bar(s, Modifier.align(Alignment.BottomCenter).padding(bottom = foot + 6.dp, start = 10.dp, end = 10.dp)) }
            }
            if (veil > .01f) Box(Modifier.fillMaxSize().background((if (look.dark) Color(0x73101214) else Color(0x59E9ECEF)).copy(alpha = .4f * veil)).press("Close", enabled = veiled) { if (!s.opening && s.sheet != "intro") s.sheet = "" })      // the splash screen takes the touches too, and a tap beside the introduction must not end it
            CompositionLocalProvider(LocalBackdrop provides all, LocalRoom provides Room(minOf(maxWidth, 520.dp), maxHeight)) {      // a sheet has the width of a phone at most
                Sheets(s)
                Opening(s)
                Toast(s, Modifier.align(Alignment.BottomCenter).imePadding().padding(bottom = below + if (s.page == "apps" && s.sel.isNotEmpty()) 78.dp else 8.dp, start = 16.dp, end = 16.dp))      // above the pill with the number of changes
            }
        }
    }
}

/** The signs of the status bar have to stand out from the page, also when the app does not follow the theme of the system. */
@Composable
private fun Bars(dark: Boolean) {
    val view = LocalView.current
    SideEffect {
        val w = (view.context as? android.app.Activity)?.window ?: return@SideEffect
        val both = android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS
        w.insetsController?.setSystemBarsAppearance(if (dark) 0 else both, both)
    }
}

/** The page that is on the screen. A change moves in the direction of the order of the pages. */
@Composable
private fun Pages(s: Store, pair: () -> Unit, modifier: Modifier) = AnimatedContent(s.page, modifier, transitionSpec = {
    val dir = if (ORDER.indexOf(targetState) >= ORDER.indexOf(initialState)) 1 else -1
    (fadeIn(tween(280)) + slideInVertically(spring(.8f, 300f)) { dir * it / 14 } + scaleIn(tween(320), .985f)) togetherWith (fadeOut(tween(110)) + scaleOut(tween(160), .99f)) using SizeTransform(false)
}, label = "page") { page ->
    when (page) {
        "home" -> HomePage(s)
        "device" -> DevicePage(s)
        "apps" -> AppsPage(s)
        "review" -> ReviewPage(s)
        "tweaks" -> TweaksPage(s)
        "extras" -> ExtrasPage(s)
        "get" -> GetPage(s)
        "repair" -> RepairPage(s)
        "undo" -> UndoPage(s)
        "log" -> LogPage(s)
        "help" -> HelpPage(s)
        "tools" -> ToolsPage(s)
        "about" -> AboutPage(s)
        else -> SetupPage(s, pair)
    }
}

private val BAR = 62.dp
/** The place of the page in the navigation, or -1 for pages that have none. */
private fun place(s: Store) = RAIL.indexOfFirst { it.first == when (s.page) { "review" -> "apps"; "extras" -> "tweaks"; "tools", "log" -> "help"; "get" -> ""; else -> s.page } }

/** The navigation at the bottom, a frosted pane that the page scrolls under. */
@Composable
private fun Bar(s: Store, modifier: Modifier) {
    val look = look
    val cur = place(s).let { if (it < PAGES.size) it else -1 }
    val places = LocalPlaces.current
    val x by animateFloatAsState(cur.coerceAtLeast(0).toFloat(), spring(.62f, 320f), label = "bar")
    val seen by animateFloatAsState(if (cur >= 0) 1f else 0f, tween(200), label = "seen")
    val away = kotlin.math.abs(x - cur.coerceAtLeast(0)).coerceAtMost(1f)
    val tone = look.tone(PAGES[cur.coerceAtLeast(0)].third)
    Row(modifier.widthIn(max = 520.dp).fillMaxWidth().height(BAR).pane(24.dp, if (look.dark) .70f else .66f).drawBehind {
        val w = size.width / PAGES.size; val pad = 5.dp.toPx(); val grow = 7.dp.toPx() * away
        val at = Offset(x * w + pad - grow, pad + grow * .3f); val big = Size(w - 2 * pad + 2 * grow, size.height - 2 * pad - grow * .6f); val r = CornerRadius(19.dp.toPx())
        drawRoundRect(Brush.verticalGradient(listOf(mix(tone, look.up, .34f), look.up)), at, big, r, alpha = seen * (.94f - .3f * away))
        drawRoundRect(Color.White.copy(alpha = if (look.dark) .16f else .7f), at, big, r, Stroke(1.dp.toPx()), seen)
    }) {
        PAGES.forEachIndexed { i, p ->
            val on = i == cur
            val shut = p.first in LOCKED && !s.ready
            val size by animateFloatAsState(if (on) 1.12f else 1f, spring(.45f, 400f), label = "size")
            Column(Modifier.weight(1f).fillMaxHeight().onGloballyPositioned { places[p.first] = it.boundsInRoot() }.glass(19.dp, look.tone(p.third).copy(alpha = .5f), spot = .2f).press(p.second) { s.go(p.first) }.graphicsAlpha(if (shut) .55f else 1f), Arrangement.Center, Alignment.CenterHorizontally) {
                Glyph(p.first, (21 * size).dp, look.tone(p.third)); T(p.second, held(11f, 1.05f), if (on) 650 else 550, look.tx, lines = 1)
            }
        }
    }
}

/** The navigation at the side. */
@Composable
private fun Rail(s: Store, width: Dp, words: Boolean, low: Boolean) {
    val look = look
    val cur = place(s)
    val places = LocalPlaces.current
    val step = if (words) 52.dp else if (low) 48.dp else 64.dp
    val y by animateFloatAsState(cur.coerceAtLeast(0).toFloat(), spring(.62f, 320f), label = "rail")
    Column(Modifier.width(width).fillMaxHeight().verticalScroll(rememberScrollState()).padding(if (words) 12.dp else 8.dp).navigationBarsPadding(), if (low || words) Arrangement.Top else Arrangement.Center) {
        Column(Modifier.drawBehind {
            if (cur >= 0) drawRoundRect(Brush.horizontalGradient(listOf(mix(look.tone(RAIL[cur].third), look.up, .26f), look.up)), Offset(0f, y * step.toPx()), Size(size.width, (step - 4.dp).toPx()), CornerRadius(16.dp.toPx()))
        }, verticalArrangement = Arrangement.spacedBy(4.dp)) {
            RAIL.forEachIndexed { i, p ->
                val shut = p.first in LOCKED && !s.ready
                val key = Modifier.fillMaxWidth().height(step - 4.dp).onGloballyPositioned { places[p.first] = it.boundsInRoot() }.glass(16.dp, look.tone(p.third).copy(alpha = .5f)).press(p.second) { s.go(p.first) }
                if (words) Row(key.padding(horizontal = 14.dp).graphicsAlpha(if (shut) .55f else 1f), Arrangement.spacedBy(13.dp), Alignment.CenterVertically) { Glyph(p.first, 22.dp, look.tone(p.third)); T(p.second, 15f, if (i == cur) 650 else 500, if (i == cur) look.tx else look.tx2) }
                else Column(key.semantics { contentDescription = p.second }.graphicsAlpha(if (shut) .55f else 1f), Arrangement.Center, Alignment.CenterHorizontally) { Glyph(p.first, 23.dp, look.tone(p.third)); if (!low) T(p.second, held(11.5f, 1.2f), if (i == cur) 650 else 500, if (i == cur) look.tx else look.tx2, lines = 1) }
            }
        }
    }
}

/** A short message on a clear pane. */
@Composable
private fun Toast(s: Store, modifier: Modifier) {
    var kept by remember { mutableStateOf("") }
    LaunchedEffect(s.toast) { if (s.toast.isNotEmpty()) { kept = s.toast; delay(maxOf(3000L, kept.length * 65L)); if (s.toast == kept) s.toast = "" } }
    AnimatedVisibility(s.toast.isNotEmpty(), modifier, fadeIn(tween(140)) + slideInVertically(spring(.55f, 380f)) { it }, fadeOut(tween(160)) + slideOutVertically(tween(220)) { it / 2 }) {
        Row(Modifier.widthIn(max = 520.dp).pane(23.dp, .58f, look.up, 9.dp, 16.dp).press { s.toast = "" }.padding(horizontal = 18.dp, vertical = 13.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
            if (s.toastBad) Glyph("warn", 20.dp, look.orange)
            T(kept, 14f, 600)
        }
    }
}

/** The splash screen: first the logo, then the two checks. It stays for at least 3 seconds (Store.splashShown), also when the start is faster. */
@Composable
private fun Opening(s: Store) = AnimatedVisibility(s.opening, Modifier.fillMaxSize(), fadeIn(tween(0)), fadeOut(tween(320)) + scaleOut(tween(320), 1.05f)) {
    var checks by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) { withFrameNanos { }; if (s.opening) s.splashShown(); delay(900); checks = true }
    val seen by animateFloatAsState(if (checks || s.fatal.isNotEmpty()) 1f else 0f, tween(360), label = "checks")
    Box(Modifier.fillMaxSize(), Alignment.Center) {
        Column(Modifier.padding(24.dp).widthIn(max = 380.dp).fillMaxWidth().pane(30.dp, .82f, lift = 26.dp).glass(30.dp, idle = .9f, give = 1f).verticalScroll(rememberScrollState()).padding(26.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Image(painterResource(R.drawable.icon_front), null, Modifier.size(if (LocalRoom.current.height < 480.dp) 72.dp else 150.dp))
            T(if (s.fatal.isEmpty()) "Molt" else "Molt could not start", 30f, 640)
            if (s.fatal.isEmpty()) T("by Vince Retutal", 14.5f, tone = look.tx2)
            Spacer(Modifier.height(12.dp))
            if (s.fatal.isNotEmpty()) P(listOf(s.fatal))
            else listOf("files" to "Program files", "device" to "Device").forEach { (id, name) ->
                val now = s.boot[id]
                Row(Modifier.fillMaxWidth().height(36.dp).graphicsAlpha(seen), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
                    Box(Modifier.size(22.dp), Alignment.Center) { when (now?.first) { "ok" -> Glyph("check", 20.dp, look.green, 2.6f); "warn" -> Glyph("warn", 20.dp, look.orange); "run" -> Spin(18.dp, look.blue); else -> Box(Modifier.size(6.dp).clip(RoundedCornerShape(3.dp)).background(look.tx3)) } }
                    T(now?.second ?: name, 14.5f, 500, if (now == null) look.tx3 else look.tx, lines = 1)
                }
            }
        }
    }
}

/** The question mark beside the title. It opens the manual at the chapter for the page. */
@Composable
fun HelpKey() { val open = LocalHelp.current; Box(Modifier.size(42.dp).glass(14.dp, idle = .3f).clip(RoundedCornerShape(14.dp)).background(look.up).tap("Help for this page", onClick = open), Alignment.Center) { Glyph("help", 20.dp, look.tx2) } }

/** A page that scrolls. In a wide window its column stays in the middle and does not get wider than "most". */
@Composable
fun Page(title: String, modifier: Modifier = Modifier, scroll: Boolean = true, most: Dp = 720.dp, below: Boolean = true, state: ScrollState = rememberScrollState(), end: (@Composable () -> Unit)? = { HelpKey() }, content: @Composable ColumnScope.() -> Unit) =
    Column(modifier.fillMaxSize().then(if (scroll) Modifier.verticalScroll(state) else Modifier), horizontalAlignment = Alignment.CenterHorizontally) {
        Column(Modifier.widthIn(max = most).fillMaxWidth().padding(horizontal = 16.dp).padding(top = 10.dp, bottom = if (!scroll) 0.dp else 20.dp + if (below) LocalBelow.current else 0.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            if (title.isNotEmpty()) Row(Modifier.fillMaxWidth().heightIn(min = 42.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { T(title, 27f, 640, modifier = Modifier.weight(1f)); end?.invoke() }
            content()
        }
    }

/** The first page. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun DevicePage(s: Store) {
    val d = s.device
    val room = LocalRoom.current
    val picture = s.picture()
    val bitmap = remember(picture?.text("file")) { picture?.text("file")?.let { f -> runCatching { BitmapFactory.decodeFile(File(Python.getInstance().getModule("molt.core")["DATA_DIR"].toString(), f).path)?.asImageBitmap() }.getOrNull() } }
    val words: @Composable (Modifier) -> Unit = { m ->
        Column(m, verticalArrangement = Arrangement.spacedBy(16.dp)) {
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) { Column(Modifier.weight(1f)) { T(d?.text("name") ?: "Molt", 36f, 640); if (d != null) T((if (d.text("rom").isEmpty()) "" else "${d.text("rom")} on ") + "Android ${d.text("android")}", 16f, tone = look.tx2) }; HelpKey() }
            if (d != null) Facts(listOf(Triple("Connection", if (s.connected) "Connected" else "Not connected", if (s.connected) look.green else look.orange), Triple("Model", d.text("model"), null),
                Triple("Storage", d.optJSONObject("storage")?.let { "${it.getLong("used") / 1_000_000} of ${it.getLong("total") / 1_000_000} GB used" } ?: "", null),
                Triple("Battery", d.optJSONObject("battery")?.takeIf { !it.isNull("level") }?.let { "${it.getInt("level")}%" } ?: "", null),
                Triple("Last run", d.optJSONObject("last")?.let { "${it.getString("at").take(10)}, ${it.getInt("changes")} changes" } ?: "Never", null),
                Triple("Update", if (d.optBoolean("updated")) "The system was updated since the last run" else "", look.orange)))
            if (s.ready) {
                Btn(if (s.busy["check"] == true) "Reading the ${s.kind}" else "Check for bloat", Modifier.fillMaxWidth(), main = true, busy = s.busy["check"] == true) { if (s.apps.isEmpty()) s.readApps() else s.go("apps") }
                Btn("Check after an update", Modifier.fillMaxWidth()) { s.go("repair") }
                P(listOf("The check only reads the ${s.kind}.", "Nothing changes until you press *Apply*."), size = 13.5f)
            } else {
                P(if (s.connected) listOf("This ${s.kind} is not set up yet.") else listOf("Molt has no connection to Wireless debugging.", "It needs a Wi-Fi network."))
                Btn(if (s.device == null) "Start setup" else "Continue setup", Modifier.fillMaxWidth(), main = true) { s.go("setup") }
                if (!s.connected && s.device != null) Btn("Connect again", Modifier.fillMaxWidth()) { s.connectNow() }
            }
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) { Btn("Get apps", tiny = true, quiet = true, tone = look.tx2) { s.go("get") }; Btn("Tools", tiny = true, quiet = true, tone = look.tx2) { s.tools() }; Btn("Log", tiny = true, quiet = true, tone = look.tx2) { s.page = "log" }; Btn("About Molt", tiny = true, quiet = true, tone = look.tx2) { s.about() } }
        }
    }
    val pic: @Composable (Modifier) -> Unit = { m -> if (bitmap != null) Image(bitmap, d?.text("name"), m, contentScale = ContentScale.Fit) else Image(painterResource(R.drawable.icon_front), null, m, contentScale = ContentScale.Fit) }
    if (beside(room.width, room.height)) Row(Modifier.fillMaxSize().padding(horizontal = 24.dp), Arrangement.spacedBy(24.dp), Alignment.CenterVertically) {
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), Arrangement.Center, Alignment.End) { words(Modifier.widthIn(max = 460.dp).fillMaxWidth().padding(top = 20.dp, bottom = 12.dp + LocalBelow.current)) }
        pic(Modifier.weight(1.1f).fillMaxHeight(.8f))
    } else Page("", most = 560.dp) { pic(Modifier.fillMaxWidth().height((room.height * .28f).coerceIn(110.dp, 380.dp))); words(Modifier.fillMaxWidth()) }
}

/** The commands of Molt, or the log of Android. */
@Composable
private fun LogPage(s: Store) {
    val context = LocalContext.current
    var android by remember { mutableStateOf(false) }
    DisposableEffect(Unit) { onDispose { if (android) s.call("logcat", JSONObject().put("on", false), wrong = {}) } }
    val lines = if (android) s.logcat else s.log
    Column(Modifier.fillMaxSize().padding(horizontal = 12.dp).padding(bottom = LocalBelow.current)) {
        FlowRow(Modifier.fillMaxWidth().padding(vertical = 10.dp), Arrangement.spacedBy(8.dp), Arrangement.spacedBy(8.dp)) {
            T("Log", 27f, 640)
            Seg(listOf("Molt", "Android"), if (android) 1 else 0, Modifier.width(170.dp)) { android = it == 1; s.logcat.clear(); s.call("logcat", JSONObject().put("on", android), wrong = { why -> android = false; s.say(why, true) }) }
            Btn("Copy", tiny = true) { copy(context, lines.joinToString("\n")); s.say("Log copied") }
            Btn("Clear", tiny = true) { lines.clear() }
        }
        val list = androidx.compose.foundation.lazy.rememberLazyListState()
        LaunchedEffect(lines.size) { if (lines.isNotEmpty() && !list.isScrollInProgress) list.scrollToItem(lines.size - 1) }
        androidx.compose.foundation.lazy.LazyColumn(Modifier.fillMaxSize().clip(RoundedCornerShape(18.dp)).background(look.well).padding(12.dp), list) {
            items(lines.size) { i -> val l = lines.getOrNull(i) ?: ""; T(l, 11.5f, mono = true, tone = if (" E " in l.take(40)) look.red else if (" W " in l.take(40)) look.orange else look.tx2) }
        }
    }
}

fun copy(context: Context, text: String) = context.getSystemService(ClipboardManager::class.java).setPrimaryClip(ClipData.newPlainText("Molt", text))
fun pasted(context: Context) = context.getSystemService(ClipboardManager::class.java).primaryClip?.getItemAt(0)?.coerceToText(context)?.toString() ?: ""
