package com.vinceretutal.molt.ui

import android.graphics.RuntimeShader
import android.graphics.Shader
import android.os.Build
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.RoundRect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.asComposeRenderEffect
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.graphics.layer.GraphicsLayer
import androidx.compose.ui.graphics.layer.drawLayer
import androidx.compose.ui.graphics.rememberGraphicsLayer
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import kotlin.math.ceil

/*
 * Liquid glass. A pane shows the content below it, blurred, and bends it at its edge, like shaders/pane.frag on the PC.
 *
 * Where glass belongs (docs/window.md, "Glass"):
 *   clear    cover about 0.55   small panes with a few bold words: the toast and the pill with the number of changes
 *   frosted  cover 0.70 to 0.85 panes with several words: the bar at the bottom, the header of the list, sheets
 *   solid    no pane            rows, text to read, buttons inside a page
 * A pane never lies on another pane of the same page, and it never samples a source that contains the pane itself.
 *
 * Android 13 and newer: blur and lens. Android 12: blur. Android 11, animations off, or "Solid" in About: a solid color.
 */

/** A picture of the content that panes float over. The content draws into "layer" once, and every pane reads that layer. */
class Backdrop(val layer: GraphicsLayer) { var at by mutableStateOf(Offset.Zero) }

/** One backdrop for as long as this part of the screen exists. */
@Composable
fun rememberBackdrop(): Backdrop { val l = rememberGraphicsLayer(); return remember(l) { Backdrop(l) } }

/** The backdrop for the panes of this part of the screen. */
val LocalBackdrop = compositionLocalOf<Backdrop?> { null }

/** Whether the user wants glass (About, "Glass"). */
val LocalGlass = compositionLocalOf { true }

/** Marks the content that lies under the panes. "ground" fills the gaps between its parts. */
fun Modifier.under(b: Backdrop, ground: Color) = onGloballyPositioned { b.at = it.positionInRoot() }.drawWithContent {
    b.layer.record { drawRect(ground); this@drawWithContent.drawContent() }
    drawLayer(b.layer)
}

private const val LENS = """
uniform shader source; uniform float2 size; uniform float4 tint; uniform float radius; uniform float pad; uniform float depth; uniform float dark; uniform float px;
float box(float2 p) { float2 q = abs(p - size * 0.5) - size * 0.5 + radius; return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - radius; }
float3 under(float2 p) { float4 c = float4(source.eval(p + pad)); return c.rgb + tint.rgb * (1.0 - c.a); }
half4 main(float2 xy) {
    float2 p = xy - pad;
    float d = box(p), mask = clamp(0.5 - d, 0.0, 1.0);
    if (mask <= 0.0) return half4(0.0);
    float2 n = normalize(float2(box(p + float2(1.0, 0.0)) - box(p - float2(1.0, 0.0)), box(p + float2(0.0, 1.0)) - box(p - float2(0.0, 1.0))) + float2(0.00001));
    float t = clamp(1.0 + d / depth, 0.0, 1.0), bend = (1.0 - sqrt(1.0 - t * t)) * depth * 1.7;
    float3 c = float3(under(p - n * bend * 0.9).r, under(p - n * bend).g, under(p - n * bend * 1.1).b);
    c = clamp(mix(float3(dot(c, float3(0.3, 0.59, 0.11))), c, 1.35), 0.0, 1.0);
    c = mix(c, tint.rgb, tint.a * (1.0 - 0.35 * t * t));
    float top = max(dot(n, float2(-0.35, -0.94)), 0.0), low = max(dot(n, float2(0.35, 0.94)), 0.0), x = (-d / px - 0.8) / 0.9, rim = exp(-x * x);
    c += rim * (0.10 + 0.42 * top + 0.18 * low) * mix(0.9, 0.7, dark) + t * t * 0.05;
    c -= rim * (1.0 - dark) * low * 0.10;
    return half4(half3(clamp(c, 0.0, 1.0)), 1.0) * half(mask);
}
"""

/** What the effect was made from, so that it is made again only after a change. */
private class Kept { var key: List<Any> = emptyList(); val lens = if (Build.VERSION.SDK_INT >= 33) RuntimeShader(LENS) else null }

/** A pane of glass below the content of this element. "cover" is the part of the tint that lies over the blurred picture. */
@Composable
fun Modifier.pane(radius: Dp, cover: Float, tint: Color = look.pane, frost: Dp = 12.dp, lift: Dp = 12.dp): Modifier {
    val look = look
    val from = LocalBackdrop.current
    val shape = RoundedCornerShape(radius)
    if (from == null || Build.VERSION.SDK_INT < 31 || calm() || !LocalGlass.current) return shadow(lift, shape).clip(shape).background(tint).border(1.dp, look.line, shape)
    val own = rememberGraphicsLayer()
    val kept = remember { Kept() }
    var at by remember { mutableStateOf(Offset.Zero) }
    return shadow(lift, shape, clip = false).onGloballyPositioned { at = it.positionInRoot() }.drawBehind {
        if (size.minDimension < 2f) return@drawBehind
        val pad = 20.dp.toPx(); val r = minOf(radius.toPx(), size.minDimension / 2); val blur = frost.toPx()
        val key = listOf<Any>(size, tint, cover, look.k, density, r)
        if (key != kept.key) {
            kept.key = key
            val soft = android.graphics.RenderEffect.createBlurEffect(blur, blur, Shader.TileMode.CLAMP)
            val lens = kept.lens
            own.renderEffect = if (Build.VERSION.SDK_INT >= 33 && lens != null) {
                lens.setFloatUniform("size", size.width, size.height)
                lens.setFloatUniform("tint", tint.red, tint.green, tint.blue, cover)
                lens.setFloatUniform("radius", r); lens.setFloatUniform("pad", pad); lens.setFloatUniform("px", density); lens.setFloatUniform("dark", look.k)
                lens.setFloatUniform("depth", minOf(16.dp.toPx(), size.minDimension / 3))
                android.graphics.RenderEffect.createChainEffect(android.graphics.RenderEffect.createRuntimeShaderEffect(lens, "source"), soft).asComposeRenderEffect()
            } else soft.asComposeRenderEffect()
        }
        // A little larger than the pane, so that the blur has content beyond the edge.
        own.record(IntSize(ceil(size.width + 2 * pad).toInt(), ceil(size.height + 2 * pad).toInt())) { translate(from.at.x - at.x + pad, from.at.y - at.y + pad) { drawLayer(from.layer) } }
        if (kept.lens != null) translate(-pad, -pad) { drawLayer(own) }
        else clipPath(Path().apply { addRoundRect(RoundRect(Rect(Offset.Zero, size), CornerRadius(r))) }) {
            translate(-pad, -pad) { drawLayer(own) }
            drawRect(tint.copy(alpha = cover))
            drawRoundRect(Color.White.copy(alpha = if (look.dark) .16f else .6f), cornerRadius = CornerRadius(r), style = androidx.compose.ui.graphics.drawscope.Stroke(1.dp.toPx()))
        }
    }
}
