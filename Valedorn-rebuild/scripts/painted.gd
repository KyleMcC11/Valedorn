class_name Painted
extends Node2D
## A room painted whole instead of built from repeated stone: a wall behind, the stone you stand on,
## something close to the eye, and small things that move. Pictures: art/room_<name>_back, _front, _near.

## Per room. shafts: top-left, top-right, how far it falls (x, y). flames sit on painted ledges. crows perch until someone comes near.
const DRESS := {"old_steps": {
	shafts = [[Vector2(196, 74), Vector2(300, 60), Vector2(-20, 330)], [Vector2(318, 66), Vector2(388, 104), Vector2(-60, 390)], [Vector2(490, 90), Vector2(566, 90), Vector2(-70, 210)], [Vector2(486, 424), Vector2(574, 424), Vector2(-52, 232)],
		[Vector2(192, 372), Vector2(210, 372), Vector2(24, 110)], [Vector2(337, 432), Vector2(355, 432), Vector2(-26, 120)], [Vector2(192, 612), Vector2(210, 612), Vector2(24, 110)], [Vector2(337, 672), Vector2(355, 672), Vector2(-26, 120)], [Vector2(192, 852), Vector2(210, 852), Vector2(24, 110)]],
	lamps = [[Vector2(290, 190), 190, 0.7, "sky"], [Vector2(531, 170), 130, 0.6, "sky"], [Vector2(531, 454), 210, 2.0, "rose"], [Vector2(200, 384), 74, 1.1, "sky"], [Vector2(345, 444), 74, 1.1, "sky"], [Vector2(200, 624), 74, 1.2, "sky"], [Vector2(345, 684), 74, 1.2, "sky"], [Vector2(200, 864), 74, 1.2, "sky"], [Vector2(192, 992), 110, 1.5, "fire"], [Vector2(350, 1000), 90, 1.3, "fire"]],
	flames = [Vector2(172, 1014), Vector2(181, 1011), Vector2(205, 1015), Vector2(336, 1013), Vector2(363, 1011), Vector2(369, 1015)],
	crows = [Vector2(262, 199), Vector2(226, 260), Vector2(566, 260), Vector2(462, 542), Vector2(604, 542)],
	ropes = [[Vector2(376, 0), 214.0, true], [Vector2(602, 376), 92.0, false], [Vector2(478, 376), 30.0, false], [Vector2(148, 40), 112.0, false], [Vector2(428, 950), 34.0, false]],
	cloths = [[Vector2(453, 372), 96, 0], [Vector2(612, 372), 70, 1], [Vector2(172, 316), 40, 1], [Vector2(362, 616), 44, 0], [Vector2(176, 796), 46, 1]],
	drips = [[Vector2(490, 376), 660.0], [Vector2(584, 376), 660.0], [Vector2(330, 990), 1020.0]]}}
const LAG := 0.04                 # the far wall slides this much behind the stone in front of it
const RUSH := 0.35                # and what is near slides this much ahead
const CROW := preload("res://art/crow.png")
var view: RoomView
var d: Dictionary
var back: Sprite2D
var front: Sprite2D
var near: Sprite2D
var air: Node2D
var life: Node2D
var mats: Array[ShaderMaterial] = []
var motes: Array = []
var birds: Array = []
var lamps: Array = []
var hero := Vector2.ZERO
var last := Vector2.ZERO
var push := 0.0
var cam := Vector2.ZERO
var t := 0.0

static func key(r: Room) -> String: return r.name.to_lower().replace(" ", "_")
static func has(r: Room) -> bool: return DRESS.has(key(r))

func setup(v: RoomView) -> void:
	view = v; var k := key(v.room); d = DRESS[k]
	back = _plate("room_%s_back" % k, -6, 0.62); front = _plate("room_%s_front" % k, 0, 0.3); near = _plate("room_%s_near" % k, 14, 0.85)
	near.material.set_shader_parameter("front", true)
	air = Node2D.new(); air.z_index = -3; air.draw.connect(_draw_air); back.add_child(air); air.z_as_relative = false
	var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; air.material = m
	life = Node2D.new(); life.z_index = 1; life.draw.connect(_draw_life); add_child(life)
	for l in d.lamps:
		var p: PointLight2D = v.lamp(l[0], Color.WHITE, l[1], l[2], false); lamps.append([p, l[3], l[0]])
	for i in 54: motes.append(Vector3(randf() * 640, randf() * 380, randf() * TAU))
	for c in d.crows: birds.append({p = c, v = Vector2.ZERO, away = false, seed = randf() * 9.0, left = randf() < 0.5})

func _plate(pic: String, z: int, ghost: float) -> Sprite2D:
	var s := Sprite2D.new(); s.centered = false; s.texture = RoomView.art(pic); s.z_index = z
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/layer.gdshader"); m.set_shader_parameter("depth", 0.0); m.set_shader_parameter("ghost", ghost); s.material = m
	mats.append(m); add_child(s); return s

func realm(k: String, v) -> void:
	for m in mats: m.set_shader_parameter(k, v)

func follow(c: Vector2, h: Vector2) -> void:
	cam = c; push = lerpf(push, clampf((h.x - last.x) * 2.0, -9, 9), 0.12); last = h; hero = h
	back.position = Vector2(0, roundf((c.y - (view.room.size().y - 360.0)) * LAG)); near.position = Vector2(0, roundf(-c.y * RUSH))
	near.visible = Game.fx[6]; near.material.set_shader_parameter("hero", h)

