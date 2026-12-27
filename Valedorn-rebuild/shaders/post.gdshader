shader_type canvas_item;
render_mode unshaded;
// Glow from bright pixels, then a gentle film curve and vignette.
uniform sampler2D screen : hint_screen_texture, filter_nearest; uniform sampler2D soft : hint_screen_texture, filter_linear_mipmap;
uniform float bloom = 1.0; uniform vec3 grade = vec3(1.0); uniform float hurt = 0.0; uniform float dark = 0.0;
vec3 pick(vec2 uv, float l) { vec3 c = textureLod(soft, uv, l).rgb; float m = max(c.r, max(c.g, c.b)); return c * smoothstep(0.3, 0.85, m); }
void fragment() {
	vec2 uv = SCREEN_UV; vec3 c = texture(screen, uv).rgb;
	if (bloom > 0.0) {
		vec2 q = SCREEN_PIXEL_SIZE; vec3 g = vec3(0.0);
		for (int i = 0; i < 8; i++) { float a = float(i) * 0.7854; vec2 d = vec2(cos(a), sin(a)); g += pick(uv + d * q * 4.0, 1.0) * 0.9 + pick(uv + d * q * 10.0, 2.0) * 0.7 + pick(uv + d * q * 20.0, 3.0) * 0.5; }
		c += g / 8.0 * 0.55 * bloom;
	}
	c = c * grade; c = c * (1.0 + c * 0.18) / (1.0 + c * 0.32) * 1.06;
	vec2 v = uv - 0.5; c *= 1.0 - dot(v, v) * 0.75;
	c = mix(c, vec3(0.45, 0.02, 0.05), hurt * smoothstep(0.1, 0.5, dot(v, v)));
	COLOR = vec4(c * (1.0 - dark), 1.0);
}
