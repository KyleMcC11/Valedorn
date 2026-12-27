shader_type canvas_item;
render_mode unshaded, blend_mix;
// Low mist in three flat bands with clean edges.
uniform vec4 tint : source_color = vec4(0.6, 0.45, 0.5, 1.0);
uniform float amount = 0.4; uniform float shafts = 0.0; uniform vec2 shift; uniform vec2 area = vec2(640.0, 360.0); uniform float low = 1.0;
float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV * area) + floor(shift);
	float v = n(p / vec2(130.0, 30.0) + vec2(TIME * 0.04, 0.0)) * 0.65 + n(p / vec2(44.0, 12.0) - vec2(TIME * 0.07, 0.0)) * 0.35;
	float a = v * 0.75 + smoothstep(0.35, 1.0, UV.y) * 0.9 - 0.62;
	a = clamp(floor(a * 5.0) / 3.0, 0.0, 1.0);
	COLOR = vec4(tint.rgb, a * amount);
}
