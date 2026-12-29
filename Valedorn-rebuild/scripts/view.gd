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
var painted: Painted           # a room painted whole, in place of repeated stone
var haze: ColorRect
var shade: Sprite2D
var tiles: Node2D
var posts: Node2D
var planks := {}
var lights: Array[PointLight2D] = []
var occluders: Array[LightOccluder2D] = []
var flames: Array = []
var people: Array[Sprite2D] = []
var fires: Array = []          # larger flames: where, and how tall
var molten: Node2D
var rings: Array[Vector2] = []
var crops: Array = []          # stalks: x, y, height, seed; the ones in front are drawn over the feet
var rows_back: Node2D
var rows_front: Node2D
var walker := Vector2.ZERO
var eye := Vector2.ZERO
var stains: Node2D
var marks: Array = []
var ambient: CanvasModulate
var t := 0.0
static var _glow: Texture2D

## A picture with its normal map, or flat when stone depth is off.
static func art(n: String) -> CanvasTexture: return Ahead.picture(n)

static func glow_texture() -> Texture2D:
	if _glow == null:
		var i := Image.create(128, 128, false, Image.FORMAT_RGBA8)
		for y in 128:
			for x in 128:
				var d := Vector2(x - 63.5, y - 63.5).length() / 63.5
				var a := pow(clampf(1.0 - d, 0, 1), 1.7)
				a = floorf(a * 7.0 + 0.5) / 7.0   # a few clean rings, no grain
				i.set_pixel(x, y, Color(1, 1, 1, clampf(a, 0, 1)) * Color(a, a, a, 1))
		_glow = ImageTexture.create_from_image(i)
	return _glow

func setup(r: Room, realm: bool) -> void:
	room = r; elara = realm
	var s := r.size()
	ambient = CanvasModulate.new(); add_child(ambient)
	back = Sprite2D.new(); back.centered = false; back.z_index = -50; var sky := "cradle_empty" if r.name == "The Cradle" else r.bg      # she has come down from it
	back.texture = Ahead.picture("bg_%s_living" % sky)
	back_mat = ShaderMaterial.new(); back_mat.shader = Ahead.shader("backdrop")
	back_mat.set_shader_parameter("dead", Ahead.picture("bg_%s_dead" % sky)); back.material = back_mat; add_child(back)
	depth = Depth.new(); add_child(depth); depth.setup(r)
	if Painted.has(r): painted = Painted.new(); add_child(painted); painted.setup(self)
	haze = _fog(-47); veil = _fog(-40); mist = _fog(2)
	posts = Node2D.new(); posts.z_index = -1; posts.draw.connect(_draw_posts); posts.modulate = Color(0.62, 0.6, 0.64); add_child(posts)
	tiles = Node2D.new(); tiles.draw.connect(_draw_tiles); add_child(tiles)
	for k in PLANKS:
		var n := Node2D.new(); n.draw.connect(_draw_planks.bind(n, k)); n.z_index = 1; add_child(n); planks[k] = n
	molten = Node2D.new(); molten.z_index = 2; molten.draw.connect(_draw_molten); add_child(molten)
	var um := CanvasItemMaterial.new(); um.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; molten.material = um
	for x in range(2, r.cols, 6):
		for y in range(1, r.lines): if r.at(x, y) == "m" and r.at(x, y - 1) != "m": lamp(Vector2(x * T, y * T - 14), Color(1, 0.42, 0.16), 170, 1.5, false)
	stains = Node2D.new(); stains.z_index = 2; stains.draw.connect(func(): for m in marks: stains.draw_rect(m[0], m[1])); add_child(stains)
	shade = Sprite2D.new(); shade.centered = false; shade.z_index = 3; shade.scale = Vector2(4, 4); shade.texture_filter = TEXTURE_FILTER_NEAREST; add_child(shade)
	for th in r.things: _prop(th)
	if r.theme == "wheat": _sow()
	occlude(); _shade(); refresh(); set_realm(realm, Vector2.ZERO, true)
	if r.rows[r.lines - 1].contains("#") == false: pass

func _fog(z: int) -> ColorRect:
	var c := ColorRect.new(); c.size = Vector2(640, 360); c.z_index = z; c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new(); m.shader = Ahead.shader("fog"); c.material = m; add_child(c)
	return c

