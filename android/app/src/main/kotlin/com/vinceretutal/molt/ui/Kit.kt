package com.vinceretutal.molt.ui

import android.graphics.Path as APath
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.*
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.vector.PathParser
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.core.graphics.drawable.toBitmap
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** A text. Weight and round letters come from the axes of the variable font. */
@Composable
fun T(text: String, size: Float = 14.5f, w: Int = 400, tone: Color = look.tx, modifier: Modifier = Modifier, lines: Int = Int.MAX_VALUE, mono: Boolean = false, align: TextAlign = TextAlign.Start) =
    BasicText(text, modifier, type(size, w, mono).copy(color = tone, textAlign = align), overflow = TextOverflow.Ellipsis, maxLines = lines)

/** The size for a text in a place that cannot grow, such as the bar. It follows the text size of Android only up to "most". */
@Composable
fun held(size: Float, most: Float = 1.15f): Float = with(androidx.compose.ui.platform.LocalDensity.current) { minOf(size, (size * most).dp.toSp().value) }

/** How many lines a name may take. In a narrow window or with large letters it would lose its end on one line. */
const val NAME_LINES = 3

/** Whether so few letters fit into a line that text and button cannot stand side by side: a narrow window, large letters, or both. */
@Composable
fun tight(least: Int = 270) = LocalRoom.current.width.value / androidx.compose.ui.platform.LocalDensity.current.fontScale < least

/** Words, and a control at their right. Without the room for both, the control goes below the words. */
@Composable
fun Split(modifier: Modifier = Modifier, gap: Dp = 12.dp, least: Int = 270, end: @Composable () -> Unit, words: @Composable ColumnScope.() -> Unit) =
    if (tight(least) || LocalRoom.current.width < least.dp) Column(modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp)) { Column(content = words); end() }
    else Row(modifier.fillMaxWidth(), Arrangement.spacedBy(gap), Alignment.CenterVertically) { Column(Modifier.weight(1f), content = words); end() }

/** The title of a page with a search field. Without the room for both, the field goes below the title. */
@Composable
fun Searched(title: String, value: String, hint: String, onChange: (String) -> Unit, least: Int = 300, end: @Composable RowScope.() -> Unit) = Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
    val low = tight(least) || LocalRoom.current.width < least.dp       // the keys at the right keep their size when the letters are small
    Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { T(title, 27f, 640, modifier = if (low) Modifier.weight(1f) else Modifier); if (!low) Field(value, hint, Modifier.weight(1f), "find", onChange = onChange); end() }
    if (low) Field(value, hint, Modifier.fillMaxWidth(), "find", onChange = onChange)
}

/** Each sentence starts on its own line. *word* is a name on the screen. */
@Composable
fun P(lines: List<String>, modifier: Modifier = Modifier, size: Float = 14.5f, tone: Color = look.tx2, strong: Color = look.tx) {
    val text: AnnotatedString = buildAnnotatedString {
        lines.forEachIndexed { i, l ->
            if (i > 0) append("\n")
            l.split("*").forEachIndexed { n, part -> if (n % 2 == 1) withStyle(SpanStyle(color = strong, fontWeight = FontWeight(600))) { append(part) } else append(part) }
        }
    }
    BasicText(text, modifier, type(size).copy(color = tone))
}

