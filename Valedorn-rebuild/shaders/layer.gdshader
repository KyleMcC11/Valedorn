shader_type canvas_item;
// One plane of scenery. Far planes sink into the mist; the realm ring recolours them with the backdrop.
uniform vec3 haze : source_color = vec3(0.4, 0.25, 0.3); uniform vec3 haze_dead : source_color = vec3(0.2, 0.4, 0.48);
uniform float depth = 0.5; uniform float bright = 1.0; uniform bool front = false; uniform float sink = 0.0; uniform bool harvest = false; uniform float ghost = 0.85;
uniform vec2 origin; uniform float radius = 5000.0; uniform bool to_dead = false; uniform vec2 hero;
varying vec2 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	bool dead = (distance(floor(wp / 2.0) * 2.0, origin) < radius) == to_dead;
	if (dead) { float l = dot(c.rgb, vec3(0.35, 0.5, 0.15)); c.rgb = harvest ? mix(c.rgb, vec3(l * 1.55, l * 1.12, l * 0.5), 0.8) : mix(c.rgb, vec3(l * 0.55, l * 0.95, l * 1.12), ghost); }
	float a = depth;
	if (sink > 0.0) { // the foot dissolves into mist, in flat steps with a slow uneven edge
		vec2 s = UV / TEXTURE_PIXEL_SIZE; float w = sin(s.x * 0.021 + TIME * 0.12) * 14.0 + sin(s.x * 0.057 - TIME * 0.2) * 6.0;
		float d = clamp((s.y + w - 95.0) / 150.0, 0.0, 1.0); a = mix(a, 1.0, sink * floor(d * 6.0 + 0.5) / 6.0);
	}
	c.rgb = mix(c.rgb, dead ? haze_dead : haze, a) * bright;
	if (front) { // open up around the hero so nothing important is hidden
		float d = distance(wp, hero - vec2(0.0, 26.0)); float p = mod(floor(wp.x) + floor(wp.y), 2.0) * 0.5;
		if (d < 46.0 || (d < 70.0 && p < 0.25)) c.a *= 0.22;
	}
	COLOR = c;
}