func _cell(cx: int, cy: int) -> bool:
	return room.at(cx, cy) == "#" or (room.at(cx, cy) == "X" and room.solid(cx, cy))

func _draw_tiles() -> void:
	# the mass of the ground is almost black; only its edges are stone that catches the light
	var body := art("body_" + room.theme); var cap := art("cap_" + room.theme); var side := art("side_" + room.theme); var under := art("under_" + room.theme)
	var ch := cap.get_height()
	for y in (0 if painted else room.lines):
		for x in room.cols:
			if _cell(x, y): tiles.draw_texture_rect_region(body, Rect2(x * T, y * T, T, T), Rect2(x * T % 240, y * T % 120, T, T))
	for y in (0 if painted else room.lines):   # slopes, two pixels at a time
		for x in room.cols:
			if not room.slope(x, y): continue
			for i in range(0, T, 2):
				var s := roundf(room.top(x * T + i + 1, y)); tiles.draw_texture_rect_region(body, Rect2(x * T + i, s, 2, (y + 1) * T - s), Rect2((x * T + i) % 240, int(s) % 120, 2, (y + 1) * T - s))
	for y in (0 if painted else room.lines):
		for x in room.cols:
			if not _cell(x, y): continue
			if y < room.lines - 1 and not _cell(x, y + 1): tiles.draw_texture_rect_region(under, Rect2(x * T, y * T, T, T), Rect2(x * T % 480, 0, T, T))
			if x > 0 and not _cell(x - 1, y) and not room.slope(x - 1, y): tiles.draw_texture_rect_region(side, Rect2(x * T, y * T, T, T), Rect2(0, y * T % 480, T, T))
			if x < room.cols - 1 and not _cell(x + 1, y) and not room.slope(x + 1, y): tiles.draw_texture_rect_region(side, Rect2(x * T + T, y * T, -T, T), Rect2(0, y * T % 480, T, T))
	for y in range(1, 0 if painted else room.lines):
		for x in room.cols:
			if room.slope(x, y):
				for i in range(0, T, 2):
					var s := roundf(room.top(x * T + i + 1, y)); tiles.draw_texture_rect_region(cap, Rect2(x * T + i, s - 2, 2, 46), Rect2((x * T + i) % 480, 0, 2, 46))
			if _cell(x, y) and not _cell(x, y - 1) and not room.slope(x, y - 1):
				var deep := 1
				while deep * T < ch and _cell(x, y + deep): deep += 1
				var h := mini(ch, deep * T)
				tiles.draw_texture_rect_region(cap, Rect2(x * T, y * T - 2, T, h), Rect2(x * T % 480, 0, T, h))
	var crack := art("crack"); var thorn := art("thorn"); var spike := art("spike"); var bars := art("gate")
	for y in room.lines:
		for x in room.cols:
			match room.at(x, y):
				"X": if _cell(x, y) and not painted: tiles.draw_texture_rect_region(crack, Rect2(x * T, y * T, T, T), Rect2(x * T % 100, y * T % 60, T, T))
				"T": tiles.draw_texture_rect_region(thorn, Rect2(x * T, y * T, T, T), Rect2(0, y * T % 80, T, T))
				"^": tiles.draw_texture(spike, Vector2(x * T, y * T + 6))
				"B": if room.solid(x, y): tiles.draw_texture(art("grille"), Vector2(x * T, y * T))
				"H":
					tiles.draw_texture_rect_region(art("ladder"), Rect2(x * T - 1, y * T, 22, T), Rect2(0, y * T % 40, 22, T))
					if room.at(x, y - 1) != "H": tiles.draw_texture_rect_region(art("ladder"), Rect2(x * T - 1, y * T - 10, 22, 10), Rect2(0, 10, 22, 10))
				"D", "G": if room.solid(x, y): tiles.draw_texture_rect_region(bars, Rect2(x * T, y * T, T, T), Rect2(0, y * T % 80, T, T))

