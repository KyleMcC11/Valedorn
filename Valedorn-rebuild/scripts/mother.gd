class_name Mother
extends Foe
## Vaelith, the Mother of Mourning. She reaches with an arm too long for her, sews the ground with needles, beats the floor so that
## grief runs out along it, and takes hold of whichever of the two you are not leading. While she holds one of them she can hardly be
## hurt, and if she is left to it she feeds. Below half she lets the bundle fall, and there was never anything in it.

const REACH := 116.0
const FULL := 240
var phase := 1
var last := ""
var fresh := true
var needles: Array = []        # {x, wait, y, stuck}
var griefs: Array = []         # {x, way, t}: what runs along the floor
var since := 0.0               # since she last took hold of someone
var layer: Node2D
var floor_y := 0.0

func setup(k: String, p: Vector2, owner_main: Node) -> void:
	super(k, p, owner_main); floor_y = p.y; face = -1
	layer = Node2D.new(); layer.top_level = true; layer.z_index = 7; layer.draw.connect(_draw_loose); add_child(layer)
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; layer.material = m
	mat.set_shader_parameter("rim_color", Color(1.0, 0.5, 0.42)); lamp.color = Color(1.0, 0.62, 0.42); lamp.texture_scale = 2.8

func parry_due(h: Hero) -> bool: return state in ["claw", "back"] and length - clock < 0.1 and absf(h.m.pos.x - pos.x) < REACH
func holds() -> bool: return main.beloved != null and main.beloved.bound > 0.0

func hurt(n: int, from: float, strong: bool) -> void:
	if holds(): n = maxi(1, n / 3)
	super(n, from, strong); crowded += 1.0
	if crowded >= 5.0 and state in ["rest", "rain", "slam", "lull"]: crowded = 0.0; _choose(60.0, 0.85)
var crowded := 0.0             # blows taken close together. Too many, and she stops waiting her turn
## What she takes from the one she is holding.
func feed() -> void:
	if state == "dying": return
	hp = mini(FULL, hp + 16); main.burst(pos + Vector2(0, -80), Color(2.2, 0.5, 0.5), 30); main.say("She feeds. The thread goes slack."); Game.sfx("shrine", 0.4)
	if phase == 2: hp = mini(hp, 130)

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; since += dt; crowded = maxf(0.0, crowded - dt * 0.7); push = move_toward(push, 0, 500 * dt); _loose(dt, hero); layer.queue_redraw()
	if state == "dying":
		if clock <= 0: queue_free()
		return
	if hero.dead:
		if state != "idle": go("idle"); needles.clear(); griefs.clear()
		if main.beloved: main.beloved.release()
		return
	var d := hero.m.pos - pos; var far := absf(d.x); var quick := 1.0 if phase == 1 else 0.8
	if state in ["idle", "chase"] and far > 6: face = 1 if d.x > 0 else -1
	if push != 0: _move(push * dt, r)
	if phase == 1 and hp <= 130 and state in ["chase", "rest"]:
		phase = 2; last = "rain"; go("unveil", 2.1); Game.sfx("break", 0.4); main.shake = 8; main.say("The blanket falls open. There was never anything in it.")
		if main.beloved: main.beloved.release()
	match state:
		"idle": if main.room.sealed: go("chase", 1.2)
		"chase":
			if far > 88: _walk(face * INFO.mother.speed * (1.3 if phase == 2 else 1.0) * dt, r)
			if clock <= 0: _choose(far, quick)
		# ---- the long arm: low and forward, then up and back
		"claw_up": if clock <= 0: go("claw", 0.38); Game.sfx("heavy", 0.75)
		"claw", "back":
			var u := 1.0 - clock / length; var high := state == "back"
			if u < 0.6: _walk(face * (190.0 if not high else 70.0) * _burst(u / 0.6) * dt, r)
			if not hit_done and u > 0.18 and u < 0.62 and Rect2(pos.x + (-14.0 if face > 0 else 14.0 - REACH), pos.y - (74.0 if not high else 120.0), REACH, 74.0 if not high else 104.0).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self); return
				elif hero.harm(pos.x): main.impact(4, 6)
			if clock <= 0:
				if not high and randf() < (0.45 if phase == 1 else 0.75): go("turn_up", 0.36 * quick); face = 1 if d.x > 0 else -1
				else: go("rest", 1.0 * quick)
		"turn_up": if clock <= 0: go("back", 0.38); Game.sfx("heavy", 0.9)
		# ---- needles
		"reach":
			if clock <= 0:
				go("rain", 1.7 if phase == 1 else 2.2); Game.sfx("bolt", 0.45)
				var step := 80.0; var from := fposmod(hero.m.pos.x, step)
				for v in (2 if phase == 1 else 3):
					for i in range(-1, 9): _needle(from + i * step + (step / 2.0 if v % 2 == 1 else 0.0), 0.6 + v * 0.64)
		"rain": if clock <= 0: go("rest", 0.8 * quick)
		# ---- she takes hold of the other one
		"lull_up":
			if clock <= 0:
				go("lull", 1.3); since = 0.0
				if main.beloved: main.beloved.seize(self)
		"lull": if clock <= 0: go("chase", 0.7)
		# ---- grief along the floor, both ways
		"slam_up":
			if clock <= 0:
				go("slam", 0.8); main.shake = 8; Game.sfx("break", 0.55); main.dust(Vector2(pos.x + face * 52, floor_y), 14)
				for way in [-1, 1]: griefs.append({x = pos.x + face * 50.0, way = way, t = 0.0})
				if phase == 2:
					for way in [-1, 1]: griefs.append({x = pos.x + face * 50.0, way = way, t = -0.62})
		"slam": if clock <= 0: go("rest", (1.0 if phase == 1 else 1.2) * quick)
		"unveil": if clock <= 0: go("reach", 0.6)
		"rest": if clock <= 0: go("chase", 0.5 * quick)
		"kneel", "stagger", "hurt": if clock <= 0: go("chase", 0.3)

