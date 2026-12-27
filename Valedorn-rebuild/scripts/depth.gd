class_name Depth
extends Node2D
## The planes of scenery behind and in front of a room. Each slides at its own speed.
## Speed 0 would be glued to the screen edge of the world's far end; 1 moves with the stone; above 1 is nearer than the player.

# picture, speed, haze, brightness, lit by candles, start offset
const SETS := {
	nave = [["lay_nave_mid", 0.66, 0.12, 0.8, true, 60], ["rail_chapel", 0.86, 0.1, 0.8, true, 30], ["fore_stone", 1.35, 0, 1, false, 250]],
	bridge = [["lay_ruin_mid", 0.6, 0.3, 0.95, true, 130], ["fore_wild", 1.4, 0, 1, false, 0]],
	reliquary = [["rail_sanctuary", 0.86, 0.1, 0.7, true, 0], ["fore_iron", 1.35, 0, 1, false, 0]],
	belltower = [["lay_cathedral_far", 0.4, 0.66, 1.0, false, 40], ["lay_cathedral_mid", 0.68, 0.18, 0.85, true, 190], ["fore_stone", 1.35, 0, 1, false, 400]],
	crypt = [["lay_sanctuary_mid", 0.7, 0.14, 0.62, true, 60], ["fore_iron", 1.35, 0, 1, false, 80]],
	vault = [["fore_roots", 1.35, 0, 1, false, 0]],
	ossuary = [["lay_sanctuary_mid", 0.7, 0.14, 0.62, true, 200], ["fore_roots", 1.35, 0, 1, false, 200]],
	tree = [["lay_roots_far", 0.42, 0.6, 1.0, false, 100], ["lay_roots_mid", 0.7, 0.12, 0.85, true, 330], ["fore_iron", 1.35, 0, 1, false, 300]],
	ward = [["lay_ward_mid", 0.66, 0.12, 0.6, true, 90], ["fore_iron", 1.35, 0, 1, false, 500]],
	citadel = [["lay_sanctuary_mid", 0.7, 0.12, 0.7, true, 100], ["fore_stone", 1.35, 0, 1, false, 900]],
	rampart = [["lay_rampart_mid", 0.62, 0.34, 0.95, true, 60], ["fore_pikes", 1.35, 0, 1, false, 0]],
	foundry = [["lay_foundry_mid", 0.68, 0.16, 0.62, true, 0], ["fore_iron", 1.35, 0, 1, false, 60]],
	keep = [["lay_keep_mid", 0.68, 0.12, 0.72, true, 80], ["fore_pikes", 1.35, 0, 1, false, 1015]],
	cathedral = [["lay_cathedral_far", 0.42, 0.62, 1.0, false, 200], ["lay_cathedral_mid", 0.68, 0.14, 0.72, true, 40], ["rail_cathedral", 0.86, 0.1, 0.8, true, 60], ["fore_stone", 1.35, 0, 1, false, 820]]}
var planes: Array = []
var mists: Array = []
var room: Room
var floor_y := 300.0

func setup(r: Room) -> void:
	room = r
	var tally := {}
	for cx in r.cols:
		var cy := r.lines - 1
		while cy > 0 and r.at(cx, cy - 1) == "#": cy -= 1
		tally[cy] = tally.get(cy, 0) + 1
	for cy in tally: if tally[cy] > tally.get(int(floor_y / 20), 0): floor_y = cy * 20.0
	var i := 0
	for d in SETS.get(r.bg, []):
		var s := Sprite2D.new(); s.centered = false; s.region_enabled = true; s.texture_repeat = TEXTURE_REPEAT_ENABLED
		s.set_meta("pic", d[0]); s.set_meta("front", d[1] > 1.0)
		s.z_index = 14 if d[1] > 1.0 else -46 + i * 4
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/layer.gdshader")
		if not d[4]:
			var flat: Shader = m.shader.duplicate(); flat.code = flat.code.replace("shader_type canvas_item;", "shader_type canvas_item;\nrender_mode unshaded;"); m.shader = flat
		m.set_shader_parameter("depth", d[2]); m.set_shader_parameter("bright", d[3]); m.set_shader_parameter("front", d[1] > 1.0)
		s.material = m; add_child(s); planes.append({node = s, speed = d[1], start = d[5], mat = m, lit = d[4]})
		i += 1
	refresh()

func refresh() -> void:
	for p in planes: p.node.texture = RoomView.art(p.node.get_meta("pic"))
	visible = Game.fx[6]

func tint(living: Color, dead: Color) -> void:
	for p in planes: p.mat.set_shader_parameter("haze", living); p.mat.set_shader_parameter("haze_dead", dead)

func realm(k: String, v) -> void:
	for p in planes: p.mat.set_shader_parameter(k, v)

func follow(cam: Vector2, hero: Vector2) -> void:
	for p in planes:
		var s: Sprite2D = p.node; var h := s.texture.get_height()
		s.position = cam
		var x: float = roundf(cam.x * p.speed) + p.start
		if s.get_meta("front"):
			# hangs from the top of the view and grows from the bottom of it
			s.region_rect = Rect2(x, 0, 640, 360); p.mat.set_shader_parameter("hero", hero)
		elif h < 100:
			# a balustrade along the back of the walk
			s.position.y = floor_y - h; s.region_rect = Rect2(x, 0, 640, h)
		elif h < 360:
			# a skyline: it sinks slowly as you climb
			var up: float = (room.size().y - 360 - cam.y) * 0.12
			s.position.y = cam.y + 40 + roundf(up); s.region_rect = Rect2(x, 0, 640, h)
		else:
			# arcades stand on the lowest floor and repeat upward, storey on storey
			s.region_rect = Rect2(x, roundf((cam.y - (room.size().y - 360)) * p.speed), 640, 360)