## Shelves are carried on columns, except where one hangs from a wall or bridges a gap between walls.
func _draw_posts() -> void:
	if painted: return
	var a := art("post_" + room.theme)
	for y in room.lines:
		var x := 0
		while x < room.cols:
			if room.at(x, y) != "=": x += 1; continue
			var e := x
			while e < room.cols and room.at(e, y) == "=": e += 1
			var held := e - x < 3 or (x > 0 and _cell(x - 1, y)) or (e < room.cols and _cell(e, y)) or x == 0 or e == room.cols
			var spots := [(x + e) * T / 2] if e - x < 6 else [x * T + 34, e * T - 34]
			if not held:
				for px in spots:
					var foot := y + 1
					while foot < room.lines and not _cell(px / T, foot) and room.at(px / T, foot) != "=": foot += 1
					var top := y * T + 8; var tall := foot * T - top; var at := 0
					while at < tall:
						var from := 0 if at == 0 else 34; var n := mini(tall - at, 120 - from)
						posts.draw_texture_rect_region(a, Rect2(px - 23, top + at, 46, n), Rect2(0, from, 46, n)); at += n
			x = e

## The ledges of the other world glow for someone who is learning to change places.
func beckon(k: String, a: float) -> void: planks[k].modulate.a = a

func _draw_planks(n: Node2D, k: String) -> void:
	var a := art(PLANKS[k] if k != "=" else "shelf_" + room.theme); var w := a.get_width()
	for y in room.lines:
		var x := 0
		while x < room.cols:
			if room.at(x, y) != k: x += 1; continue
			var e := x
			while e < room.cols and room.at(e, y) == k: e += 1
			if painted and k == "=": x = e; continue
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
static func shadow(room: Room, broken: bool) -> Image:
	var w := room.cols * 5; var h := room.lines * 5
	var hard := Image.create(w, h, false, Image.FORMAT_RF)
	for y in h:
		for x in w: hard.set_pixel(x, y, Color(1.0 if stone(room, x / 5, y / 5, broken) else 0.0, 0, 0))
	var soft: Image = hard.duplicate()
	soft.resize(room.cols, room.lines, Image.INTERPOLATE_BILINEAR); soft.resize(w, h, Image.INTERPOLATE_CUBIC)
	var wide: Image = hard.duplicate()
	wide.resize(room.cols / 2, room.lines / 2, Image.INTERPOLATE_BILINEAR); wide.resize(w, h, Image.INTERPOLATE_CUBIC)
	var out := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var s := soft.get_pixel(x, y).r; var d := wide.get_pixel(x, y).r; var a: float
			if hard.get_pixel(x, y).r > 0.5: a = 0.0
			else: a = clampf(s * 0.5 + d * 0.2 - 0.12, 0, 0.36)
			a = floorf(a * 12.0 + 0.5) / 12.0
			out.set_pixel(x, y, Color(0.02, 0.01, 0.04, a))
	return out

static func stone(r: Room, cx: int, cy: int, broken: bool) -> bool: var c := r.at(cx, cy); return c == "#" or (c == "X" and not broken)
static func _key(r: Room, broken: bool) -> String: return r.name + ("*" if broken else "")
## Everything about a room that can be worked out before it is entered.
static func prepare(r: Room) -> void:
	for b in [false, true]:
		if b != Game.flags.has("broken:" + r.name) and not Array(r.rows).any(func(l): return "X" in l): continue
		Ahead.begin("shadow " + _key(r, b), shadow.bind(r, b)); Ahead.begin("blocks " + _key(r, b), blocks.bind(r, b))
	if r.theme == "wheat": Ahead.begin("crops " + r.name, sown.bind(r))
func _shade() -> void:
	var b := Game.flags.has("broken:" + room.name); shade.texture = ImageTexture.create_from_image(Ahead.answer("shadow " + _key(room, b), shadow.bind(room, b)))
