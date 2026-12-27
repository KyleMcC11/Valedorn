shader_type canvas_item;
render_mode unshaded, blend_mix;
// Banded drifting mist, drawn on the pixel grid, with slanted shafts of window light.
uniform vec4 tint : source_color = vec4(0.6, 0.45, 0.5, 1.0);
uniform float amount = 0.4; uniform float shafts = 0.0; uniform vec2 shift; uniform vec2 area = vec2(640.0, 360.0); uniform float low = 1.0;
float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV * area / 2.0) * 2.0 + floor(shift);
	float v = n(p / vec2(120.0, 46.0) + vec2(TIME * 0.05, 0.0)) * 0.6 + n(p / vec2(48.0, 20.0) - vec2(TIME * 0.09, 0.0)) * 0.4;
	float y = UV.y;
	float a = smoothstep(0.35, 0.85, v) * mix(1.0, smoothstep(0.25, 1.0, y), low) * amount;
	float s = p.x + p.y * 0.62;
	float beam = smoothstep(0.55, 0.8, n(vec2(s / 34.0, 3.0 + TIME * 0.03))) * smoothstep(1.0, 0.1, y) * shafts;
	a = a + beam;
	float dither = mod(p.x * 0.5 + p.y, 4.0) / 4.0 * 0.04;
	COLOR = vec4(tint.rgb, clamp(floor((a + dither) * 20.0) / 20.0, 0.0, 0.8));
}