/** Line drawings on a grid of 24 by 24, the same as in Icons.qml. */
object Icons {
    val d = mapOf(
        "home" to "M4 11.5 12 4.5l8 7M6 10v7.500A2.500 2.500 0 0 0 8.500 20h7a2.500 2.500 0 0 0 2.500-2.500V10M10 20v-5h4v5",
        "device" to "M9 2.5h6a3 3 0 0 1 3 3v13a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3v-13a3 3 0 0 1 3-3zM10.5 18.5h3",
        "apps" to "M5.2 3h3.1a2.2 2.2 0 0 1 2.2 2.2v3.1a2.2 2.2 0 0 1-2.2 2.2H5.2A2.2 2.2 0 0 1 3 8.300V5.200A2.200 2.200 0 0 1 5.200 3zM15.700 3h3.100A2.200 2.200 0 0 1 21 5.200v3.100a2.200 2.200 0 0 1-2.200 2.200h-3.100a2.200 2.200 0 0 1-2.200-2.200V5.200A2.200 2.200 0 0 1 15.700 3zM5.200 13.500h3.100a2.200 2.200 0 0 1 2.200 2.200v3.100A2.200 2.200 0 0 1 8.300 21H5.200A2.200 2.200 0 0 1 3 18.800v-3.100a2.200 2.200 0 0 1 2.200-2.200zM13.500 21v-4a3.500 3.500 0 0 1 3.500-3.500h4z",
        "tweaks" to "M3 7h9M18 7h3M3 17h3M12 17h9M18 7a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM12 17a3 3 0 1 1-6 0 3 3 0 0 1 6 0z",
        "get" to "M5.5 8.5h13l.8 11.5H4.7zM8.5 8.5V7a3.5 3.5 0 0 1 7 0v1.5M12 11v5.5M9.7 14.3l2.3 2.3 2.3-2.3",
        "repair" to "M20.5 12a8.5 8.500 0 1 1-2.600-6.100M20.500 3v4.500H16M8.500 12.200l2.400 2.400 4.600-5",
        "undo" to "M4 9h10.500a5.500 5.500 0 0 1 0 11H9M4 9l4.500-4.500M4 9l4.500 4.500",
        "setup" to "M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4",
        "log" to "M5 6h14M5 11h14M5 16h9M5 20h6",
        "check" to "M5 12.500l4.500 4.500L19 7.500", "back" to "M14.500 6l-6 6 6 6", "down" to "M6 9.500l6 6 6-6", "close" to "M6 6l12 12M18 6 6 18",
        "warn" to "M12 4 2.800 19.500h18.400zM12 10v4.500M12 17h.01", "find" to "M16.500 10.500a6 6 0 1 1-12 0 6 6 0 0 1 12 0zM15 15l5 5",
        "lock" to "M7.500 10.500h9a3 3 0 0 1 3 3V18a3 3 0 0 1-3 3h-9a3 3 0 0 1-3-3v-4.500a3 3 0 0 1 3-3zM8 10.500V7.500a4 4 0 0 1 8 0v3",
        "help" to "M20.500 12a8.500 8.500 0 1 1-17 0 8.500 8.500 0 0 1 17 0zM9.600 9.700a2.500 2.500 0 1 1 3.500 2.300c-.7.3-1.100.8-1.100 1.600v.3M12 16.700h.01",
        "about" to "M20.500 12a8.500 8.500 0 1 1-17 0 8.500 8.500 0 0 1 17 0zM12 11v5M12 8h.01")
}

/** A drawing from Icons. */
@Composable
fun Glyph(name: String, size: Dp = 22.dp, color: Color = look.tx, stroke: Float = 2f, modifier: Modifier = Modifier) {
    val path = remember(name) { PathParser().parsePathString(Icons.d[name] ?: "").toPath() }
    Canvas(modifier.size(size)) { scale(this.size.width / 24f, Offset.Zero) { drawPath(path, color, style = Stroke(stroke, cap = StrokeCap.Round, join = StrokeJoin.Round)) } }
}

/** A press without the grey wave of Android. glass() draws the light. */
@Composable
fun Modifier.press(label: String = "", role: Role = Role.Button, enabled: Boolean = true, onClick: () -> Unit) =
    clickable(remember { MutableInteractionSource() }, null, enabled, label.ifEmpty { null }, role, onClick)

/** For a control that holds only a picture: its name for TalkBack. */
@Composable
fun Modifier.tap(label: String, enabled: Boolean = true, onClick: () -> Unit) = semantics { contentDescription = label }.press(label, enabled = enabled, onClick = onClick)

/** A button: main (blue), plain or quiet. */
@Composable
fun Btn(text: String, modifier: Modifier = Modifier, main: Boolean = false, tiny: Boolean = false, quiet: Boolean = false, tone: Color = look.tx, busy: Boolean = false, enabled: Boolean = true, fill: Color? = null, onClick: () -> Unit) {
    val h = if (tiny) 38.dp else 52.dp
    val back = fill ?: if (main) look.act else if (quiet) Color.Transparent else look.up
    Row(modifier.heightIn(min = h).glass(h / 2, if (main) Color(0xFF9DBBFF).copy(alpha = .6f) else Color.Transparent, if (quiet) 0f else if (main) .55f else .32f, enabled = enabled && !busy)
        .clip(RoundedCornerShape(h / 2)).background(back).then(if (!main && !quiet && !look.dark) Modifier.border(1.dp, mix(look.tx3, look.line, .3f), RoundedCornerShape(h / 2)) else Modifier)      // white on white has no edge without the light
        .graphicsAlpha(if (enabled || busy) 1f else .45f).press(enabled = enabled && !busy, onClick = onClick).padding(horizontal = if (tiny) 16.dp else 24.dp, vertical = 6.dp),
        horizontalArrangement = Arrangement.spacedBy(9.dp, Alignment.CenterHorizontally), verticalAlignment = Alignment.CenterVertically) {
        val c = if (main) Color.White else tone
        if (busy) Spin(18.dp, c)
        T(text, if (tiny) 14f else 16f, 600, c, lines = 4, align = TextAlign.Center)
    }
}

