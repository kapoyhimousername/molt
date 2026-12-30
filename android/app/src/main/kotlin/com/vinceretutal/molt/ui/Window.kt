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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.blur
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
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

val PAGES = listOf(Triple("device", "Device", "blue"), Triple("apps", "Apps", "orange"), Triple("tweaks", "Tweaks", "blue"), Triple("repair", "Repair", "green"), Triple("undo", "Undo", "green"), Triple("setup", "Setup", "orange"))

/** The entry of the picture table for a model. */
fun Store.picture(): JSONObject? {
    val d = device ?: return null
    val all = pictures.optJSONArray("devices").objects()
    val hit = all.firstOrNull { d.text("model") in it.optJSONArray("models").strings() } ?: all.firstOrNull { it.text("name") == d.text("name") } ?: return null
    val colors = hit.getJSONArray("colors").objects().filter { it.has("file") }
    return colors.getOrNull(d.optInt("color").coerceAtMost(colors.size - 1))
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun Window(s: Store, pair: () -> Unit) {
    val light = s.picture()?.text("light")?.ifEmpty { null } ?: "#6D8BD0"
    CompositionLocalProvider(LocalLook provides rememberLook(Color(android.graphics.Color.parseColor(light)), isSystemInDarkTheme())) {
        val look = look
        val veiled = s.opening || s.sheet.isNotEmpty()
        val veil by animateFloatAsState(if (veiled) 1f else 0f, tween(if (veiled) 260 else 400), label = "veil")
        BackHandler(s.sheet.isNotEmpty() || (s.page != "device" && s.run != "going")) { if (s.sheet.isNotEmpty()) s.sheet = "" else if (s.page == "extras") s.page = "tweaks" else if (s.page == "review" && s.run == "") s.page = "apps" else if (s.run != "restart") s.go("device") }
        BoxWithConstraints(Modifier.fillMaxSize().background(look.bg)) {
            val wide = maxWidth >= 700.dp
            val glow by animateFloatAsState(if (s.page == "device" || s.run == "done" || s.opening) 1f else 0f, tween(600), label = "glow")
            Box(Modifier.fillMaxSize().drawBehind {
                if (glow > 0) drawRect(Brush.radialGradient(0f to look.dev.copy(alpha = (.40f + .14f * (1 - look.k)) * glow), .55f to look.dev.copy(alpha = .15f * glow), 1f to look.dev.copy(alpha = 0f), center = Offset(size.width * if (wide) .75f else .5f, size.height * if (wide) .42f else .26f), radius = maxOf(size.width * .6f, size.height * .42f)))
            }.then(if (veil > .01f && !calm()) Modifier.blur((18 * veil).dp) else Modifier)) {
                val pages: @Composable (Modifier) -> Unit = { m ->
                    AnimatedContent(s.page, m, transitionSpec = {
                        val names = listOf("device", "apps", "review", "tweaks", "extras", "repair", "undo", "setup", "log")
                        val dir = if (names.indexOf(targetState) >= names.indexOf(initialState)) 1 else -1
                        (fadeIn(tween(280)) + slideInVertically(spring(.8f, 300f)) { dir * it / 14 } + scaleIn(tween(320), .985f)) togetherWith (fadeOut(tween(110)) + scaleOut(tween(160), .99f)) using SizeTransform(false)
                    }, label = "page") { page ->
                        when (page) {
                            "device" -> DevicePage(s, wide)
                            "apps" -> AppsPage(s)
                            "review" -> ReviewPage(s)
                            "tweaks" -> TweaksPage(s, wide)
                            "extras" -> ExtrasPage(s)
                            "repair" -> RepairPage(s)
                            "undo" -> UndoPage(s)
                            "log" -> LogPage(s)
                            else -> SetupPage(s, pair)
                        }
                    }
                }
                if (wide) Row(Modifier.fillMaxSize().systemBarsPadding().imePadding()) { Rail(s); pages(Modifier.weight(1f).fillMaxHeight()) }
                else Column(Modifier.fillMaxSize().statusBarsPadding().imePadding()) { pages(Modifier.weight(1f).fillMaxWidth()); if (!WindowInsets.isImeVisible) Bar(s) }
            }
            if (veil > .01f) Box(Modifier.fillMaxSize().background((if (look.dark) Color(0x73101214) else Color(0x59E9ECEF)).copy(alpha = .4f * veil)).press("Close", enabled = s.sheet.isNotEmpty()) { s.sheet = "" })
            Sheets(s)
            Opening(s)
            Toast(s, Modifier.align(Alignment.BottomCenter).navigationBarsPadding().padding(bottom = if (wide) 20.dp else 88.dp, start = 16.dp, end = 16.dp))
        }
    }
}

@Composable
private fun Bar(s: Store) {
    val look = look
    val cur = PAGES.indexOfFirst { it.first == when (s.page) { "review" -> "apps"; "extras" -> "tweaks"; else -> s.page } }
    val x by animateFloatAsState(cur.coerceAtLeast(0).toFloat(), spring(.62f, 320f), label = "bar")
    val away = kotlin.math.abs(x - cur).coerceAtMost(1f)
    Box(Modifier.background(look.bg).navigationBarsPadding().padding(horizontal = 10.dp, vertical = 6.dp)) {
        Row(Modifier.fillMaxWidth().height(62.dp).clip(RoundedCornerShape(24.dp)).background(look.pane).drawBehind {
            if (cur < 0) return@drawBehind
            val w = size.width / PAGES.size; val pad = 5.dp.toPx(); val grow = 7.dp.toPx() * away
            val c = look.tone(PAGES[cur].third)
            drawRoundRect(Brush.verticalGradient(listOf(mix(c, look.up, .30f), look.up)), Offset(x * w + pad - grow, pad + grow * .3f), Size(w - 2 * pad + 2 * grow, size.height - 2 * pad - grow * .6f), CornerRadius(19.dp.toPx()))
        }) {
            PAGES.forEachIndexed { i, p ->
                val on = i == cur
                val shut = p.first in listOf("apps", "tweaks", "repair", "undo") && !s.ready
                val size by animateFloatAsState(if (on) 1.12f else 1f, spring(.45f, 400f), label = "size")
                Column(Modifier.weight(1f).fillMaxHeight().glass(19.dp, look.tone(p.third).copy(alpha = .5f), spot = .2f).press(p.second) { s.go(p.first) }.graphicsAlpha(if (shut) .5f else 1f), Arrangement.Center, Alignment.CenterHorizontally) {
                    Glyph(p.first, (21 * size).dp, look.tone(p.third)); T(p.second, 11f, if (on) 650 else 500, if (on) look.tx else look.tx2, lines = 1)
                }
            }
        }
    }
}

@Composable
private fun Rail(s: Store) {
    val look = look
    val cur = PAGES.indexOfFirst { it.first == when (s.page) { "review" -> "apps"; "extras" -> "tweaks"; else -> s.page } }
    val y by animateFloatAsState(cur.coerceAtLeast(0).toFloat(), spring(.62f, 320f), label = "rail")
    Column(Modifier.width(190.dp).fillMaxHeight().padding(12.dp)) {
        Column(Modifier.drawBehind {
            if (cur >= 0) drawRoundRect(Brush.horizontalGradient(listOf(mix(look.tone(PAGES[cur].third), look.up, .26f), look.up)), Offset(0f, y * 52.dp.toPx()), Size(size.width, 48.dp.toPx()), CornerRadius(16.dp.toPx()))
        }, verticalArrangement = Arrangement.spacedBy(4.dp)) {
            PAGES.forEachIndexed { i, p ->
                val shut = p.first in listOf("apps", "tweaks", "repair", "undo") && !s.ready
                Row(Modifier.fillMaxWidth().height(48.dp).glass(16.dp, look.tone(p.third).copy(alpha = .5f)).press(p.second) { s.go(p.first) }.padding(horizontal = 14.dp).graphicsAlpha(if (shut) .55f else 1f), Arrangement.spacedBy(13.dp), Alignment.CenterVertically) {
                    Glyph(p.first, 22.dp, look.tone(p.third)); T(p.second, 15f, if (i == cur) 650 else 500, if (i == cur) look.tx else look.tx2)
                }
            }
        }
    }
}

@Composable
private fun Toast(s: Store, modifier: Modifier) {
    var kept by remember { mutableStateOf("") }
    LaunchedEffect(s.toast) { if (s.toast.isNotEmpty()) { kept = s.toast; delay(maxOf(3000L, kept.length * 65L)); if (s.toast == kept) s.toast = "" } }
    AnimatedVisibility(s.toast.isNotEmpty(), modifier, fadeIn(tween(140)) + slideInVertically(spring(.55f, 380f)) { it }, fadeOut(tween(160)) + slideOutVertically(tween(220)) { it / 2 }) {
        Row(Modifier.shadow(18.dp, RoundedCornerShape(24.dp)).clip(RoundedCornerShape(24.dp)).background(look.tx).press { s.toast = "" }.padding(horizontal = 18.dp, vertical = 13.dp), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
            if (s.toastBad) Glyph("warn", 20.dp, if (look.dark) Color(0xFFA8360B) else Color(0xFFFF9A6E))
            T(kept, 14f, 600, look.bg)
        }
    }
}

@Composable
private fun Opening(s: Store) = AnimatedVisibility(s.opening, Modifier.fillMaxSize(), fadeIn(tween(0)), fadeOut(tween(320)) + scaleOut(tween(320), 1.05f)) {
    Box(Modifier.fillMaxSize(), Alignment.Center) {
        Column(Modifier.padding(24.dp).widthIn(max = 380.dp).fillMaxWidth().shadow(30.dp, RoundedCornerShape(30.dp)).glass(30.dp, idle = .9f, give = 1f).clip(RoundedCornerShape(30.dp)).background(look.pane).padding(26.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Image(painterResource(R.drawable.icon_front), null, Modifier.size(150.dp))
            T(if (s.fatal.isEmpty()) "Molt" else "Molt could not start", 26f, 640)
            Spacer(Modifier.height(12.dp))
            if (s.fatal.isNotEmpty()) P(listOf(s.fatal))
            else listOf("files" to "Program files", "device" to "Device").forEach { (id, name) ->
                val now = s.boot[id]
                Row(Modifier.fillMaxWidth().height(36.dp), Arrangement.spacedBy(12.dp), Alignment.CenterVertically) {
                    Box(Modifier.size(22.dp), Alignment.Center) { when (now?.first) { "ok" -> Glyph("check", 20.dp, look.green, 2.6f); "warn" -> Glyph("warn", 20.dp, look.orange); "run" -> Spin(18.dp, look.blue); else -> Box(Modifier.size(6.dp).clip(RoundedCornerShape(3.dp)).background(look.tx3)) } }
                    T(now?.second ?: name, 14.5f, 500, if (now == null) look.tx3 else look.tx, lines = 1)
                }
            }
        }
    }
}

@Composable
fun Page(title: String, modifier: Modifier = Modifier, scroll: Boolean = true, content: @Composable ColumnScope.() -> Unit) =
    Column(modifier.fillMaxSize().then(if (scroll) Modifier.verticalScroll(rememberScrollState()) else Modifier).padding(horizontal = 16.dp).padding(top = 10.dp, bottom = if (scroll) 24.dp else 0.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        if (title.isNotEmpty()) T(title, 27f, 640)
        content()
    }

@Composable
private fun DevicePage(s: Store, wide: Boolean) {
    val d = s.device
    val picture = s.picture()
    val bitmap = remember(picture?.text("file")) { picture?.text("file")?.let { f -> runCatching { BitmapFactory.decodeFile(File(Python.getInstance().getModule("molt.core")["DATA_DIR"].toString(), f).path)?.asImageBitmap() }.getOrNull() } }
    val words: @Composable (Modifier) -> Unit = { m ->
        Column(m, verticalArrangement = Arrangement.spacedBy(16.dp)) {
            Column { T(d?.text("name") ?: "Molt", 36f, 640); if (d != null) T((if (d.text("rom").isEmpty()) "" else "${d.text("rom")} on ") + "Android ${d.text("android")}", 16f, tone = look.tx2) }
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
                if (!s.connected && s.device != null) Btn("Connect again", Modifier.fillMaxWidth()) { s.look() }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { Btn("Log", tiny = true, quiet = true, tone = look.tx2) { s.page = "log" }; Btn("About Molt", tiny = true, quiet = true, tone = look.tx2) { s.sheet = "about" } }
        }
    }
    val pic: @Composable (Modifier) -> Unit = { m -> if (bitmap != null) Image(bitmap, d?.text("name"), m, contentScale = ContentScale.Fit) else Image(painterResource(R.drawable.icon_front), null, m, contentScale = ContentScale.Fit) }
    if (wide) Row(Modifier.fillMaxSize().padding(24.dp), Arrangement.spacedBy(24.dp), Alignment.CenterVertically) { words(Modifier.weight(1f).verticalScroll(rememberScrollState())); pic(Modifier.weight(1.1f).fillMaxHeight(.8f)) }
    else Page("") { pic(Modifier.fillMaxWidth().height(230.dp)); words(Modifier.fillMaxWidth()) }
}

@Composable
private fun LogPage(s: Store) {
    val context = LocalContext.current
    Column(Modifier.fillMaxSize().padding(horizontal = 12.dp)) {
        Row(Modifier.fillMaxWidth().padding(vertical = 10.dp), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
            T("Log", 27f, 640, modifier = Modifier.weight(1f))
            Btn("Copy", tiny = true) { copy(context, s.log.joinToString("\n")); s.say("Log copied") }
            Btn("Clear", tiny = true) { s.log.clear() }
        }
        val list = androidx.compose.foundation.lazy.rememberLazyListState()
        LaunchedEffect(s.log.size) { if (s.log.isNotEmpty()) list.scrollToItem(s.log.size - 1) }
        androidx.compose.foundation.lazy.LazyColumn(Modifier.fillMaxSize().clip(RoundedCornerShape(18.dp)).background(look.well).padding(12.dp), list) {
            items(s.log.size) { i -> val l = s.log.getOrNull(i) ?: ""; T(l, 11.5f, mono = true, tone = if (" E " in l.take(40)) look.red else if (" W " in l.take(40)) look.orange else look.tx2) }
        }
    }
}

fun copy(context: Context, text: String) = context.getSystemService(ClipboardManager::class.java).setPrimaryClip(ClipData.newPlainText("Molt", text))
fun pasted(context: Context) = context.getSystemService(ClipboardManager::class.java).primaryClip?.getItemAt(0)?.coerceToText(context)?.toString() ?: ""