func _choose(far: float, quick: float) -> void:
	var bag := ["claw", "rain", "slam"]
	if far < 120: bag = ["claw", "claw", "slam", "rain"]
	elif far > 220: bag = ["rain", "slam", "slam"]
	if main.beloved != null and not holds() and since > (13.0 if phase == 1 else 10.0): bag = ["lull"]
	elif fresh: bag = ["claw" if far < 140 else "rain"]; fresh = false
	else: bag = bag.filter(func(b): return b != last)
	last = bag.pick_random()
	match last:
		"claw": go("claw_up", 0.64 * quick)
		"rain": go("reach", 0.62 * quick)
		"slam": go("slam_up", 0.72 * quick)
		"lull": go("lull_up", 0.8); Game.sfx("shrine", 0.7)

func _needle(x: float, wait: float) -> void:
	if x > 26 and x < main.room.size().x - 26: needles.append({x = x, wait = wait, y = -30.0, stuck = 0.0})

func _loose(dt: float, hero: Hero) -> void:
	for q in needles:
		if q.wait > 0: q.wait -= dt; continue
		if q.stuck > 0: q.stuck = q.stuck - dt if q.stuck > dt else -1.0
		elif q.y < floor_y:
			q.y += 1050.0 * dt
			if Rect2(q.x - 5, q.y - 50, 10, 52).intersects(hero.body()) and hero.harm(q.x + 0.1): main.impact(2, 4)
			if q.y >= floor_y:
				q.y = floor_y; q.stuck = 0.6; main.dust(Vector2(q.x, floor_y), 2)
				if randf() < 0.3: Game.sfx("parry", 1.7)
	needles = needles.filter(func(q): return q.stuck >= 0.0)
	for g in griefs:
		g.t += dt
		if g.t < 0: continue
		g.x += g.way * 215.0 * dt
		if Rect2(g.x - 9, floor_y - 26, 18, 26).intersects(hero.body()) and hero.harm(g.x - g.way * 4.0): main.impact(3, 5)
	griefs = griefs.filter(func(g): return g.x > 16 and g.x < main.room.size().x - 16)

func quiet() -> void:
	needles.clear(); griefs.clear(); layer.queue_redraw()
	if main.beloved: main.beloved.release()

