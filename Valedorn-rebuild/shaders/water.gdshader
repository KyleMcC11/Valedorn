shader_type canvas_item;
render_mode unshaded;
uniform sampler2D screen : hint_screen_texture, filter_nearest;
uniform vec4 tint : source_color = vec4(0.12, 0.2, 0.24, 1.0); uniform float height = 40.0; uniform float width = 600.0;
void fragment() {
	float row = floor(UV.y * height);
	vec2 px = SCREEN_PIXEL_SIZE;
	float wob = floor(sin(row * 0.9 + TIME * 2.4) * (0.6 + row * 0.07) + 0.5);
	vec2 uv = SCREEN_UV + vec2(wob * px.x, -(row * 2.0 + 1.0) * px.y);
	vec3 r = texture(screen, uv).rgb;
	float x = floor(UV.x * width);
	float spark = step(0.965, sin(x * 0.11 + row * 1.7 + TIME * 1.3) * sin(x * 0.043 - row * 0.8 - TIME * 0.8));
	COLOR = vec4(mix(r, tint.rgb, 0.35 + UV.y * 0.45) + spark * vec3(0.25, 0.32, 0.34), row < 1.0 ? 0.95 : 0.86 * (1.0 - UV.y * UV.y));
	if (row < 1.0) COLOR.rgb += 0.12;
}
