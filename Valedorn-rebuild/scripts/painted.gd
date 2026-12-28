class_name Painted
extends Node2D
## A room painted whole instead of built from repeated stone: a wall behind, the stone you stand on,
## something close to the eye, and small things that move. Pictures: art/room_<name>_back, _front, _near.

## What moves in each is listed in data/painted/<name>.json, written by the painters in tools/.
## shafts: left x y, right x y, how far the light falls x y, strength. crows perch until someone comes near.
const AIRS := {"dusk": ["b87a70", "65949d"], "crypt": ["3c4d48", "2c5560"], "ward": ["8b8a4e", "5f8f80"], "roots": ["9a7f88", "65949d"], "forge": ["7a4636", "3f6674"], "tower": ["b88a94", "7296a8"], "silence": ["5f7596", "d9a79c"], "cradle": ["5a2843", "d9ccb4"], "rampart": ["9c4d40", "5d8896"], "keep": ["6a2c30", "3a6070"], "foundry": ["5a3a30", "3a5a66"], "fields": ["8f8460", "d8b56a"]}
const BEAMS := {"dusk": "ff9961", "crypt": "a8c9b0", "ward": "d8d66a", "roots": "ffa57a", "forge": "ff8a4a", "tower": "ffb28c", "rampart": "ff8a55", "keep": "ff5f48", "foundry": "ff8444", "fields": "f0d890", "silence": "a9c8f0", "cradle": "ff8f8a"}
const LAG := 0.04                 # the far wall slides this much behind the stone in front of it
const RUSH := 0.35                # and what is near slides this much ahead
const CROW := preload("res://art/crow.png")
var view: RoomView
var d: Dictionary
var back: Node2D
var front: Node2D
var near: Node2D
var loose: Node2D               # stone that a falling blade can break
var mood := "dusk"
var sparks: Array = []
var gears: Array = []
var air: Node2D
var life: Node2D
var mats: Array[ShaderMaterial] = []
var motes: Array = []
var birds: Array = []
var beams: Array = []
var hung: Array = []
var cords: Array = []
var lamps: Array = []
var hero := Vector2.ZERO
var last := Vector2.ZERO
var push := 0.0
var cam := Vector2.ZERO
var t := 0.0

static func key(r: Room) -> String: return r.name.to_lower().replace(" ", "_")
static func has(r: Room) -> bool: return FileAccess.file_exists("res://data/painted/%s.json" % key(r))

func setup(v: RoomView) -> void:
	view = v; var k := key(v.room); d = JSON.parse_string(FileAccess.get_file_as_string("res://data/painted/%s.json" % k)); mood = d.mood
	back = _plate("room_%s_back" % k, -6, 0.62); front = _plate("room_%s_front" % k, 0, 0.3); near = _plate("room_%s_near" % k, 14, 0.85)
	mats[2].set_shader_parameter("front", true)
	if ResourceLoader.exists("res://art/room_%s_loose.png" % k): loose = _plate("room_%s_loose" % k, 0, 0.3); loose.visible = not Game.flags.has("broken:" + v.room.name)
	air = Node2D.new(); air.z_index = -3; air.draw.connect(_draw_air); back.add_child(air); air.z_as_relative = false
	var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; air.material = m
	for g in d.get("gears", []):   # wheels let into the wall; they turn by whole notches, never smoothly
		var s := Sprite2D.new(); s.texture = RoomView.art(g[2] if g[2] is String else "gear_%d" % int(g[2])); s.position = Vector2(g[0], g[1]); s.material = mats[0]; back.add_child(s); gears.append([s, g[3], g[4], PI / (120 if g[2] is String else 48)])
	life = Node2D.new(); life.z_index = 1; life.draw.connect(_draw_life); add_child(life)
	for l in d.lamps:
		var p: PointLight2D = v.lamp(Vector2(l[0], l[1]), Color.WHITE, l[2], l[3], false); lamps.append([p, l[4], Vector2(l[0], l[1])])
	for s in d.shafts: beams.append([Vector2(s[0], s[1]), Vector2(s[2], s[3]), Vector2(s[4], s[5]), s[6]])
	for c in d.cloths: hung.append([Vector2(c[0], c[1]), c[2], c[3]])
	for r in d.ropes: cords.append([Vector2(r[0], r[1]), r[2], r[3] > 0])
	for e in d.embers: for i in 26: sparks.append([Vector2(e[0], e[1]), e[2], randf()])
	for i in 54 * v.room.span.x: motes.append(Vector3(randf() * v.room.size().x, randf() * 380, randf() * TAU))
	for c in d.crows: birds.append({p = Vector2(c[0], c[1]), near = c[2] > 0, v = Vector2.ZERO, away = false, seed = randf() * 9.0, left = randf() < 0.5})

