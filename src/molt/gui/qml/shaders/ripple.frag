#version 440
// A ring in water over the window, sent out by a press. It bends the picture under it.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float side;
    float t;
    float dark;
};
layout(binding = 1) uniform sampler2D source;
void main() {
    vec2 p = (qt_TexCoord0 - 0.5) * side;
    float r = length(p), at = t * side * 0.46, w = 7.0 + 13.0 * t;
    float x = (r - at) / w, wave = exp(-x * x), fade = (1.0 - t) * (1.0 - t);
    float inside = smoothstep(side * 0.5, side * 0.42, r);
    vec2 n = p / max(r, 0.001);
    vec2 push = n * (-x) * wave * 11.0 * fade / side;
    vec3 c = vec3(texture(source, qt_TexCoord0 + push * 0.8).r, texture(source, qt_TexCoord0 + push).g, texture(source, qt_TexCoord0 + push * 1.2).b);
    float lit = wave * fade * mix(0.30, 0.13, dark) * (0.6 + 0.6 * max(dot(n, vec2(-0.5, -0.86)), 0.0));
    float a = clamp(wave * 1.6, 0.0, 1.0) * inside * smoothstep(0.0, 0.08, t) * smoothstep(1.0, 0.8, t);
    fragColor = vec4((c + lit) * a, a) * qt_Opacity;
}
