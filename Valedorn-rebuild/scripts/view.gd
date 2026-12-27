class_name RoomView
extends Node2D
## Draws one room: backdrop, stone, props and lights.

const T := 20
const PLANKS := {"=": "plank", "c": "plank_gold", "e": "plank_ice"}
var room: Room
var elara := false
var back: Sprite2D
var back_mat: ShaderMaterial
var mist: ColorRect
var veil: ColorRect
var depth: Depth
var haze: ColorRect
var shade: Sprite2D
var tiles: Node2D
var planks := {}
var lights: Array[PointLight2D] = []
var occluders: Array[LightOccluder2D] = []
var flames: Array = []
var ambient: CanvasModulate
var t := 0.0
static var _tex := {}
static var _glow: Texture2D

## A picture with its normal map, or flat when stone depth is off.
static func art(n: String) -> CanvasTexture:
	if not _tex.has(n):
		var c := CanvasTexture.new(); c.diffuse_texture = load("res://art/%s.png" % n)
		c.set_meta("n", load("res://art/%s_n.png" % n)); c.specular_color = Color(0.55, 0.5, 0.5); c.specular_shininess = 0.35
		c.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_tex[n] = c
	_tex[n].normal_texture = _tex[n].get_meta("n") if Game.fx[0] else null
	return _tex[n]

static func glow_texture() -> Texture2D:
	if _glow == null:
		var i := Image.create(128, 128, false, Image.FORMAT_RGBA8)
		for y in 128:
			for x in 128:
				var d := Vector2(x - 63.5, y - 63.5).length() / 63.5
				var a := pow(clampf(1.0 - d, 0, 1), 1.7)
				a = floorf(a * 12.0 + (0.5 if (x / 2 + y / 2) % 2 == 0 else 0.0)) / 12.0   # stepped falloff suits the pixels
				i.set_pixel(x, y, Color(1, 1, 1, clampf(a, 0, 1)) * Color(a, a, a, 1))
		_glow = ImageTexture.create_from_image(i)
	return _glow

func setup(r: Room, realm: bool) -> void:
	room = r; elara = realm
	var s := r.size()
	ambient = CanvasModulate.new(); add_child(ambient)
	back = Sprite2D.new(); back.centered = false; back.z_index = -50
	back.texture = load("res://art/bg_%s_living.png" % r.bg)
	back_mat = ShaderMaterial.new(); back_mat.shader = load("res://shaders/backdrop.gdshader")
	back_mat.set_shader_parameter("dead", load("res://art/bg_%s_dead.png" % r.bg)); back.material = back_mat; add_child(back)
	depth = Depth.new(); add_child(depth); depth.setup(r)
	haze = _fog(-47); veil = _fog(-40); mist = _fog(2)
	tiles = Node2D.new(); tiles.draw.connect(_draw_tiles); add_child(tiles)
	for k in PLANKS:
		var n := Node2D.new(); n.draw.connect(_draw_planks.bind(n, k)); n.z_index = 1; add_child(n); planks[k] = n
	shade = Sprite2D.new(); shade.centered = false; shade.z_index = 3; shade.scale = Vector2(4, 4); shade.texture_filter = TEXTURE_FILTER_NEAREST; add_child(shade)
	for th in r.things: _prop(th)
	occlude(); _shade(); refresh(); set_realm(realm, Vector2.ZERO, true)
	if r.rows[r.lines - 1].contains("#") == false: pass

func _fog(z: int) -> ColorRect:
	var c := ColorRect.new(); c.size = Vector2(640, 360); c.z_index = z; c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/fog.gdshader"); c.material = m; add_child(c)
	return c

func _cell(cx: int, cy: int) -> bool:
	return room.at(cx, cy) == "#" or (room.at(cx, cy) == "X" and room.solid(cx, cy))