static func blocks(room: Room, broken: bool) -> Array[Rect2]:
	var out: Array[Rect2] = []
	var used := {}
	for y in room.lines:
		for x in room.cols:
			if used.has(Vector2i(x, y)) or not stone(room, x, y, broken): continue
			var w := 1
			while x + w < room.cols and stone(room, x + w, y, broken) and not used.has(Vector2i(x + w, y)): w += 1
			var h := 1; var ok := true
			while y + h < room.lines and ok:
				for i in w:
					if not stone(room, x + i, y + h, broken) or used.has(Vector2i(x + i, y + h)): ok = false; break
				if ok: h += 1
			for j in h:
				for i in w: used[Vector2i(x + i, y + j)] = true
			# set back from the surface, so that light catches the face of the stone before shadow begins
			var b := Rect2(x * T, y * T, w * T, h * T); var ix := minf(12, b.size.x / 2 - 3); var iy := minf(15, b.size.y / 2 - 3)
			if x == 0: b.position.x -= 40; b.size.x += 40
			if x + w == room.cols: b.size.x += 40
			if y + h == room.lines: b.size.y += 40
			out.append(b.grow_individual(-ix, -iy, -ix, -iy))
	return out

func occlude() -> void:
	for o in occluders: o.queue_free()
	occluders.clear(); var br := Game.flags.has("broken:" + room.name)
	for q in Ahead.answer("blocks " + _key(room, br), blocks.bind(room, br)): _block(q)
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
	energy *= 0.34; l.set_meta("e", energy); l.energy = energy; l.set_meta("s", shadow); l.shadow_filter = Light2D.SHADOW_FILTER_PCF13; l.shadow_filter_smooth = 5.0; l.shadow_color = Color(0, 0, 0, 0.8)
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
		"banner": var s := _spr("banner", p + Vector2(0, 84), -2); var m := ShaderMaterial.new(); m.shader = Ahead.shader("cloth"); m.set_shader_parameter("glow", 0.55); s.material = m
		"window": lamp(p, Color(1, 0.36, 0.3), 330, 0.8, false).set_meta("realm", true)
		"brazier": _spr("brazier", p, 2); fires.append([p + Vector2(0, -38), 11.0]); lamp(p + Vector2(0, -48), Color(1, 0.55, 0.26), 200, 2.0)
		"beacon": _spr("beacon", p, -1); fires.append([p + Vector2(0, -68), 30.0]); lamp(p + Vector2(0, -96), Color(1, 0.5, 0.24), 420, 2.6, false)
		"warbanner": var s := _spr("warbanner", p + Vector2(0, 150), -2); var m := ShaderMaterial.new(); m.shader = Ahead.shader("cloth"); m.set_shader_parameter("glow", 0.55); s.material = m
		"anvil", "rack", "ballista", "scarecrow", "cart", "fence", "longtable": _spr(th.kind, p + Vector2(0, 1), -1)
		"stook", "carcass": _spr(th.kind, p + Vector2(0, 1), 2)
		"talk":
			var k: String = {digger = "pilgrim", nun = "sister", soldier = "guard", miller = "reaper", granary = "sister", verger = "hushed", nurse = "sister"}[th.note]; var rig: Dictionary = Foe.PARTED[k].data; var s := Sprite2D.new(); s.texture = art(k); s.region_enabled = true
			Foe.place(s, rig, 0, false); s.position = p; s.z_index = 3; s.set_meta("rig", rig); s.modulate = {digger = Color(0.8, 0.82, 0.95), nun = Color(1.2, 1.15, 1.0), soldier = Color(0.95, 0.85, 0.8), miller = Color(1.05, 1.0, 0.95), granary = Color(1.5, 1.2, 0.7, 0.75), verger = Color(1.15, 1.1, 1.05), nurse = Color(1.3, 1.1, 1.05)}[th.note]
			if k == "sister": s.position.y -= 8
			add_child(s); people.append(s); lamp(p + Vector2(-16, -44), Color(1, 0.8, 0.5), 120, 1.0, false)
		"anchor": var s := _spr("anchor", p + Vector2(0, 22), 1); s.self_modulate = Color(1.7, 1.5, 1.3); rings.append(p + Vector2(0, -2))
		"vent": _spr("vent", p + Vector2(0, 8), 2)
		"coffin":
			_spr("coffin", p, 2); _spr("pall", p + Vector2(22, 0), 2)
		"bones": _spr("bones", p + Vector2(0, 2), 2)
		"tallcandle": _spr("tallcandle", p, 2); flames.append(p + Vector2(0, -90)); lamp(p + Vector2(0, -88), Color(1, 0.62, 0.3), 170, 1.9)
		"column", "grave", "bell", "door": _spr(th.kind if th.kind != "door" or not Room.unlocked() else "door_open", p + (Vector2(0, 70) if th.kind == "bell" else Vector2.ZERO), -1 if th.kind != "grave" else 2)
		"leaves": var s := _spr("leaves", p + Vector2(190, 6), 1); s.region_enabled = false
		"shrine":
			_spr("shrine", p, 2); lamp(p + Vector2(0, -44), Color(1, 0.6, 0.3), 215, 1.9)
		"water":
			var a: PackedStringArray = th.note.split(" "); var c := ColorRect.new()
			c.position = Vector2(th.x - 10, int(a[0]) * T - 2); c.size = Vector2(int(th.y / T) * T, 60); c.z_index = 12; c.mouse_filter = Control.MOUSE_FILTER_IGNORE
			c.set_meta("water", true); c.position.y = int(a[0]) * T; var m := ShaderMaterial.new(); m.shader = Ahead.shader("water")
			m.set_shader_parameter("height", 60.0); m.set_shader_parameter("width", c.size.x); c.material = m; add_child(c)

