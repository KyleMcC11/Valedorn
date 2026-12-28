shader_type canvas_item;
render_mode unshaded;
// Living and dead versions of the same place. The realm change opens as a ring from the hero.
uniform sampler2D dead : filter_nearest;
uniform vec2 origin; uniform float radius = 0.0; uniform float dim = 0.8; uniform bool to_dead = true;
varying vec2 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	float d = distance(floor(wp / 2.0) * 2.0, origin) + sin(atan(wp.y - origin.y, wp.x - origin.x) * 9.0 + TIME * 4.0) * 6.0;
	bool inside = d < radius;
	vec4 a = texture(TEXTURE, UV); vec4 b = texture(dead, UV);
	COLOR = (inside == to_dead) ? b : a;
	COLOR.rgb *= dim;
	if (abs(d - radius) < 3.0 && radius > 4.0 && radius < 1200.0) COLOR.rgb += to_dead ? vec3(0.3, 0.65, 0.8) : vec3(0.8, 0.5, 0.2);
}