var swung := false      # the second blow leaves him somewhere else than the first
func _pose_parts() -> void:
	if state != "rest": swung = state == "back"
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := -1
	match state:
		"claw_up": a = "claw_up"; i = _step(a, u)
		"claw": a = "claw"; i = _step(a, u * 1.35)
		"turn_up": a = "turn_up"; i = _step(a, u)
		"back": a = "back"; i = _step(a, u * 1.3)
		"reach": a = "reach"; i = _step(a, u)
		"rain": a = "rain"; i = _loop(a, 1.50)
		"lull_up": a = "lull_up"; i = _step(a, u)
		"lull": a = "lull"; i = _loop(a, 0.88)
		"slam_up": a = "slam_up"; i = _step(a, u)
		"slam": a = "slam"; i = _step(a, u * 3.0)
		"unveil": a = "unveil"; i = _step(a, u * 1.1)
		"rest": a = "rest3" if swung else "rest"; i = _step(a, u * 1.4)
		"hurt", "stagger": a = "hurt"; i = _step(a, u)
		"kneel": a = "kneel"; i = _loop(a, 0.75)
		"impaled": a = "impaled"; i = _step(a, (length - clock) / 0.30)
		"dying": a = "death"; i = _step(a, (length - clock) / 1.80)
	if i < 0: var q := _stand(0.6, "glide"); a = q[0]; i = q[1]
	if phase == 2: a = "set_2" if a == "set" else (a + "2" if rig.anims.has(a + "2") else a)
	_show(a, i); _light(state in ["claw_up", "turn_up", "reach", "slam_up", "lull_up"] and clock < 0.26 and fmod(clock, 0.1) < 0.05)
	if flash > 0.05: mat.set_shader_parameter("flash", 0.32)      # two of them strike her at once; a full flash would never stop
	if state == "dying": mat.set_shader_parameter("fade", clampf(1.0 - clock / 1.6, 0, 1))
	elif not state in ["kneel", "impaled", "slam"]: spr.offset.y += roundf(sin(t * 1.8) * 3.0) - 4
	lamp.position = Vector2(face * 10, -96); lamp.energy = 0.0 if state == "dying" else 0.5 + 0.06 * sin(t * 5) + (0.35 if phase == 2 else 0.0)

func _draw() -> void:
	draw_rect(Rect2(-26, -1, 52, 2), Color(0, 0, 0, 0.35)); var u := 1.0 - clock / length; var tones := [Color("fff0e2"), Color("e0504c"), Color("6a1424")]
	if state == "claw": crescent(self, Vector2(face * 2, -52), 112, 50, u, face, false, tones)
	elif state == "back": crescent(self, Vector2(face * 2, -66), 108, 80, u, face, true, tones)

func _draw_loose() -> void:
	for q in needles:
		var x := roundf(q.x); var y := roundf(q.y)
		if q.wait > 0:
			if q.wait < 0.55:       # first the thread comes down, and only then the needle
				var u: float = 1.0 - q.wait / 0.55; var w := roundf(4 + 7 * u); layer.draw_rect(Rect2(x, 0, 1, floor_y), Color(1.7, 0.35, 0.35, 0.25 + 0.6 * u)); layer.draw_rect(Rect2(x - w, floor_y - 3, w * 2 + 1, 3), Color(2.0, 0.6, 0.5, 0.5 + 0.5 * u))
			continue
		layer.draw_rect(Rect2(x, 0, 1, y - 56), Color("c93440"))
		layer.draw_rect(Rect2(x - 3, y - 60, 7, 12), Color("2a0f14")); layer.draw_rect(Rect2(x - 2, y - 59, 5, 10), Color("f5d077")); layer.draw_rect(Rect2(x, y - 57, 1, 6), Color("2a0f14"))
		layer.draw_rect(Rect2(x - 2, y - 48, 5, 38), Color("2a0f14")); layer.draw_rect(Rect2(x - 1, y - 48, 3, 40), Color("d9a342")); layer.draw_rect(Rect2(x - 1, y - 48, 1, 40), Color("fff4c4")); layer.draw_rect(Rect2(x, y - 10, 1, 10), Color("fff4c4"))
	for g in griefs:
		if g.t < 0: continue
		var c := [Color("ffe9d2"), Color("ff8a72"), Color("e0444a"), Color("921c28"), Color("4a0c18")]; RoomView.tongues(layer, Vector2(g.x, floor_y), 13.0, t * 1.4 + g.way, c); RoomView.tongues(layer, Vector2(g.x - g.way * 12.0, floor_y), 7.0, t * 1.2, c)
	if state in ["lull_up", "lull"] and main.beloved:      # threads from her hand to the one she wants
		var a := pos + Vector2(face * 58, -112); var b: Vector2 = main.beloved.pos + Vector2(0, -30); var reach := clampf(1.0 - clock / length, 0, 1) if state == "lull_up" else 1.0
		for j in 3: _line(a + Vector2(0, j * 3), a.lerp(b + Vector2((j - 1) * 6, (j - 1) * 8), reach), 14.0 + j * 9.0)

func _line(a: Vector2, b: Vector2, sag: float) -> void:
	var n := maxi(1, int(a.distance_to(b) / 2.0))
	for i in n: var u := i / float(n); layer.draw_rect(Rect2((a.lerp(b, u) + Vector2(0, sin(u * PI) * sag)).round(), Vector2(1, 2)), Color(1.7, 0.4, 0.4))
