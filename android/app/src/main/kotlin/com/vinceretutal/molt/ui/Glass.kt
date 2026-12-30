package com.vinceretutal.molt.ui

import android.graphics.RuntimeShader
import android.os.Build
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearOutSlowInEasing
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.runtime.Composable
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ShaderBrush
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.Dp
import kotlinx.coroutines.launch

// The same light as shaders/glass.frag on the PC.
private const val LIGHT = """
uniform float2 size; uniform float2 light; uniform float2 ringAt; uniform float4 tint;
uniform float radius; uniform float amount; uniform float ring; uniform float dark; uniform float idle; uniform float spot; uniform float px;
float box(float2 p) { float2 q = abs(p - size * 0.5) - size * 0.5 + radius; return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - radius; }
float band(float depth, float at, float width) { float x = (depth - at) / width; return exp(-x * x); }
half4 main(float2 p) {
    float d = box(p), mask = clamp(0.5 - d, 0.0, 1.0);
    if (mask <= 0.0) return half4(0.0);
    float2 n = normalize(float2(box(p + float2(1.0, 0.0)) - box(p - float2(1.0, 0.0)), box(p + float2(0.0, 1.0)) - box(p - float2(0.0, 1.0))) + float2(0.00001));
    float depth = -d / px; float2 to = light - p; float far = length(to) / px; float2 l = to / max(far * px, 1.0);
    float reach = exp(-far / 130.0), face = max(dot(n, l), 0.0), back = max(dot(n, -l), 0.0), top = max(dot(n, float2(-0.45, -0.89)), 0.0);
    float3 rim = float3(band(depth, 1.5, 1.15), band(depth, 1.05, 1.1), band(depth, 0.65, 1.1));
    float3 inner = float3(band(depth, 6.0, 4.6), band(depth, 5.0, 4.4), band(depth, 4.0, 4.4));
    float lit = amount * (0.25 + 1.5 * face * face * (0.35 + reach)) + idle * top * 0.55, arc = amount * back * back * back * exp(-far / 340.0);
    float3 color = rim * lit + inner * arc * 0.55 + rim * arc * 0.5;
    color += amount * spot * exp(-far * far / 10952.0) * mix(float3(1.0), tint.rgb, tint.a * 0.75);
    if (ring > 0.0 && ring < 1.0) {
        float r = distance(p, ringAt) / px, at = ring * (length(size) / px * 0.62 + 34.0), w = 9.0 + 16.0 * ring, fade = (1.0 - ring) * (1.0 - ring);
        float3 wave = float3(band(r, at + 1.8, w), band(r, at, w), band(r, at - 1.8, w));
        color += (wave * 0.34 + rim * wave.g * 1.1) * fade;
    }
    color = mix(color, color * mix(float3(1.0), tint.rgb * 1.25, tint.a), 0.55);
    float a = clamp(max(color.r, max(color.g, color.b)), 0.0, 1.0);
    float shade = (1.0 - dark) * (amount * (rim.g * 0.2 + inner.g * back * 0.16) + idle * rim.g * 0.1);
    float s = mix(0.96, 0.82, dark);
    return half4(half3(clamp(color, 0.0, 1.0) * s), half(max(a, shade) * s)) * half(mask);
}
"""

/** The user turned animations off in the settings of Android. The light and the blur stay off then too. */
fun calm() = !android.animation.ValueAnimator.areAnimatorsEnabled()

/** Light on a glass control. It gathers under the finger, and each touch sends a ring through the glass. The control gives way a little. */
@Composable
fun Modifier.glass(radius: Dp, tint: Color = Color.Transparent, idle: Float = 0f, spot: Float = .16f, give: Float = .965f, enabled: Boolean = true): Modifier {
    val look = look
    val scope = rememberCoroutineScope()
    val amount = remember { Animatable(0f) }
    val ring = remember { Animatable(0f) }
    val press = remember { Animatable(1f) }
    val at = remember { mutableStateOf(Offset.Zero) }
    val from = remember { mutableStateOf(Offset.Zero) }
    val shader = remember { if (Build.VERSION.SDK_INT >= 33 && !calm()) RuntimeShader(LIGHT) else null }
    val touch = if (!enabled) Modifier else Modifier.pointerInput(Unit) {
        awaitEachGesture {
            val down = awaitFirstDown(requireUnconsumed = false, pass = PointerEventPass.Initial)
            at.value = down.position; from.value = down.position
            scope.launch { amount.animateTo(1f, tween(110)) }
            scope.launch { ring.snapTo(.02f); ring.animateTo(1f, tween(620, easing = LinearOutSlowInEasing)); ring.snapTo(0f) }
            if (give < 1f) scope.launch { press.animateTo(give, tween(90)) }
            while (true) {
                val e = awaitPointerEvent(PointerEventPass.Initial)
                val c = e.changes.firstOrNull { it.id == down.id } ?: break
                at.value = c.position
                if (!c.pressed) break
            }
            scope.launch { amount.animateTo(0f, tween(460, easing = FastOutSlowInEasing)) }
            if (give < 1f) scope.launch { press.animateTo(1f, spring(dampingRatio = .42f, stiffness = Spring.StiffnessMediumLow)) }
        }
    }
    return this.graphicsLayer { scaleX = press.value; scaleY = press.value }.then(touch).drawWithContent {
        drawContent()
        if (shader == null || Build.VERSION.SDK_INT < 33 || (amount.value < .004f && ring.value <= 0f && idle <= 0f)) return@drawWithContent
        shader.setFloatUniform("size", size.width, size.height)
        shader.setFloatUniform("light", at.value.x, at.value.y)
        shader.setFloatUniform("ringAt", from.value.x, from.value.y)
        shader.setFloatUniform("tint", tint.red, tint.green, tint.blue, tint.alpha)
        shader.setFloatUniform("radius", minOf(radius.toPx(), size.width / 2, size.height / 2))
        shader.setFloatUniform("amount", amount.value)
        shader.setFloatUniform("ring", ring.value)
        shader.setFloatUniform("dark", look.k)
        shader.setFloatUniform("idle", idle)
        shader.setFloatUniform("spot", spot)
        shader.setFloatUniform("px", density)
        drawRect(ShaderBrush(shader))
    }
}
