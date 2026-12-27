shader_type canvas_item;
// One plane of scenery. Far planes sink into the mist; the realm ring recolours them with the backdrop.
uniform vec3 haze : source_color = vec3(0.4, 0.25, 0.3); uniform vec3 haze_dead : source_color = vec3(0.2, 0.4, 0.48);
uniform float depth = 0.5; uniform float bright = 1.0; uniform bool front = false;
uniform vec2 origin; uniform float radius = 5000.0; uniform bool to_dead = false; uniform vec2 hero;
varying vec2 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	bool dead = (distance(floor(wp / 2.0) * 2.0, origin) < radius) == to_dead;
	if (dead) { float l = dot(c.rgb, vec3(0.35, 0.5, 0.15)); c.rgb = mix(c.rgb, vec3(l * 0.62, l * 1.02, l * 1.25), 0.82); }
	float low = clamp(SCREEN_UV.y * 1.25 - 0.1, 0.0, 1.0);
	float a = depth * (0.55 + 0.45 * low); a = floor(a * 16.0 + mod(floor(wp.x) + floor(wp.y) * 2.0, 4.0) / 4.0) / 16.0;
	c.rgb = mix(c.rgb, dead ? haze_dead : haze, a) * bright;
	if (front) { // open up around the hero so nothing important is hidden
		float d = distance(wp, hero - vec2(0.0, 26.0)); float p = mod(floor(wp.x) + floor(wp.y), 2.0) * 0.5;
		if (d < 46.0 || (d < 70.0 && p < 0.25)) c.a *= 0.22;
	}
	COLOR = c;
}