func _draw_tiles() -> void:
	var body := art("body_" + room.theme); var cap := art("cap_" + room.theme); var cw := cap.get_width(); var ch := cap.get_height()
	var bw := 240; var bh := 120
	for y in room.lines:
		for x in room.cols:
			if not _cell(x, y): continue
			tiles.draw_texture_rect_region(body, Rect2(x * T, y * T, T, T), Rect2(x * T % bw, y * T % bh, T, T))
			if not _cell(x - 1, y) and x > 0: tiles.draw_rect(Rect2(x * T, y * T, 1, T), Color(1, 0.9, 0.8, 0.22)); tiles.draw_rect(Rect2(x * T - 1, y * T, 1, T), Color(0.05, 0.03, 0.07))
			if not _cell(x + 1, y) and x < room.cols - 1: tiles.draw_rect(Rect2(x * T + T - 1, y * T, 1, T), Color(0, 0, 0, 0.45)); tiles.draw_rect(Rect2(x * T + T, y * T, 1, T), Color(0.05, 0.03, 0.07))
			if not _cell(x, y + 1) and y < room.lines - 1: tiles.draw_rect(Rect2(x * T, y * T + T - 3, T, 3), Color(0, 0, 0, 0.5))
	# carved caps along every exposed top
	for y in range(1, room.lines):
		for x in room.cols:
			if _cell(x, y) and not _cell(x, y - 1):
				var deep := 1
				while deep * T < ch and _cell(x, y + deep): deep += 1
				var h := mini(ch, deep * T)
				tiles.draw_texture_rect_region(cap, Rect2(x * T, y * T - 3, T, h), Rect2(x * T % (cw - T), 0, T, h))
	var crack := art("crack"); var thorn := art("thorn"); var spike := art("spike"); var bars := art("gate")
	for y in room.lines:
		for x in room.cols:
			match room.at(x, y):
				"X": if _cell(x, y) : tiles.draw_texture_rect_region(crack, Rect2(x * T, y * T, T, T), Rect2(x * T % 100, y * T % 60, T, T))
				"T": tiles.draw_texture_rect_region(thorn, Rect2(x * T, y * T, T, T), Rect2(0, y * T % 80, T, T))
				"^": tiles.draw_texture(spike, Vector2(x * T, y * T + 6))
				"D": if room.solid(x, y): tiles.draw_texture_rect_region(bars, Rect2(x * T, y * T, T, T), Rect2(0, y * T % 80, T, T))

func _draw_planks(n: Node2D, k: String) -> void:
	var a := art(PLANKS[k]); var w := a.get_width()
	for y in room.lines:
		var x := 0
		while x < room.cols:
			if room.at(x, y) != k: x += 1; continue
			var e := x
			while e < room.cols and room.at(e, y) == k: e += 1
			var len := (e - x) * T
			n.draw_texture_rect_region(a, Rect2(x * T, y * T - 3, len / 2, 31), Rect2(0, 0, len / 2, 31))
			n.draw_texture_rect_region(a, Rect2(x * T + len / 2, y * T - 3, len - len / 2, 31), Rect2(w - len + len / 2, 0, len - len / 2, 31))
			var live := k == "=" or (k == "e") == elara
			var glow := Color(1.7, 1.15, 0.5) if k == "c" else Color(0.5, 1.4, 1.9)
			if k != "=":
				if live: n.draw_rect(Rect2(x * T, y * T - 3, len, 1), glow * 1.6)
				else:
					for i in range(0, len, 8): n.draw_rect(Rect2(x * T + i, y * T, 4, 1), Color(glow, 0.9) * 2.2)
			x = e

## Corner shade: how enclosed each point is, from a blurred copy of the solid map.
func _shade() -> void:
	var w := room.cols * 5; var h := room.lines * 5
	var hard := Image.create(w, h, false, Image.FORMAT_RF)
	for y in h:
		for x in w: hard.set_pixel(x, y, Color(1.0 if _cell(x / 5, y / 5) else 0.0, 0, 0))
	var soft: Image = hard.duplicate()
	soft.resize(room.cols, room.lines, Image.INTERPOLATE_BILINEAR); soft.resize(w, h, Image.INTERPOLATE_CUBIC)
	var wide: Image = hard.duplicate()
	wide.resize(room.cols / 2, room.lines / 2, Image.INTERPOLATE_BILINEAR); wide.resize(w, h, Image.INTERPOLATE_CUBIC)
	var out := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var s := soft.get_pixel(x, y).r; var d := wide.get_pixel(x, y).r; var a: float
			if hard.get_pixel(x, y).r > 0.5: a = clampf((d - 0.7) * 2.4, 0, 0.8)
			else: a = clampf(s * 0.55 + d * 0.3 - 0.04, 0, 0.6)
			a = floorf(a * 16.0 + (0.5 if (x + y) % 2 == 0 else 0.0)) / 16.0
			out.set_pixel(x, y, Color(0.02, 0.01, 0.04, a))
	shade.texture = ImageTexture.create_from_image(out)