func refresh() -> void:
	for l in lights:
		l.shadow_enabled = Game.fx[1] and l.get_meta("s")
	Ahead.renew()
	shade.visible = true; shade.modulate.a = 1.0 if Game.fx[2] else 0.0
	mist.visible = Game.fx[4]; haze.visible = Game.fx[4]; veil.visible = Game.fx[4] and Game.fx[6]
	depth.refresh()
	_paint()

## A spot of blood on the top of a stone, sometimes running down its face.
func stain(p: Vector2, c: Color, s: int) -> void:
	var x := roundf(p.x); c = Color(c.r * 1.5, c.g * 1.5, c.b * 1.5, 0.88)
	marks.append([Rect2(x - s, p.y - 1 - randi() % 2, s * 2 + randi() % 3, 1), c]); marks.append([Rect2(x - s + 1, p.y, s + 1, 1), c.darkened(0.2)])
	if s > 1 and randf() < 0.5: marks.append([Rect2(x, p.y + 1, 1, randi_range(2, 9)), c.darkened(0.25)])
	while marks.size() > 700: marks.pop_front()
	stains.queue_redraw()

func rebuild() -> void:
	if painted and painted.loose: painted.loose.visible = not Game.flags.has("broken:" + room.name)
	tiles.queue_redraw(); occlude(); _shade()

func set_realm(e: bool, from: Vector2, now := false) -> void:
	elara = e
	_ring("to_dead", e); _ring("origin", from)
	if now: _ring("radius", 5000.0)
	else:
		var tw := create_tween(); tw.tween_method(func(v): _ring("radius", v), 0.0, 1300.0, 0.6).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
		tw.tween_callback(func(): _ring("radius", 5000.0))
	_paint()

## Both worlds at once: around the one who follows lies a circle of their own realm.
func both(at: Vector2, radius: float) -> void:
	_ring("to_dead", not elara); _ring("origin", at); _ring("radius", radius)

func _ring(k: String, v) -> void:
	back_mat.set_shader_parameter(k, v); depth.realm(k, v)
	if painted: painted.realm(k, v)

## Each place has its own air: the colour everything far away sinks into. Living, then dead.
const AIR := {bridge = ["d09682", "65949d"], oldsteps = ["b87a70", "65949d"], parish = ["b87a70", "65949d"], belltower = ["b5b1ab", "65949d"], cathedral = ["d8cbb3", "7aa6ae"], tree = ["a5a2af", "65949d"], ward = ["77785a", "49778a"],
	nave = ["3a2430", "1d3546"], crypt = ["26262b", "1a2f3d"], vault = ["2f3a31", "23434f"], ossuary = ["2b2229", "1a2f3d"], reliquary = ["2b2621", "1b2f3c"], citadel = ["2c1f28", "1a2f3d"],
	wheat = ["8b7a58", "d9b05c"], rampart = ["9c4d40", "5d8896"], foundry = ["2e1b1a", "1a3442"], keep = ["2f1820", "1a3040"]}