/** Fades the whole element at once, so that parts on top of each other do not shine through. */
fun Modifier.graphicsAlpha(a: Float) = drawWithContent { drawContext.canvas.saveLayer(androidx.compose.ui.geometry.Rect(Offset.Zero, size), Paint().apply { alpha = a }); drawContent(); drawContext.canvas.restore() }

@Composable
fun Spin(size: Dp, color: Color) {
    val turn by rememberInfiniteTransition(label = "spin").animateFloat(0f, 360f, infiniteRepeatable(tween(900, easing = LinearEasing)), label = "turn")
    Canvas(Modifier.size(size)) { val s = this.size.width / 9; drawArc(color, turn, 250f, false, Offset(s, s), Size(this.size.width - 2 * s, this.size.height - 2 * s), style = Stroke(s, cap = StrokeCap.Round)) }
}

/** A switch. The key slides with a spring. */
@Composable
fun Sw(on: Boolean, label: String, tone: Color = look.blue, enabled: Boolean = true, onToggle: () -> Unit) {
    val look = look
    val t by animateFloatAsState(if (on) 1f else 0f, spring(.52f, 420f), label = "sw")
    val key by animateColorAsState(if (on) tone else look.tx3, tween(260), label = "key")
    Canvas(Modifier.size(56.dp, 32.dp).glass(16.dp, tone.copy(alpha = .7f), spot = .22f, enabled = enabled).semantics { contentDescription = label; stateDescription = if (on) "On" else "Off" }.press(role = Role.Switch, enabled = enabled, onClick = onToggle).graphicsAlpha(if (enabled) 1f else .4f)) {
        val r = CornerRadius(size.height / 2)
        drawRoundRect(look.well, cornerRadius = r)
        drawRoundRect(tone.copy(alpha = .34f * t.coerceIn(0f, 1f)), cornerRadius = r)
        val pad = 3.5.dp.toPx(); val w = 28.dp.toPx(); val h = size.height - 2 * pad; val x = pad + t * (size.width - w - 2 * pad)
        drawRoundRect(key, Offset(x, pad), Size(w, h), CornerRadius(h / 2))
        for (i in -1..1) drawRoundRect(Color.Black.copy(alpha = .24f), Offset(x + w / 2 + i * 3.4.dp.toPx() - .7.dp.toPx(), size.height / 2 - 5.dp.toPx()), Size(1.4.dp.toPx(), 10.dp.toPx()), CornerRadius(1f))
        drawLine(Color.White.copy(alpha = .45f), Offset(x + h / 3, pad + 1.2.dp.toPx()), Offset(x + w - h / 3, pad + 1.2.dp.toPx()), 1.4.dp.toPx(), StrokeCap.Round)
    }
}