## A plate is hung in pieces, so that each piece is lit by the few lamps near it.
func _plate(pic: String, z: int, ghost: float) -> Node2D:
	var n := Node2D.new(); n.z_index = z; var tex := RoomView.art(pic); var m := ShaderMaterial.new(); m.shader = load("res://shaders/layer.gdshader"); m.set_shader_parameter("depth", 0.0); m.set_shader_parameter("ghost", ghost); m.set_shader_parameter("memory", RoomView.memory(view.room)); mats.append(m); add_child(n)
	for y in range(0, tex.get_height(), 180):
		for x in range(0, tex.get_width(), 320):
			var s := Sprite2D.new(); s.centered = false; s.texture = tex; s.region_enabled = true; s.region_rect = Rect2(x, y, mini(320, tex.get_width() - x), mini(180, tex.get_height() - y)); s.position = Vector2(x, y); s.material = m; n.add_child(s)
	return n

func realm(k: String, v) -> void:
	for m in mats: m.set_shader_parameter(k, v)

func follow(c: Vector2, h: Vector2) -> void:
	cam = c; push = lerpf(push, clampf((h.x - last.x) * 2.0, -9, 9), 0.12); last = h; hero = h
	back.position = Vector2(c.x - (view.room.size().x - 640.0) / 2.0, c.y - (view.room.size().y - 360.0)).round() * LAG; back.position = back.position.round(); near.position = (-c * RUSH).round()
	near.visible = Game.fx[6]; mats[2].set_shader_parameter("hero", h)

func _process(dt: float) -> void:
	t += dt
	for l in lamps:
		l[0].position = l[2] + back.position
		l[0].color = (Color(0.45, 0.8, 0.95) if view.elara else {sky = Color(BEAMS[mood]).lightened(0.08), rose = Color(1, 0.4, 0.3) if mood != "ward" else Color(0.95, 0.9, 0.4), fire = Color(1, 0.62, 0.3)}[l[1]])
	for g in gears: g[0].rotation = snappedf(t * g[1] * (-0.4 if view.elara else 1.0) + g[2], g[3])   # among the dead they run backwards
	for i in motes.size():
		var m: Vector3 = motes[i]
		m.x += (sin(t * 0.5 + m.z) * 7.0 - 3.0) * dt; m.y += ((4.0 + 3.0 * sin(m.z)) * (-1.6 if view.elara else 1.0)) * dt; motes[i] = Vector3(fposmod(m.x, view.room.size().x), fposmod(m.y, 380), m.z)
	for b in birds:
		if not b.away and hero.distance_to(b.p + back.position) < 74: b.away = true; b.v = Vector2(signf(b.p.x - hero.x + 0.1) * randf_range(60, 100), -randf_range(70, 110)); b.left = b.v.x < 0
		if b.away: b.p += b.v * dt; b.v.y -= 40 * dt
	air.queue_redraw(); life.queue_redraw()

## Light falling through the windows, in flat steps, and the dust that shows it.
func _draw_air() -> void:
	var c := (Color(0.42, 0.75, 0.9) if mood != "silence" else Color("ffc9a0")) if view.elara else Color(BEAMS[mood]); var n := 7
	for i in d.shafts.size():
		var s: Array = beams[i]; if s[1].x + maxf(s[2].x, 0) < cam.x - 20 or s[0].x + minf(s[2].x, 0) > cam.x + 660: continue
		var breath: float = (0.115 + 0.02 * sin(t * 0.5 + i * 1.7)) * s[3]
		for q in 2:   # a broad beam and a brighter heart
			var a: Vector2 = s[0].lerp(s[1], 0.24 * q); var b: Vector2 = s[1].lerp(s[0], 0.24 * q)
			for j in n:
				var u := float(j) / n; var w := float(j + 1) / n
				air.draw_colored_polygon(PackedVector2Array([a + s[2] * u, b + s[2] * u, b + s[2] * w, a + s[2] * w]), Color(c, breath * (1.0 - u)))
	for m in motes:
		var p := Vector2(m.x, m.y + cam.y) - back.position; var k := 0.12
		for s in beams:
			var u: float = (p.y - s[0].y) / s[2].y
			if u > 0 and u < 1 and p.x > s[0].x + s[2].x * u and p.x < s[1].x + s[2].x * u: k = 0.62 * (1.0 - u * 0.6); break
		air.draw_rect(Rect2(p.round(), Vector2.ONE), Color(c.lightened(0.4), k * (0.6 + 0.4 * sin(t * 1.3 + m.z * 3.0))))