## What the dead remember of a place colours it: fields still gold, a cathedral at first light. Elsewhere they see only cold.
static func memory(r: Room) -> Vector4: return Vector4(1.55, 1.12, 0.5, 0.8) if r.theme == "wheat" else (Vector4(1.72, 1.2, 1.02, 0.8) if r.bg == "silence" else (Vector4(1.7, 1.58, 1.36, 0.82) if r.bg == "cradle" else Vector4.ZERO))
const OPEN := ["silence", "cradle", "parish", "oldsteps", "wheat", "fields", "rampart", "bridge", "belltower", "cathedral", "tree"]

func _paint() -> void:
	var open: bool = room.bg in OPEN or painted != null or room.bg == "ward"
	ambient.color = (Color(0.98, 0.96, 0.95) if open else Color(0.86, 0.83, 0.84)) if not elara else (Color(0.62, 0.84, 0.96) if open else Color(0.52, 0.72, 0.84))
	if room.theme == "wheat": ambient.color = Color(0.93, 0.9, 0.86) if not elara else Color(1.04, 0.93, 0.76)   # the dead remember the harvest
	if room.bg == "cradle": ambient.color = Color(1.02, 0.93, 0.98) if not elara else Color(1.06, 1.02, 0.96)
	if room.bg == "silence": ambient.color = Color(0.9, 0.95, 1.05) if not elara else Color(1.1, 0.97, 0.9)
	planks["c"].modulate = Color(1.2, 1.12, 1.0) if not elara else Color(1, 0.9, 0.8, 0.5)
	planks["e"].modulate = Color(1.15, 1.3, 1.35) if elara else Color(0.85, 1.1, 1.25, 0.5)
	for k in planks: planks[k].queue_redraw()
	var airs: Array = Painted.AIRS[painted.mood] if painted else AIR[room.bg]; var air := Color(airs[int(elara)])
	for q in [mist, haze, veil]: q.material.set_shader_parameter("tint", air.lightened(0.12)); q.material.set_shader_parameter("shafts", 0.0)
	if painted: painted.queue_redraw(); mist.material.set_shader_parameter("amount", 0.12)
	depth.tint(Color({rampart = "9c4a3c", fields = "8f8460", silence = "5d7396", cradle = "5a2440"}.get(room.bg, "b87a70")) if painted else Color(airs[0]), Color({fields = "e2c07a", silence = "e3ada2", cradle = "d9ccb4"}.get(room.bg, "65949d")) if painted else Color(airs[1]))
	haze.material.set_shader_parameter("amount", 0.35 if open else 0.2); veil.material.set_shader_parameter("amount", 0.5 if open else 0.3); mist.material.set_shader_parameter("amount", 0.0 if open else 0.16)
	back_mat.set_shader_parameter("dim", 1.0)
	for l in lights:
		if l.has_meta("realm"): l.color = Color(0.35, 0.75, 0.9) if elara else Color(1, 0.36, 0.3)

func follow(cam: Vector2, hero := Vector2.ZERO) -> void:
	if painted: painted.follow(cam, hero)
	depth.follow(cam, hero); walker = hero; eye = cam
	var s := room.size(); var spare := Vector2(836 - 640, 470 - 360)
	var f := Vector2(cam.x / maxf(1, s.x - 640) if s.x > 640 else 0.5, cam.y / maxf(1, s.y - 360) if s.y > 360 else 0.85)
	back.position = (cam - spare * f.clamp(Vector2.ZERO, Vector2.ONE)).round()
	for q in [mist, haze, veil]: q.position = cam; q.material.set_shader_parameter("shift", cam * (0.3 if q == haze else (0.55 if q == veil else 1.2)))

func _process(dt: float) -> void:
	t += dt
	for i in lights.size():
		var l := lights[i]
		if not l.has_meta("realm"): l.energy = l.get_meta("e") * (0.92 + 0.08 * sin(t * 7.0 + i * 2.1) + 0.05 * sin(t * 17.3 + i))
	for s in people:
		var rig: Dictionary = s.get_meta("rig"); var a: Dictionary = rig.anims.idle
		s.flip_h = walker.x > s.position.x; Foe.place(s, rig, int(a.start) + int(t * 9.0) % int(a.count), s.flip_h)
	if rows_back: rows_back.queue_redraw(); rows_front.queue_redraw()
	queue_redraw(); molten.queue_redraw()

