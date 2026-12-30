#version 440
// A drop of glass over a picture of what lies under it. The middle magnifies a little, the edge bends the picture and
// splits its colors. "bend" goes to 0 when the drop rests.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    vec2 size;
    vec2 at;
    vec2 full;
    vec4 fill;
    float radius;
    float bend;
    float zoom;
    float dark;
};
layout(binding = 1) uniform sampler2D source;
float box(vec2 p) {
    vec2 q = abs(p - size * 0.5) - size * 0.5 + radius;
    return min(max(q.x, q.y), 0.0) + length(max(q, 0.0)) - radius;
}
vec4 under(vec2 p) {
    vec2 uv = (at + p) / full;
    if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) return vec4(0.0);
    return texture(source, uv);
}
void main() {
    vec2 p = qt_TexCoord0 * size;
    float d = box(p);
    float mask = clamp(0.5 - d, 0.0, 1.0);
    if (mask <= 0.0) { fragColor = vec4(0.0); return; }
    vec2 n = normalize(vec2(box(p + vec2(0.7, 0.0)) - box(p - vec2(0.7, 0.0)), box(p + vec2(0.0, 0.7)) - box(p - vec2(0.0, 0.7))) + vec2(1e-5));
    float depth = clamp(-d / 13.0, 0.0, 1.0), edge = pow(1.0 - depth, 2.2);
    vec2 q = size * 0.5 + (p - size * 0.5) / (1.0 + zoom * bend);
    vec2 push = n * edge * 17.0 * bend;
    vec4 r = under(q - push * 0.86), g = under(q - push), b = under(q - push * 1.14);
    vec4 seen = vec4(r.r, g.g, b.b, max(g.a, max(r.a, b.a)));
    vec4 base = vec4(fill.rgb * fill.a, fill.a);
    vec4 c = seen + base * (1.0 - seen.a);
    float top = max(dot(n, vec2(-0.35, -0.94)), 0.0), low = max(dot(n, vec2(0.35, 0.94)), 0.0);
    float rim = exp(-pow((-d - 1.0) / 1.2, 2.0));
    float light = rim * (0.12 + 0.5 * top + 0.3 * low * bend) * mix(0.8, 1.0, dark) + edge * bend * 0.10;
    c.rgb = c.rgb + vec3(light) * mix(1.0, 0.75, dark);
    c.a = max(c.a, light);
    fragColor = c * mask * qt_Opacity;
}