func _draw_life() -> void:
	if view.room.name == "Where Death Waits" and Game.flags.has("boss:death"): _broken_seal(back.position)
	var lag := back.position; var hot: Array = RoomView.COLD if view.elara else RoomView.HOT
	for q in d.get("threads", []):     # red thread, drawn tight, with a tremor running down it
		var a := Vector2(q[0], q[1]) + lag; var b := Vector2(q[2], q[3]) + lag; var n := int(a.distance_to(b) / 3.0); var side := (b - a).normalized().orthogonal(); var beat := fposmod(t * 0.22 + q[0] * 0.013, 1.6)
		for i in n:
			var u := i / float(n); var near := maxf(0.0, 1.0 - absf(u - beat) * 9.0); var p := (a.lerp(b, u) + side * (sin(u * PI) * float(q[4]) + sin(u * 40.0 + t * 9.0) * near * 2.0)).round()
			life.draw_rect(Rect2(p, Vector2(1, 4)), Color("6e1a2a").lerp(Color(2.0, 0.55, 0.5), near))
	for q in d.get("snow", []):        # snow through the broken roof; among the dead it is petals
		for i in 46:
			var u := fposmod(t * (0.045 + 0.02 * (i % 3)) + i * 0.381, 1.0); var p := Vector2(lerpf(q[0], q[1], fposmod(i * 0.618, 1.0)) + sin(t * 0.7 + i * 1.9) * 12.0 - u * 26.0, lerpf(q[2], q[3], u)) + lag
			if p.y > cam.y - 4 and p.y < cam.y + 364: life.draw_rect(Rect2(p.round(), Vector2(2, 2) if i % 4 == 0 else Vector2.ONE), Color("ffd9d6" if view.elara else "e6eefc", 0.85 * minf(1.0, (1.0 - u) * 6.0)))
	for q in d.get("smoke", []):
		for i in 9:
			var u := fposmod(t * 0.045 + i / 9.0 + q[0] * 0.013, 1.0); var p := Vector2(q[0] + sin(u * 5.0 + q[0]) * 14.0 + u * 46.0, q[1] - u * 170.0) + lag; var r := roundf(5.0 + u * 22.0)
			for k in 4: life.draw_circle((p + Vector2(sin(i * 2.1 + k * 1.9) * r * 0.55, cos(i * 1.3 + k * 2.4) * r * 0.35)).round(), roundf(r * [0.62, 0.5, 0.42, 0.34][k]), Color(0.05, 0.04, 0.05, 0.10 * sin(u * PI)))
	for q in d.get("pours", []):       # iron running from the lip of a crucible: a dark skin, a bright heart, drops where it lands
		var y: float = q[1]
		while y < q[2]:
			var w: float = q[3] + sin(y * 0.11 - t * 9.0) * 0.8 + (1.0 if y < q[1] + 8 else 0.0); var x: float = q[0] + sin(y * 0.03 + t * 0.7) * 0.8 + lag.x
			life.draw_rect(Rect2(roundf(x - w - 1), roundf(y + lag.y), roundf(w * 2 + 2), 4), hot[2]); life.draw_rect(Rect2(roundf(x - w), roundf(y + lag.y), roundf(w * 2), 4), hot[1]); life.draw_rect(Rect2(roundf(x - w * 0.4), roundf(y + lag.y), 1, 4), hot[0]); y += 4
		for i in 7: var u := fposmod(t * 1.6 + i * 0.37, 1.0); life.draw_rect(Rect2((Vector2(q[0] + (i - 3) * 5.0 * u, q[2] - sin(u * PI) * (7.0 + i % 3 * 5.0)) + lag).round(), Vector2.ONE), hot[1 if u < 0.6 else 2])
	for c in hung:       # torn strips of pall: dark weave, one lit fold, hems in ribbons
		var hem: Array = [Color("2c0f1a"), Color("5c1a26"), Color("8d2c30")] if not view.elara else [Color("0f1c2b"), Color("1e3b50"), Color("376478")]
		for x in 15:
			var tall: float = c[1] * (0.62 + 0.38 * absf(sin(x * 1.9 + c[0].x))); var y := 0.0
			while y < tall:
				var u: float = y / c[1]; var sway := sin(t * 1.2 + c[0].x + u * 3.0) * 5.0 * u * u + _near(c[0] + Vector2(7, y)) * u
				var fold := sin(x * 0.9 + u * 2.0 + sin(t * 1.2 + c[0].x + u * 3.0) * 0.7)
				life.draw_rect(Rect2((c[0] + Vector2(x - 7 + sway, y)).round(), Vector2(1, 4)), hem[0 if fold < -0.2 else (1 if fold < 0.75 else 2)]); y += 4
	for r in cords:
		var y := 0.0; var i := 0
		while y < r[1]:
			var u: float = y / r[1]; var p: Vector2 = (r[0] + Vector2(sin(t * 0.8 + r[0].x) * 5.0 * u + _near(r[0] + Vector2(0, y)) * u, y)).round()
			if r[2]: life.draw_rect(Rect2(p.x - 1, p.y, 3, 3), Color("5d4a3d") if i % 2 else Color("86705a")); y += 3
			else: life.draw_rect(Rect2(p.x - (2 if i % 2 else 1), p.y, 4 if i % 2 else 2, 4), Color("3b3440") if i % 2 else Color("6b616b")); y += 4
			i += 1
		var e: Vector2 = (r[0] + Vector2(sin(t * 0.8 + r[0].x) * 5.0 + _near(r[0] + Vector2(0, r[1])), r[1])).round()
		if r[2]:
			for j in 5: life.draw_rect(Rect2(e.x - 3 + j * 1.5, e.y, 1, 7 - absi(j - 2)), Color("86705a"))
		else: life.draw_rect(Rect2(e.x - 1, e.y, 3, 5), Color("6b616b")); life.draw_rect(Rect2(e.x + 1, e.y + 4, 3, 2), Color("8a7f86"))
	for s in sparks:
		var u: float = fposmod(t * (0.22 + s[2] * 0.2) + s[2] * 7.0, 1.0); var p: Vector2 = s[0] + lag + Vector2((s[2] * 13.7 - floorf(s[2] * 13.7) - 0.5) * 2.0 * s[1] * (1.0 - u * 0.5) + sin(t * 3.0 + s[2] * 40.0) * 7.0 * u, -u * 150.0)
		life.draw_rect(Rect2(p.round(), Vector2(1, 1) if u > 0.4 else Vector2(2, 2)), (Color(0.4, 1.0, 1.3) if view.elara else Color(1.8, 0.9 - u * 0.5, 0.3)) * Color(1, 1, 1, 1.0 - u))
	for e in d.get("petals", []): for i in int(e[0]):
		var u := fposmod(t * (0.05 + 0.013 * (i % 4)) + i * 0.381, 1.0); var y: float = u * view.room.size().y; var p := Vector2(fposmod(i * 97.0, view.room.size().x) + sin(t * 1.1 + i) * 16.0 + sin(y * 0.03 + i) * 12.0, y).round(); var turn := int(t * 4.0 + i) % 3
		life.draw_rect(Rect2(p, Vector2([3, 2, 1][turn], [1, 2, 3][turn])), Color("5fa3b8") if view.elara else [Color("b8463a"), Color("8a2a2e"), Color("dc7850")][i % 3])
	for i in d.drips.size():
		var q: Array = d.drips[i]; var u := fmod(t * 0.55 + i * 0.37, 1.7)
		if u < 1: var y: float = q[1] + (q[2] - q[1]) * u * u; life.draw_rect(Rect2(q[0], y - 4, 1, 4), Color(0.6, 0.72, 0.85, 0.55))
		elif u < 1.2:
			var w := (u - 1.0) * 26.0; for s in [-1, 1]: life.draw_rect(Rect2(roundf(q[0] + w * s), q[2] - 2 - roundf(sin((u - 1.0) * 15.7) * 4), 1, 1), Color(0.7, 0.8, 0.9, 0.7))
	for q in d.get("blaze", []):       # a furnace: tongues of fire, tallest in the middle, each beating to its own time
		var n := int(q[2] / 2.0)
		for i in range(-n, n + 1):
			var arch := 1.0 - pow(absf(i) / (n + 1.0), 2.0); var tall: float = q[3] * arch * (0.55 + 0.25 * sin(t * 7.0 + i * 1.9) + 0.2 * sin(t * 11.0 + i * 0.7)); var at := (Vector2(q[0] + i * 2, q[1]) + lag).round()
			for k in 3: var h := roundf(tall * [1.0, 0.66, 0.3][k]); life.draw_rect(Rect2(at.x, at.y - h, 2, h), Color(hot[2 - k], [0.55, 0.75, 0.9][k]))
	for f in d.flames.size():
		var p: Vector2 = Vector2(d.flames[f][0], d.flames[f][1]) + lag; var foot: float = d.flames[f][2]; var k := int(t * 9 + f * 1.7) % 4
		life.draw_rect(Rect2(p.x - 1, p.y, 3, maxf(1, foot + lag.y - p.y)), Color("b9a582")); life.draw_rect(Rect2(p.x + 1, p.y + 1, 1, maxf(1, foot - 1 + lag.y - p.y)), Color("7a6654"))
		life.draw_rect(Rect2(p.x - 1, p.y - 4 - k % 2, 3, 3 + k % 2), Color(0.5, 1.3, 1.6) if view.elara else Color(1.7, 0.85, 0.28)); life.draw_rect(Rect2(p.x, p.y - 5 - (1 if k == 2 else 0), 1, 4), Color(1.5, 1.45, 1.2))
	for b in birds:
		if b.p.y < -60: continue
		var p: Vector2 = (b.p + (Vector2.ZERO if b.near else lag)).round()
		if b.away: life.draw_texture_rect_region(CROW, Rect2(p.x - 17, p.y - 24, -34 if b.left else 34, 30), Rect2(34 * (int(t * 14 + b.seed) % 5), 0, 34, 30))
		else: _perch(p, 1 if (int(t * 0.4 + b.seed) % 3) else -1, fmod(t + b.seed, 5.0) < 0.5)

