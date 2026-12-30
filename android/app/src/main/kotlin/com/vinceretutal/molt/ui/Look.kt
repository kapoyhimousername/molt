package com.vinceretutal.molt.ui

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.runtime.Composable
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.getValue
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.ExperimentalTextApi
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontVariation
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import com.vinceretutal.molt.R
import kotlin.math.cbrt
import kotlin.math.pow

/** The colors of the app: the same mixes as in the window on the PC. "k" runs from light (0) to dark (1). */
class Look(val dev: Color, val k: Float) {
    private fun two(night: Color, day: Color) = Color(night.red * k + day.red * (1 - k), night.green * k + day.green * (1 - k), night.blue * k + day.blue * (1 - k), night.alpha * k + day.alpha * (1 - k))
    val dark = k > 0.5f
    val bg = two(mix(dev, Color(0xFF17191C), .09f), mix(dev, Color(0xFFEEF0F3), .13f))
    val pane = two(mix(dev, Color(0xFF23262A), .08f), mix(dev, Color.White, .02f))
    val up = two(mix(dev, Color(0xFF383D43), .09f), Color.White)
    val line = two(mix(dev, Color(0xFF3A3F45), .08f), mix(dev, Color(0xFFDDE1E6), .14f))
    val well = two(mix(dev, Color(0xFF0F1113), .05f), mix(dev, Color(0xFFD9DDE2), .16f))
    val tx = two(Color(0xFFF5F6F7), Color(0xFF14171A))
    val tx2 = two(Color(0xFFC9CDD2), Color(0xFF40474E))
    val tx3 = two(Color(0xFFA9AFB6), Color(0xFF535B63))
    val blue = two(Color(0xFF8DB2FF), Color(0xFF1D4BB8))
    val green = two(Color(0xFF6BD79B), Color(0xFF12663A))
    val orange = two(Color(0xFFFF9A6E), Color(0xFFA8360B))
    val red = two(Color(0xFFFF8F8F), Color(0xFFA81E1E))
    val act = two(Color(0xFF3A69DB), Color(0xFF2451B4))
    /** A color by its name. Blue: turn off and limit. Green: silent, done, connected. Orange: uninstall and warnings. */
    fun tone(name: String) = when (name) { "blue" -> blue; "green" -> green; "orange" -> orange; "red" -> red; else -> tx2 }
}

val LocalLook = compositionLocalOf { Look(Color(0xFF79A878), 1f) }
val look @Composable get() = LocalLook.current

/** The colors for this device and theme. Both change slowly. */
@Composable
fun rememberLook(dev: Color, dark: Boolean): Look {
    val d by animateColorAsState(dev, tween(700), label = "dev")
    val k by animateFloatAsState(if (dark) 1f else 0f, tween(460), label = "k")
    return Look(d, k)
}

private fun lin(x: Float) = if (x <= .04045f) x / 12.92f else ((x + .055f) / 1.055f).pow(2.4f)
private fun gam(x: Float): Float { val v = x.coerceIn(0f, 1f); return if (v <= .0031308f) v * 12.92f else 1.055f * v.pow(1 / 2.4f) - .055f }
private fun lab(c: Color): FloatArray {
    val r = lin(c.red); val g = lin(c.green); val b = lin(c.blue)
    val l = cbrt(.41222147f * r + .53633254f * g + .05144599f * b); val m = cbrt(.2119035f * r + .68069955f * g + .10739696f * b); val s = cbrt(.08830246f * r + .28171884f * g + .6299787f * b)
    return floatArrayOf(.21045426f * l + .7936178f * m - .00407205f * s, 1.9779985f * l - 2.4285922f * m + .4505937f * s, .02590404f * l + .78277177f * m - .80867577f * s)
}

/** "part" of a in b, mixed in the OKLab space. */
fun mix(a: Color, b: Color, part: Float): Color {
    val x = lab(a); val y = lab(b)
    val p = FloatArray(3) { x[it] * part + y[it] * (1 - part) }
    val l = (p[0] + .39633778f * p[1] + .21580376f * p[2]).pow(3); val m = (p[0] - .10556135f * p[1] - .06385417f * p[2]).pow(3); val s = (p[0] - .08948418f * p[1] - 1.2914856f * p[2]).pow(3)
    return Color(gam(4.0767417f * l - 3.3077116f * m + .23096993f * s), gam(-1.268438f * l + 2.6097574f * m - .3413194f * s), gam(-.0041960863f * l - .7034186f * m + 1.7076147f * s))
}

@OptIn(ExperimentalTextApi::class)
private fun flex(weight: Int, round: Float) = Font(R.font.flex, FontWeight(weight), variationSettings = FontVariation.Settings(FontVariation.weight(weight), FontVariation.Setting("ROND", round)))
private val plain = FontFamily(flex(400, 0f), flex(500, 0f), flex(600, 0f), flex(650, 0f))
private val soft = FontFamily(flex(400, 60f), flex(600, 60f), flex(640, 60f))
private val code = FontFamily(Font(R.font.code))

/** Google Sans Flex, or Google Sans Code for logs. */
fun type(size: Float, weight: Int = 400, mono: Boolean = false) = TextStyle(fontFamily = if (mono) code else if (size >= 17) soft else plain, fontWeight = FontWeight(weight), fontSize = size.sp,
    lineHeight = if (size >= 30) 1.12.em else 1.38.em, letterSpacing = if (size >= 30) (-0.02).em else 0.em)