func occlude() -> void:
	for o in occluders: o.queue_free()
	occluders.clear()
	var used := {}
	for y in room.lines:
		for x in room.cols:
			if used.has(Vector2i(x, y)) or not _cell(x, y): continue
			var w := 1
			while x + w < room.cols and _cell(x + w, y) and not used.has(Vector2i(x + w, y)): w += 1
			var h := 1; var ok := true
			while y + h < room.lines and ok:
				for i in w:
					if not _cell(x + i, y + h) or used.has(Vector2i(x + i, y + h)): ok = false; break
				if ok: h += 1
			for j in h:
				for i in w: used[Vector2i(x + i, y + j)] = true
			# set back from the surface, so that light catches the face of the stone before shadow begins
			var b := Rect2(x * T, y * T, w * T, h * T); var ix := minf(12, b.size.x / 2 - 3); var iy := minf(15, b.size.y / 2 - 3)
			if x == 0: b.position.x -= 40; b.size.x += 40
			if x + w == room.cols: b.size.x += 40
			if y + h == room.lines: b.size.y += 40
			_block(b.grow_individual(-ix, -iy, -ix, -iy))
	for th in room.things:
		if th.kind == "column": _block(Rect2(th.x - 9, th.y - 190, 18, 186))
	for y in room.lines:
		for x in room.cols:
			if PLANKS.has(room.at(x, y)) and room.at(x, y) == "=": _block(Rect2(x * T, y * T + 1, T, 5))

func _block(r: Rect2) -> void:
	var o := LightOccluder2D.new(); var p := OccluderPolygon2D.new()
	p.polygon = PackedVector2Array([r.position, r.position + Vector2(r.size.x, 0), r.end, r.position + Vector2(0, r.size.y)])
	p.cull_mode = OccluderPolygon2D.CULL_CLOCKWISE
	o.occluder = p; add_child(o); occluders.append(o)

func lamp(at: Vector2, c: Color, reach: float, energy: float, shadow := true) -> PointLight2D:
	var l := PointLight2D.new(); l.texture = glow_texture(); l.texture_scale = reach / 64.0; l.position = at; l.color = c; l.energy = energy; l.height = 26
	l.set_meta("e", energy); l.set_meta("s", shadow); l.shadow_filter = Light2D.SHADOW_FILTER_PCF13; l.shadow_filter_smooth = 5.0; l.shadow_color = Color(0, 0, 0, 0.8)
	add_child(l); lights.append(l)
	return l

func _spr(n: String, at: Vector2, z: int) -> Sprite2D:
	var s := Sprite2D.new(); s.texture = art(n); s.position = (at - Vector2(0, s.texture.get_height() / 2.0)).round(); s.z_index = z; add_child(s)
	return s

func _prop(th: Dictionary) -> void:
	var p := Vector2(th.x, th.y)
	match th.kind:
		"candles":
			_spr("candles", p, 2); for o in [[-9, -9], [-4, -14], [1, -18], [7, -11], [11, -7]]: flames.append(p + Vector2(o[0], o[1]))
			lamp(p + Vector2(0, -24), Color(1, 0.62, 0.3), 150, 1.9)
		"candelabrum":
			_spr("candelabrum", p, 2); for o in [[-11, -55], [-1, -58], [9, -55]]: flames.append(p + Vector2(o[0], o[1]))
			lamp(p + Vector2(0, -62), Color(1, 0.65, 0.33), 215, 2.1)
		"lantern":
			var s := _spr("lantern", p + Vector2(0, 60), 2); s.set_meta("swing", true)
			lamp(p + Vector2(0, 50), Color(1, 0.66, 0.34), 200, 1.7)
		"banner": var s := _spr("banner", p + Vector2(0, 84), -2); var m := ShaderMaterial.new(); m.shader = load("res://shaders/cloth.gdshader"); m.set_shader_parameter("glow", 0.55); s.material = m
		"window": lamp(p, Color(1, 0.36, 0.3), 330, 0.8, false).set_meta("realm", true)
		"column", "grave", "bell", "door": _spr(th.kind, p + (Vector2(0, 70) if th.kind == "bell" else Vector2.ZERO), -1 if th.kind != "grave" else 2)
		"leaves": var s := _spr("leaves", p + Vector2(190, 6), 1); s.region_enabled = false
		"shrine":
			_spr("shrine", p, 2); lamp(p + Vector2(0, -44), Color(1, 0.6, 0.3), 215, 1.9)
		"water":
			var a: PackedStringArray = th.note.split(" "); var c := ColorRect.new()
			c.position = Vector2(th.x - 10, int(a[0]) * T - 2); c.size = Vector2(int(th.y / T) * T, 60); c.z_index = 12; c.mouse_filter = Control.MOUSE_FILTER_IGNORE
			c.set_meta("water", true); c.position.y = int(a[0]) * T; var m := ShaderMaterial.new(); m.shader = load("res://shaders/water.gdshader")
			m.set_shader_parameter("height", 60.0); m.set_shader_parameter("width", c.size.x); c.material = m; add_child(c)