func _process(dt: float) -> void:
	t += dt
	for l in lamps:
		l[0].position = l[2] + back.position
		l[0].color = (Color(0.45, 0.8, 0.95) if view.elara else {sky = Color(1, 0.62, 0.42), rose = Color(1, 0.4, 0.3), fire = Color(1, 0.62, 0.3)}[l[1]])
	for i in motes.size():
		var m: Vector3 = motes[i]
		m.x += (sin(t * 0.5 + m.z) * 7.0 - 3.0) * dt; m.y += ((4.0 + 3.0 * sin(m.z)) * (-1.6 if view.elara else 1.0)) * dt; motes[i] = Vector3(fposmod(m.x, 640), fposmod(m.y, 380), m.z)
	for b in birds:
		if not b.away and hero.distance_to(b.p + back.position) < 74: b.away = true; b.v = Vector2(signf(b.p.x - hero.x + 0.1) * randf_range(60, 100), -randf_range(70, 110)); b.left = b.v.x < 0
		if b.away: b.p += b.v * dt; b.v.y -= 40 * dt
	air.queue_redraw(); life.queue_redraw()

## Light falling through the windows, in flat steps, and the dust that shows it.
func _draw_air() -> void:
	var c := Color(0.42, 0.75, 0.9) if view.elara else Color(1.0, 0.6, 0.38); var n := 7
	for i in d.shafts.size():
		var s: Array = d.shafts[i]; var breath := 0.115 + 0.02 * sin(t * 0.5 + i * 1.7)
		for q in 2:   # a broad beam and a brighter heart
			var a: Vector2 = s[0].lerp(s[1], 0.24 * q); var b: Vector2 = s[1].lerp(s[0], 0.24 * q)
			for j in n:
				var u := float(j) / n; var w := float(j + 1) / n
				air.draw_colored_polygon(PackedVector2Array([a + s[2] * u, b + s[2] * u, b + s[2] * w, a + s[2] * w]), Color(c, breath * (1.0 - u)))
	for m in motes:
		var p := Vector2(m.x, m.y + cam.y) - back.position; var k := 0.12
		for s in d.shafts:
			var u: float = (p.y - s[0].y) / s[2].y
			if u > 0 and u < 1 and p.x > s[0].x + s[2].x * u and p.x < s[1].x + s[2].x * u: k = 0.62 * (1.0 - u * 0.6); break
		air.draw_rect(Rect2(p.round(), Vector2.ONE), Color(c.lightened(0.4), k * (0.6 + 0.4 * sin(t * 1.3 + m.z * 3.0))))

func _draw_life() -> void:
	var lag := back.position
	for c in d.cloths:       # torn strips of pall: dark weave, one lit fold, hems in ribbons
		var hem: Array = [Color("2c0f1a"), Color("5c1a26"), Color("8d2c30")] if not view.elara else [Color("0f1c2b"), Color("1e3b50"), Color("376478")]
		for x in 15:
			var tall: float = c[1] * (0.62 + 0.38 * absf(sin(x * 1.9 + c[0].x))); var y := 0.0
			while y < tall:
				var u: float = y / c[1]; var sway := sin(t * 1.2 + c[0].x + u * 3.0) * 5.0 * u * u + _near(c[0] + Vector2(7, y)) * u
				var fold := sin(x * 0.9 + u * 2.0 + sin(t * 1.2 + c[0].x + u * 3.0) * 0.7)
				life.draw_rect(Rect2((c[0] + Vector2(x - 7 + sway, y)).round(), Vector2(1, 4)), hem[0 if fold < -0.2 else (1 if fold < 0.75 else 2)]); y += 4
	for r in d.ropes:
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
	for i in d.drips.size():
		var q: Array = d.drips[i]; var u := fmod(t * 0.55 + i * 0.37, 1.7)
		if u < 1: var y: float = q[0].y + (q[1] - q[0].y) * u * u; life.draw_rect(Rect2(q[0].x, y - 4, 1, 4), Color(0.6, 0.72, 0.85, 0.55))
		elif u < 1.2:
			var w := (u - 1.0) * 26.0; for s in [-1, 1]: life.draw_rect(Rect2(roundf(q[0].x + w * s), q[1] - 2 - roundf(sin((u - 1.0) * 15.7) * 4), 1, 1), Color(0.7, 0.8, 0.9, 0.7))
	for f in d.flames.size():
		var p: Vector2 = d.flames[f] + lag; var k := int(t * 9 + f * 1.7) % 4
		life.draw_rect(Rect2(p.x - 1, p.y, 3, 1020 + lag.y - p.y), Color("b9a582")); life.draw_rect(Rect2(p.x + 1, p.y + 1, 1, 1019 + lag.y - p.y), Color("7a6654"))
		life.draw_rect(Rect2(p.x - 1, p.y - 4 - k % 2, 3, 3 + k % 2), Color(0.5, 1.3, 1.6) if view.elara else Color(1.7, 0.85, 0.28)); life.draw_rect(Rect2(p.x, p.y - 5 - (1 if k == 2 else 0), 1, 4), Color(1.5, 1.45, 1.2))
	for b in birds:
		if b.p.y < -60: continue
		var p: Vector2 = (b.p + (lag if b != birds[0] else Vector2.ZERO)).round()   # the first sits on the near stone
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
