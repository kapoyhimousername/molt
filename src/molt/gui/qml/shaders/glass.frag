#version 440
// The light on a piece of glass: a rim that catches the light of the pointer, the bright arc on the far side where the
// light leaves the glass, a soft spot under the pointer, and the ring that a press sends through it.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    vec2 size;
    vec2 light;
    vec2 ringAt;
    vec4 tint;
    float radius;
    float amount;
    float ring;
    float dark;
    float idle;
    float spot;
};
float box(vec2 p) {
    vec2 q = abs(p - size * 0.5) - size * 0.5 + radius;
    return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - radius;
}
float band(float depth, float at, float width) {
    float x = (depth - at) / width;
    return exp(-x * x);
}
void main() {
    vec2 p = qt_TexCoord0 * size;
    float d = box(p);
    float mask = clamp(0.5 - d, 0.0, 1.0);
    if (mask <= 0.0) { fragColor = vec4(0.0); return; }
    vec2 n = vec2(box(p + vec2(0.7, 0.0)) - box(p - vec2(0.7, 0.0)), box(p + vec2(0.0, 0.7)) - box(p - vec2(0.0, 0.7)));
    n = normalize(n + vec2(1e-5));
    float depth = -d;
    vec2 to = light - p;
    float far = length(to);
    vec2 l = to / max(far, 1.0);
    float reach = exp(-far / 130.0);
    float face = max(dot(n, l), 0.0);
    float back = max(dot(n, -l), 0.0);
    float top = max(dot(n, vec2(-0.45, -0.89)), 0.0);
    // The colors leave the edge at slightly different depths, as in real glass.
    vec3 rim = vec3(band(depth, 1.5, 1.15), band(depth, 1.05, 1.1), band(depth, 0.65, 1.1));
    vec3 inner = vec3(band(depth, 6.0, 4.6), band(depth, 5.0, 4.4), band(depth, 4.0, 4.4));
    float lit = amount * (0.25 + 1.5 * face * face * (0.35 + reach)) + idle * top * 0.55;
    float arc = amount * back * back * back * exp(-far / 340.0);
    vec3 color = rim * lit + inner * arc * 0.55 + rim * arc * 0.5;
    float glow = amount * spot * exp(-far * far / (2.0 * 74.0 * 74.0));
    color += glow * mix(vec3(1.0), tint.rgb, tint.a * 0.75);
    if (ring > 0.0 && ring < 1.0) {
        float r = distance(p, ringAt), at = ring * (length(size) * 0.62 + 34.0), w = 9.0 + 16.0 * ring, fade = (1.0 - ring) * (1.0 - ring);
        vec3 wave = vec3(band(r, at + 1.8, w), band(r, at, w), band(r, at - 1.8, w));
        color += (wave * 0.34 + rim * wave.g * 1.1) * fade;
    }
    color = mix(color, color * mix(vec3(1.0), tint.rgb * 1.25, tint.a), 0.55);
    float a = clamp(max(color.r, max(color.g, color.b)), 0.0, 1.0);
    vec3 c = clamp(color, 0.0, 1.0);
    // On light surfaces white light alone would be invisible, so the far side also gets a thin shade.
    float shade = (1.0 - dark) * (amount * (rim.g * 0.2 + inner.g * back * 0.16) + idle * rim.g * 0.1);
    float alpha = max(a, shade);
    fragColor = vec4(c * mix(0.96, 0.82, dark), alpha * mix(0.96, 0.82, dark)) * mask * qt_Opacity;
}