func refresh() -> void:
	for l in lights:
		l.shadow_enabled = Game.fx[1] and l.get_meta("s")
	for k in _tex: art(k)
	shade.visible = true; shade.modulate.a = 1.0 if Game.fx[2] else 0.0
	mist.visible = Game.fx[4]; haze.visible = Game.fx[4]; veil.visible = Game.fx[4] and Game.fx[6]
	depth.refresh()
	_paint()

func rebuild() -> void:
	tiles.queue_redraw(); occlude(); _shade()

func set_realm(e: bool, from: Vector2, now := false) -> void:
	elara = e
	_ring("to_dead", e); _ring("origin", from)
	if now: _ring("radius", 5000.0)
	else:
		var tw := create_tween(); tw.tween_method(func(v): _ring("radius", v), 0.0, 1300.0, 0.6).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tw.tween_callback(func(): _ring("radius", 5000.0))
	_paint()

func _ring(k: String, v) -> void: back_mat.set_shader_parameter(k, v); depth.realm(k, v)

func _paint() -> void:
	var living := {chapel = Color(0.5, 0.39, 0.46), sanctuary = Color(0.48, 0.44, 0.48), roots = Color(0.5, 0.48, 0.41), cathedral = Color(0.47, 0.47, 0.56)}
	var c: Color = living[room.theme]
	if elara: c = Color(c.get_luminance() * 0.72, c.get_luminance() * 1.05, c.get_luminance() * 1.32)
	ambient.color = c
	planks["c"].modulate = Color(1.35, 1.3, 1.2) if not elara else Color(1, 0.9, 0.8, 0.3)
	planks["e"].modulate = Color(1.3, 1.45, 1.55) if elara else Color(0.8, 0.95, 1.0, 0.3)
	for k in planks: planks[k].queue_redraw()
	var f := Color("a2707c") if not elara else Color("6fb3c4")
	if room.theme == "roots" and not elara: f = Color("8d9470")
	for q in [mist, haze, veil]: q.material.set_shader_parameter("tint", f)
	depth.tint(Color("5e353c") if room.theme == "chapel" else (Color("565a3c") if room.theme == "roots" else Color("574a50")), Color("2a5a6e"))
	veil.material.set_shader_parameter("amount", room.fog * 0.6); veil.material.set_shader_parameter("shafts", 0.12)
	haze.material.set_shader_parameter("amount", room.fog * 0.8); haze.material.set_shader_parameter("shafts", 0.15)
	mist.material.set_shader_parameter("amount", room.fog * 0.5); mist.material.set_shader_parameter("shafts", 0.0)
	back_mat.set_shader_parameter("dim", 1.0)
	for l in lights:
		if l.has_meta("realm"): l.color = Color(0.35, 0.75, 0.9) if elara else Color(1, 0.36, 0.3)

func follow(cam: Vector2, hero := Vector2.ZERO) -> void:
	depth.follow(cam, hero)
	var s := room.size(); var spare := Vector2(836 - 640, 470 - 360)
	var f := Vector2(cam.x / maxf(1, s.x - 640) if s.x > 640 else 0.5, cam.y / maxf(1, s.y - 360) if s.y > 360 else 0.85)
	back.position = (cam - spare * f.clamp(Vector2.ZERO, Vector2.ONE)).round()
	for q in [mist, haze, veil]: q.position = cam; q.material.set_shader_parameter("shift", cam * (0.3 if q == haze else (0.55 if q == veil else 1.2)))

func _process(dt: float) -> void:
	t += dt
	for i in lights.size():
		var l := lights[i]
		if not l.has_meta("realm"): l.energy = l.get_meta("e") * (0.92 + 0.08 * sin(t * 7.0 + i * 2.1) + 0.05 * sin(t * 17.3 + i))
	queue_redraw()

func _draw() -> void:
	z_index = 0
	for i in flames.size():
		var p: Vector2 = flames[i]; var k := int(t * 9 + i * 1.7) % 4
		var a := Color(1.6, 0.8, 0.25) if not elara else Color(0.5, 1.3, 1.6)
		# drawn unlit-bright so the glow pass picks them up
		draw_rect(Rect2(p.x - 1, p.y - 3 - k % 2, 3, 4 + k % 2), a * 2.2)
		draw_rect(Rect2(p.x, p.y - 5 - (1 if k == 2 else 0), 1, 5), Color(3.5, 3.2, 2.2))
