#version 440
// An app icon that peels off like an old skin, from the lower left corner.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float peel;
    float gray;
};
layout(binding = 1) uniform sampler2D source;
vec4 icon(vec2 uv) {
    if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) return vec4(0.0);
    return texture(source, uv);
}
void main() {
    vec2 uv = qt_TexCoord0;
    vec4 c = icon(uv);
    float y = dot(c.rgb, vec3(0.3, 0.59, 0.11));
    c.rgb = mix(c.rgb, vec3(y), gray) * mix(1.0, 0.94, gray);
    if (peel > 0.001) {
        vec2 axis = normalize(vec2(1.0, -1.0));
        float fold = peel, t = dot(uv - vec2(0.0, 1.0), axis);
        float aa = fwidth(t);
        c *= smoothstep(fold - aa, fold + aa, t);
        vec2 mirror = uv - 2.0 * (t - fold) * axis;
        float up = (t - fold) / max(fold, 0.001);
        // the shadow that the skin throws on the icon
        c.rgb *= 1.0 - 0.45 * exp(-max(t - fold * 1.62, 0.0) / (0.10 * fold + 0.02)) * step(fold, t) * smoothstep(0.0, 0.1, peel);
        vec2 lifted = vec2(0.0, 1.0) + (mirror - vec2(0.0, 1.0)) * 1.22;
        float skin = icon(lifted).a * step(fold, t);
        vec3 paper = mix(vec3(0.70, 0.68, 0.65), vec3(1.0, 0.995, 0.985), smoothstep(0.0, 0.42, up));
        paper *= mix(1.0, 0.86, smoothstep(0.55, 1.0, up));
        c = mix(c, vec4(paper, 1.0), skin);
    }
    fragColor = c * qt_Opacity;
}