## A crow at rest: a hunched wedge of black with a cold edge, which now and then dips its beak.
func _perch(p: Vector2, way: int, peck: bool) -> void:
	var rows := [[-2, 2], [-4, 3], [-5, 3], [-5, 4], [-4, 4], [-3, 4]]
	for i in rows.size(): life.draw_rect(Rect2(p.x + (rows[i][0] if way > 0 else -rows[i][1]), p.y - 8 + i, rows[i][1] - rows[i][0], 1), Color("14121c") if i > 0 else Color("4a4d66"))
	for i in 5: life.draw_rect(Rect2(p.x - way * (4 + i) - (0 if way > 0 else 1), p.y - 5 + i, 2, 2), Color("14121c"))
	var h := p + Vector2(way * (4 if not peck else 6), -11 if not peck else -5)
	life.draw_rect(Rect2(h.x - 2, h.y, 4, 4), Color("14121c")); life.draw_rect(Rect2(h.x - 2, h.y, 4, 1), Color("4a4d66")); life.draw_rect(Rect2(h.x + (2 if way > 0 else -4), h.y + 1 + int(peck), 2, 1), Color("83786a")); life.draw_rect(Rect2(h.x + way * 0.5, h.y + 1, 1, 1), Color("d9584a"))
	life.draw_rect(Rect2(p.x - 1, p.y - 2, 1, 2), Color("2b2630")); life.draw_rect(Rect2(p.x + 1, p.y - 2, 1, 2), Color("2b2630"))