## The crop: grey stubble to the living, a standing harvest to the dead. It leans with the wind and parts for whoever walks through.
static func sown(room: Room) -> Array:
	var crops := []
	var r := RandomNumberGenerator.new(); r.seed = hash(room.name)
	for x in range(2, room.cols * T - 2, 4):
		for y in range(1, room.lines):
			var cx := x / T; var s := room.top(x, y)
			if s == INF and stone(room, cx, y, false) and not stone(room, cx, y - 1, false) and not room.slope(cx, y - 1): s = y * T
			if s == INF: continue
			var thick := sin(x * 0.011 + y) + sin(x * 0.027) * 0.6
			if room.things.any(func(th): return th.kind in ["shrine", "relic", "vessel"] and absf(th.x - x) < 26): thick = -1.0
			if r.randf() < 0.5 + thick * 0.4: crops.append([x + r.randi_range(-1, 2), s, r.randf_range(0.6, 1.15), r.randf() * TAU, r.randf() < 0.3])
	return crops
func _sow() -> void:
	crops = Ahead.answer("crops " + room.name, sown.bind(room))
	rows_back = Node2D.new(); rows_back.z_index = -1; rows_back.draw.connect(_draw_crops.bind(false)); add_child(rows_back)
	rows_front = Node2D.new(); rows_front.z_index = 6; rows_front.draw.connect(_draw_crops.bind(true)); add_child(rows_front)

func _draw_crops(front: bool) -> void:
	var n := rows_front if front else rows_back; var full := 34.0 if elara else 20.0
	var c: Array = [Color("5b3c1c"), Color("a87530"), Color("e2b450"), Color("fff0ae")] if elara else [Color("2b2119"), Color("5a4732"), Color("85704f"), Color("ad9874")]
	for s in crops:
		if s[4] != front or s[0] < eye.x - 20 or s[0] > eye.x + 660 or s[1] < eye.y - 10 or s[1] > eye.y + 400: continue
		var h: float = full * s[2] * (0.62 if front else 1.0); var away: float = s[0] - walker.x; var lean: float = (sin(t * 1.4 + s[0] * 0.021) * 0.13 + sin(t * 3.1 + s[3]) * 0.04 + 0.08) * h
		if absf(away) < 26 and absf(walker.y - s[1]) < 30: lean += signf(away) * (1.0 - absf(away) / 26.0) * 11.0
		var tone: Color = c[0] if front else c[1]; var part := h / 4.0
		for i in 4: n.draw_rect(Rect2(roundf(s[0] + lean * pow((i + 0.5) / 4.0, 1.7)), roundf(s[1] - part * (i + 1)), 1, ceilf(part) + 1), tone)
		if elara or s[2] > 0.95:   # the ear, heavy enough to bow
			var top := Vector2(s[0] + lean, s[1] - h)
			for i in 4: n.draw_rect(Rect2((top + Vector2((i % 2) * 2 - 1 + i * 0.4 * signf(lean), -i * 2)).round(), Vector2(2, 2)), c[1] if front else c[2 if i % 2 else 3])

const HOT := [Color("fff0b8"), Color("ffb347"), Color("e8602a"), Color("9c2a1c"), Color("4a1218")]
const COLD := [Color("effcff"), Color("a5e6ee"), Color("4fb0c6"), Color("27687f"), Color("133748")]