/** A choice of a few words. The drop of glass stretches while it moves. */
@Composable
fun Seg(options: List<String>, index: Int, modifier: Modifier = Modifier, onPick: (Int) -> Unit) {
    val look = look
    val x by animateFloatAsState(index.coerceAtLeast(0).toFloat(), spring(.62f, 340f), label = "seg")
    val seen by animateFloatAsState(if (index >= 0) 1f else 0f, label = "seen")
    val away = kotlin.math.abs(x - index).coerceAtMost(1f)
    Box(modifier.height(42.dp).clip(RoundedCornerShape(14.dp)).background(look.well).drawWithContent {
        val pad = 3.dp.toPx(); val cell = (size.width - 2 * pad) / options.size; val grow = 5.dp.toPx() * away
        drawRoundRect(look.up, Offset(pad + x * cell - grow, pad + grow * .35f), Size(cell + 2 * grow, size.height - 2 * pad - grow * .7f), CornerRadius(11.dp.toPx()), alpha = seen)
        drawRoundRect(Color.White.copy(alpha = if (look.dark) .10f + .2f * away else .5f), Offset(pad + x * cell - grow, pad + grow * .35f), Size(cell + 2 * grow, size.height - 2 * pad - grow * .7f), CornerRadius(11.dp.toPx()), Stroke(1.dp.toPx()), seen)
        drawContent()
    }) {
        Row(Modifier.fillMaxSize().padding(3.dp)) {
            options.forEachIndexed { i, o ->
                Box(Modifier.weight(1f).fillMaxHeight().glass(11.dp, spot = .14f).press(o, Role.Tab) { onPick(i) }, contentAlignment = Alignment.Center) { T(o, held(13.5f, 1.3f), if (i == index) 650 else 500, if (i == index) look.tx else look.tx2, lines = 1) }
            }
        }
    }
}

/** A progress bar. Without a value it swims from side to side. */
@Composable
fun Track(value: Float?, modifier: Modifier = Modifier, tone: Color = look.blue) {
    val look = look
    val v by animateFloatAsState(value ?: 0f, spring(.7f, 120f), label = "track")
    val swim by rememberInfiniteTransition(label = "swim").animateFloat(0f, 1f, infiniteRepeatable(tween(1300, easing = FastOutSlowInEasing), RepeatMode.Reverse), label = "swim")
    Canvas(modifier.height(28.dp)) {
        val pad = 4.dp.toPx(); val w = 44.dp.toPx(); val h = size.height - 2 * pad; val x = pad + (size.width - w - 2 * pad) * (if (value == null) swim else v.coerceIn(0f, 1f))
        drawRoundRect(look.well, cornerRadius = CornerRadius(size.height / 2))
        if (value != null) drawRoundRect(tone.copy(alpha = .24f), Offset(pad, pad), Size(x + w - pad, h), CornerRadius(h / 2))
        drawRoundRect(tone, Offset(x, pad), Size(w, h), CornerRadius(h / 2))
        for (i in 0..5) drawRoundRect(Color.Black.copy(alpha = .22f), Offset(x + w / 2 + (i - 2.5f) * 3.8.dp.toPx(), size.height / 2 - 5.dp.toPx()), Size(1.4.dp.toPx(), 10.dp.toPx()), CornerRadius(1f))
    }
}

/** The surface of a group of rows. Content lies on solid color, never on glass. */
@Composable
fun Panel(modifier: Modifier = Modifier, pad: Dp = 0.dp, content: @Composable ColumnScope.() -> Unit) = Column(modifier.fillMaxWidth().clip(RoundedCornerShape(20.dp)).background(look.pane).padding(pad), content = content)

@Composable
fun Line(start: Dp = 64.dp) = Box(Modifier.fillMaxWidth().padding(start = start, end = 16.dp).height(1.dp).background(look.line))

/** Content that opens and closes. */
@Composable
fun Fold(open: Boolean, content: @Composable () -> Unit) = AnimatedVisibility(open, enter = expandVertically(spring(.85f, 380f)) + fadeIn(tween(200)), exit = shrinkVertically(spring(1f, 480f)) + fadeOut(tween(140))) { content() }