## How hard the hero, passing by, stirs something that hangs here.
func _near(p: Vector2) -> float: return push * 1.3 * maxf(0.0, 1.0 - hero.distance_to(p + Vector2(0, 20)) / 60.0)

## The last seal after Death has fallen: split from rim to rim, with something breathing on the other side.
func _broken_seal(lag: Vector2) -> void:
	var c := Vector2(330, 146) + lag; var beat := 0.7 + 0.3 * sin(t * 1.6); var hot := Color(1.9, 0.35, 0.5, 1.0) if not view.elara else Color(1.5, 0.3, 1.5, 1.0)
	for k in 7:
		var a := k * 0.92 + 0.3; var p := c; var r := 6.0
		while r < 98.0 - (k * 17) % 34:
			var turn := a + 0.32 * sin(r * 0.17 + k * 2.0) + 0.14 * sin(r * 0.43 + k); var q := (c + Vector2.from_angle(turn) * r).round(); var w := 3.0 if r < 34 else (2.0 if r < 66 else 1.0)
			life.draw_line(p, q, Color(0.02, 0.0, 0.03), w + 3); life.draw_line(p, q, Color(hot.r * beat, hot.g * beat, hot.b * beat), w); p = q; r += 6.0
	for i in 5: life.draw_circle(c, 30.0 - i * 5, Color(hot, 0.05 * beat))
