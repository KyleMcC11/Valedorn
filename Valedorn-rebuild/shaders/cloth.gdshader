shader_type canvas_item;
// Banners sway in whole pixels.
uniform float glow = 0.0;
void fragment() {
	vec2 q = TEXTURE_PIXEL_SIZE; float y = UV.y;
	float s = floor(sin(TIME * 1.6 + y * 5.0) * 2.4 * y + 0.5);
	vec4 c = texture(TEXTURE, UV + vec2(s * q.x, 0.0));
	c.rgb += c.rgb * glow * (0.6 + 0.4 * sin(y * 5.0 + TIME * 1.6)); // light bleeding through the weave
	COLOR = c;
}
