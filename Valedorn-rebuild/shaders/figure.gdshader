shader_type canvas_item;
// Rim light and hit flash for characters. The normal map on the texture does the rest.
uniform vec3 rim_color : source_color = vec3(1.0, 0.75, 0.45); uniform vec2 rim_dir = vec2(1.0, -0.6);
uniform float rim = 0.0; uniform float flash = 0.0; uniform float fade = 0.0; uniform float lift = 1.0; uniform vec3 flash_color : source_color = vec3(1.0, 0.9, 0.8);
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 q = TEXTURE_PIXEL_SIZE;
	if (c.a > 0.5) {
		c.rgb *= lift;
		float lum = dot(c.rgb, vec3(0.33));
		float open = max(1.0 - texture(TEXTURE, UV + q * sign(rim_dir) * vec2(2.0, 0.0)).a, 1.0 - texture(TEXTURE, UV + q * vec2(0.0, -2.0)).a);
		c.rgb += rim_color * open * rim * (0.12 + lum * 0.5);
		c.rgb = mix(c.rgb, flash_color * (0.55 + lum * 0.9), flash * 0.85);
		if (fade > 0.0 && fract(sin(dot(floor(UV / q / 2.0), vec2(12.9898, 78.233))) * 43758.5) < fade) c.a = 0.0;
	}
	COLOR = c;
}