## Molten iron: a bright skin that rolls, darker beneath. And every larger fire, in flat tongues.
func _draw_molten() -> void:
	var c: Array = COLD if elara else HOT
	for y in room.lines:
		for x in room.cols:
			if room.at(x, y) != "m": continue
			var top := y == 0 or room.at(x, y - 1) != "m"
			molten.draw_rect(Rect2(x * T, y * T, T, T), c[3] if top else c[4])
			if not top: continue
			for i in range(0, T, 4):
				var X := x * T + i; var h := roundf(sin(X * 0.05 + t * 1.6) * 2 + sin(X * 0.13 - t * 2.3) * 1.5); var cy := y * T + 3 + h
				molten.draw_rect(Rect2(X, cy, 4, 9), c[2]); molten.draw_rect(Rect2(X, cy, 4, 4), c[1]); molten.draw_rect(Rect2(X, cy, 4, 1), c[0])
				if (X / 4 + int(t * 1.5)) % 13 == 0: molten.draw_rect(Rect2(X, cy + 11, 8, 2), c[2])
	for y in room.lines:      # walls of light: gold rings hold the living, blue rings the dead
		for x in room.cols:
			var w := room.at(x, y)
			if w != "V" and w != "U": continue
			var k: Array = HOT if w == "V" else COLD; var shut := (w == "U") == elara; var a := (0.92 if shut else 0.22) * (0.9 + 0.1 * sin(t * 3.0 + y)); var o := Vector2(x * T + 10, y * T + 10)
			if shut: molten.draw_rect(Rect2(x * T + 3, y * T, 14, T), Color(k[2], 0.16)); molten.draw_rect(Rect2(x * T + 7, y * T, 6, T), Color(k[1], 0.14))
			for i in 24:
				var g := i / 24.0 * TAU; var q := o + Vector2(cos(g) * 7.0, sin(g) * 12.0); if (i + int(t * 7.0) + y * 5) % 8 == 0 and shut: molten.draw_rect(Rect2(q.round() - Vector2(1, 1), Vector2(3, 3)), Color(k[0], a)); continue
				if shut or i % 2 == 0: molten.draw_rect(Rect2(q.round(), Vector2(2, 2)), Color(k[1] if sin(g) < 0.2 else k[2], a))
			if w != room.at(x, y - 1) or y == 0: molten.draw_rect(Rect2(x * T, y * T - 2, T, 4), Color("3a3440")); molten.draw_rect(Rect2(x * T, y * T - 2, T, 1), Color(k[2], 0.9))
			if y == room.lines - 1 or w != room.at(x, y + 1): molten.draw_rect(Rect2(x * T, y * T + T - 2, T, 4), Color("3a3440")); molten.draw_rect(Rect2(x * T, y * T + T - 2, T, 1), Color(k[2], 0.9))
	for p in rings:   # each ring hangs on a chain, with a scrap of red thread to mark it
		var y := p.y; var i := 0
		while y > p.y - 150 and y > 0 and not room.solid(floori(p.x / T), floori((y - 4) / T)):
			molten.draw_rect(Rect2(p.x - (2 if i % 2 == 0 else 1), y - 4, 4 if i % 2 == 0 else 2, 4), Color("8f7a68") if i % 2 == 0 else Color("544540")); y -= 4; i += 1
		var w := sin(t * 2.0 + p.x) * 2; molten.draw_rect(Rect2(p.x + 3, p.y + 1, 3, 3), Color("d8433f"))
		for j in 6: molten.draw_rect(Rect2(roundf(p.x + 5 + w * j / 6.0), p.y + 3 + j * 2, 2, 2), Color("d8433f") if j < 3 else Color("8e2530"))
	for f in fires: tongues(molten, f[0], f[1], t + f[0].x, c)

## A fire drawn as nested tongues, each a flat colour.
static func tongues(n: CanvasItem, p: Vector2, size: float, time: float, c: Array) -> void:
	for tone in [3, 2, 1, 0]:
		var k: float = [0.36, 0.62, 0.84, 1.0][tone]; var w := size * k
		var i := -w
		while i <= w:
			var u := i / maxf(1.0, w); var h := size * 2.0 * k * (1.0 - u * u) * (0.72 + 0.28 * sin(time * 9.0 + i * 0.55) * sin(time * 5.3 - i * 0.31))
			if h > 1: n.draw_rect(Rect2(roundf(p.x + i + sin(time * 4.0) * h * 0.06), roundf(p.y - h), 2, ceilf(h)), c[tone])
			i += 2.0

func _draw() -> void:
	z_index = 0
	for i in flames.size():
		var p: Vector2 = flames[i]; var k := int(t * 9 + i * 1.7) % 4
		var a := Color(1.6, 0.8, 0.25) if not elara else Color(0.5, 1.3, 1.6)
		# drawn unlit-bright so the glow pass picks them up
		draw_rect(Rect2(p.x - 1, p.y - 3 - k % 2, 3, 4 + k % 2), a * 1.2)
		draw_rect(Rect2(p.x, p.y - 5 - (1 if k == 2 else 0), 1, 5), Color(1.5, 1.45, 1.2))