/** A text field. */
@Composable
fun Field(value: String, hint: String, modifier: Modifier = Modifier, icon: String = "", mono: Boolean = false, lines: Int = 1, options: KeyboardOptions = KeyboardOptions.Default, onChange: (String) -> Unit) {
    val look = look
    BasicTextField(value, onChange, modifier.clip(RoundedCornerShape(14.dp)).background(look.well), textStyle = type(15f, 400, mono).copy(color = look.tx), singleLine = lines == 1, minLines = lines, maxLines = lines * 3, cursorBrush = SolidColor(look.blue), keyboardOptions = options, keyboardActions = KeyboardActions.Default,
        decorationBox = { inner -> Row(Modifier.padding(horizontal = 13.dp, vertical = 10.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(9.dp)) {
            if (icon.isNotEmpty()) Glyph(icon, 18.dp, look.tx3)
            Box(Modifier.weight(1f)) { if (value.isEmpty()) T(hint, 15f, tone = look.tx3, lines = 1); inner() }
            if (icon.isNotEmpty() && value.isNotEmpty()) Glyph("close", 16.dp, look.tx3, modifier = Modifier.tap("Clear") { onChange("") })
        } })
}

/** The icon of an app, from Android itself. "peeled" lifts its skin from the lower left corner. */
@Composable
fun AppIcon(pkg: String, size: Dp = 40.dp, peeled: Boolean = false, gray: Boolean = peeled) {
    val context = LocalContext.current
    val look = look
    val picture by produceState<ImageBitmap?>(cache[pkg], pkg) {
        if (value == null) value = withContext(Dispatchers.IO) {
            val pm = context.packageManager
            @Suppress("DEPRECATION")
            runCatching { pm.getApplicationInfo(pkg, android.content.pm.PackageManager.MATCH_DISABLED_COMPONENTS or android.content.pm.PackageManager.MATCH_UNINSTALLED_PACKAGES).loadIcon(pm).toBitmap(144, 144).asImageBitmap() }.getOrNull()?.also { cache[pkg] = it }
        }
    }
    val p by animateFloatAsState(if (peeled) 1f else 0f, spring(.55f, 160f), label = "peel")
    val g by animateFloatAsState(if (gray) 1f else 0f, tween(400), label = "gray")
    Canvas(Modifier.size(size)) {
        val s = this.size.width; val f = s * .42f * p.coerceAtLeast(0f)
        // the part that stays: everything right of the fold
        val stay = Path().apply { moveTo(0f, 0f); lineTo(s, 0f); lineTo(s, s); lineTo(f, s); lineTo(0f, s - f); close() }
        val bitmap = picture
        withTransform({ clipPath(stay) }) {
            if (bitmap != null) drawImage(bitmap, dstSize = androidx.compose.ui.unit.IntSize(s.toInt(), s.toInt()), colorFilter = if (g > .01f) ColorFilter.colorMatrix(ColorMatrix().apply { setToSaturation(1f - .62f * g) }) else null, filterQuality = FilterQuality.High)
            else drawRoundRect(look.up, cornerRadius = CornerRadius(s * .27f))
            if (f > 1f) drawPath(Path().apply { moveTo(0f, s - f); lineTo(f, s); lineTo(f * 1.25f, s - f * .55f); lineTo(f * .55f, s - f * 1.25f); close() }, Brush.linearGradient(listOf(Color.Black.copy(alpha = .5f), Color.Transparent), Offset(f * .5f, s - f * .5f), Offset(f * .95f, s - f * .95f)))
        }
        if (f > 1f) { // the skin itself, folded over
            val skin = Path().apply { moveTo(0f, s - f); lineTo(f, s); cubicTo(f * 1.02f, s - f * .45f, f * .98f, s - f * .78f, f * .80f, s - f * .80f); cubicTo(f * .78f, s - f * .98f, f * .45f, s - f * 1.02f, 0f, s - f); close() }
            drawPath(skin, Brush.linearGradient(listOf(Color(0xFFB2ADA6), Color(0xFFFFFDFB), Color(0xFFDDD9D3)), Offset(f * .5f, s - f * .5f), Offset(f * .9f, s - f * .9f)))
        }
    }
}
private val cache = object : LinkedHashMap<String, ImageBitmap>(300, .7f, true) { override fun removeEldestEntry(e: MutableMap.MutableEntry<String, ImageBitmap>?) = size > 500 }

/** Names and values below each other. Empty values are left out. */
@Composable
fun Facts(list: List<Triple<String, String, Color?>>, modifier: Modifier = Modifier, gap: Dp = 112.dp) = Column(modifier, verticalArrangement = Arrangement.spacedBy(7.dp)) {
    val low = tight(230)      // then the name stands above its value
    list.filter { it.second.isNotEmpty() }.forEach { (a, b, c) -> if (low || androidx.compose.ui.platform.LocalDensity.current.fontScale > 1.35f) Column { T(a, 13.5f, tone = look.tx3); T(b, 13.5f, if (c != null && c != look.tx) 600 else 400, c ?: look.tx, mono = a == "Package") } else Row { T(a, 13.5f, tone = look.tx3, modifier = Modifier.width(gap).padding(end = 10.dp)); T(b, 13.5f, if (c != null && c != look.tx) 600 else 400, c ?: look.tx, mono = a == "Package") } }
}
