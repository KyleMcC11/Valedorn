class_name General
extends Foe
## War, or what is left of him. A soldier's drill: three cuts, a leap, a charge. And what no soldier does:
## he throws his own burning head, and calls down the swords of his dead.

const HELM := preload("res://art/helm.png")
const SWORD := preload("res://art/greatsword.png")
const CUT := [{time = 0.34, reach = 88.0, move = 130.0}, {time = 0.34, reach = 92.0, move = 110.0}, {time = 0.42, reach = 90.0, move = 60.0}]
var phase := 1
var last := ""
var move := ""                 # cuts, leap, charge, head, swords
var beat := 0
var from := Vector2.ZERO
var aim_x := 0.0
var floor_y := 0.0
var loose: Array = []          # his head, the fire on the floor, the falling swords
var layer: Node2D
var fresh := true
var wall := false

func setup(k: String, p: Vector2, owner_main: Node) -> void:
	super(k, p, owner_main)
	layer = Node2D.new(); layer.top_level = true; layer.z_index = 7; layer.draw.connect(_draw_loose)
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; layer.material = m; add_child(layer); floor_y = p.y

func neck() -> Vector2:
	var q: Array = rig.points[spr.frame]; var f: Array = rig.foot
	return pos + Vector2((q[0] - f[0]) * -face, q[1] - f[1])

func headless() -> bool: return loose.any(func(f): return f.k == "helm")
func parry_due(h: Hero) -> bool: return state == "cut" and length - clock < 0.1 and absf(h.m.pos.x - pos.x) < 96

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	_loose(dt, r, hero)
	if state == "dying":
		pos.y = move_toward(pos.y, floor_y, 400 * dt)
		if clock <= 0: queue_free()
		return
	if hero.dead:
		if state != "idle": go("idle"); pos.y = floor_y
		return
	var d := hero.m.pos - pos; var far := absf(d.x)
	if state in ["idle", "chase"] and far > 4: face = 1 if d.x > 0 else -1
	if push != 0: _walk(push * dt, r)
	if phase == 1 and hp <= 34 and state in ["chase", "recover"]:
		phase = 2; go("roar", 1.2); main.shake = 9; Game.sfx("break", 0.5); main.say("The fire at his throat climbs higher.")
		for s in [-1, 1]: _wave(s)
	match state:
		"idle": if far < 320: go("chase", 0.8)
		"chase":
			if far > 70: _walk(face * INFO.general.speed * (1.35 if phase == 2 else 1.0) * dt, r)
			if clock <= 0: _choose(far)
		# ---- three cuts, the last driven into the floor
		"ready":
			if far > 60: _walk(face * 60 * dt, r)
			if clock <= 0: _cut()
		"cut":
			var c: Dictionary = CUT[beat]; var u := 1.0 - clock / length
			if u < 0.5: _walk(face * c.move * dt, r)
			if not hit_done and u > 0.16 and u < 0.62 and Rect2(pos.x + (-10.0 if face > 0 else 10.0 - c.reach), pos.y - 74, c.reach, 74).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self); return
				elif hero.harm(pos.x): main.impact(4, 6)
			if beat == 2 and u > 0.3 and not wall: wall = true; main.shake = 6; Game.sfx("break", 1.0); _wave(face); if phase == 2: _wave(-face)
			if clock <= 0:
				beat += 1
				if beat < 3: go("between", (0.2 if phase == 1 else 0.13) + (0.16 if beat == 2 else 0.0)); face = 1 if d.x > 0 else -1
				else: go("recover", 1.2 if phase == 1 else 0.85)
		"between": if clock <= 0: _cut()
		# ---- the leap
		"crouch": if clock <= 0: from = pos; aim_x = clampf(hero.m.pos.x + hero.m.vel.x * 0.25, 44, r.size().x - 44); go("leap", 0.78); Game.sfx("dash", 0.6); main.dust(pos, 12)
		"leap":
			var u := clampf(1.0 - clock / length, 0, 1); pos = Vector2(lerpf(from.x, aim_x, u), floor_y - sin(PI * u) * 128)
			if clock <= 0:
				pos.y = floor_y; go("slam", 0.5); main.shake = 10; Game.sfx("break", 0.8); main.play_fx("fx_heavy_landing", pos, 1); main.dust(pos, 20); _wave(1); _wave(-1)
				if absf(hero.m.pos.x - pos.x) < 40 and hero.m.pos.y > floor_y - 40 and hero.harm(pos.x): main.impact(4, 6)
		"slam":
			if clock <= 0:
				if phase == 2 and beat == 0 and move == "leap": beat = 1; go("crouch", 0.28)
				else: go("recover", 0.95)
		# ---- the charge: let him find the wall
		"brace": if clock <= 0: go("charge", 1.5); Game.sfx("heavy", 0.6)
		"charge":
			var x0 := pos.x; _walk(face * (330.0 if phase == 1 else 390.0) * dt, r)
			if randf() < 0.6: main.dust(pos - Vector2(face * 20, 0), 1)
			if not hit_done and Rect2(pos.x - 30 + face * 18, pos.y - 56, 60, 56).intersects(hero.body()) and hero.harm(pos.x): hit_done = true; main.impact(4, 7)
			if absf(pos.x - x0) < 0.5: go("daze", 1.5); main.shake = 10; Game.sfx("break", 0.7); main.dust(pos + Vector2(face * 16, -30), 18); push = -face * 60.0
			elif clock <= 0 or (d.x * face < -170): go("recover", 0.5)
		"daze": if clock <= 0: go("chase", 0.4)
		# ---- his head
		"offer":
			if clock <= 0:
				go("throw", 0.4); Game.sfx("slash", 0.6); loose.append({k = "helm", p = neck() + Vector2(face * 14, 4), low = hero.m.pos.y - 24, v = Vector2(face * 400, (hero.m.pos.y - 28 - neck().y) * 400.0 / maxf(far, 70)), t = 4.0, back = false, a = 0.0})
		"throw": if clock <= 0: go("await", 2.4)
		"await": if not headless() or clock <= 0: go("recover", 0.35)
		# ---- the swords of his dead
		"call":
			if clock <= 0:
				go("rain", 1.1); Game.sfx("shrine", 0.5); var n := 5 if phase == 1 else 8
				for i in n: loose.append({k = "sword", p = Vector2(clampf(hero.m.pos.x + (i - (n - 1) / 2.0) * 66 + randf_range(-10, 10), 36, r.size().x - 36), 30.0), v = Vector2.ZERO, t = 3.0, wait = 0.55 + absf(i - (n - 1) / 2.0) * 0.13, a = 0.0})
		"rain": if clock <= 0: go("recover", 0.4)
		"roar": if clock <= 0: move = "leap"; last = move; beat = 0; go("crouch", 0.4)
		"recover": if clock <= 0: go("chase", 0.6 if phase == 1 else 0.3)
		"kneel", "stagger", "hurt":
			pos.y = move_toward(pos.y, floor_y, 400 * dt)
			if clock <= 0: go("chase", 0.3)

func _cut() -> void: wall = false; go("cut", CUT[beat].time); Game.sfx("heavy", 0.7 + beat * 0.1)

func _choose(far: float) -> void:
	var bag := ["cuts", "leap", "charge", "head", "swords"]
	if far < 100: bag = ["cuts", "cuts", "cuts", "leap", "swords"]
	elif far > 220: bag = ["charge", "head", "swords", "leap"]
	if fresh: bag = ["cuts"]; fresh = false
	bag = bag.filter(func(b): return b != last)
	move = bag.pick_random(); last = move; beat = 0; var quick := 1.0 if phase == 1 else 0.8
	match move:
		"cuts": go("ready", 0.6 * quick)
		"leap": go("crouch", 0.5 * quick)
		"charge": go("brace", 0.75 * quick)
		"head": go("offer", 0.65 * quick)
		"swords": go("call", 0.7 * quick)

func _wave(way: int) -> void: loose.append({k = "wave", p = Vector2(pos.x + way * 40, floor_y), v = Vector2(way * 215, 0), t = 1.5, a = randf() * 5})

func _loose(dt: float, r: Room, hero: Hero) -> void:
	var who := hero.body()
	for f in loose:
		f.t -= dt; f.a += dt
		match f.k:
			"helm":
				if f.back: f.v = (pos + Vector2(0, -60) - f.p).normalized() * 520
				else:
					f.v = f.v.lerp((neck() - f.p).normalized() * 430, 1.0 - exp(-(1.5 if f.a > 0.45 else 0.0) * dt)); f.v.y = 0.0 if f.a < 0.45 and f.p.y >= f.low else f.v.y
				f.p += f.v * dt; f.p.x = clampf(f.p.x, 26, r.size().x - 26); f.p.y = minf(f.p.y, floor_y - 10)
				if not f.back and main._swinging() and hero.reach().grow(5).has_point(f.p):
					f.back = true; f.t = 2.0; main.burst(f.p, Color(1.9, 1.2, 0.5), 18); Game.sfx("parry", 1.1); main.impact(6, 5)
				elif not f.back and Rect2(f.p - Vector2(9, 9), Vector2(18, 18)).intersects(who) and hero.harm(f.p.x - f.v.x): main.impact(3, 5)
				if f.p.distance_to(neck()) < 26 and f.a > 0.5 or f.back and f.p.distance_to(pos + Vector2(0, -60)) < 30:
					f.t = 0
					if f.back and state != "dying": super.hurt(6, f.p.x - f.v.x, true); if state != "dying": go("daze", 1.6); main.shake = 8
			"wave":
				f.p.x += f.v.x * dt
				if f.p.x < 26 or f.p.x > r.size().x - 26: f.t = 0
				if Rect2(f.p.x - 8, f.p.y - 24, 16, 24).intersects(who) and hero.harm(f.p.x): main.impact(2, 3)
			"sword":
				f.wait -= dt
				if f.wait <= 0 and f.p.y < floor_y - 4:
					f.p.y = minf(floor_y - 4, f.p.y + 1050 * dt)
					if Rect2(f.p.x - 8, f.p.y - 130, 16, 130).intersects(who) and hero.harm(f.p.x): main.impact(3, 5)
					if f.p.y >= floor_y - 4: f.t = 0.7; main.shake = maxf(main.shake, 4); Game.sfx("hit", 0.7); main.dust(Vector2(f.p.x, floor_y), 6)
	loose = loose.filter(func(f): return f.t > 0)
	layer.queue_redraw()

func quiet() -> void:
	for f in loose: main.burst(f.p, Color(1.8, 0.8, 0.3), 8)
	loose.clear(); layer.queue_redraw()

func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := int(t * 7) % 12
	match state:
		"chase":
			if absf(main.hero.m.pos.x - pos.x) > 70: a = "walk"; i = int(stride * 4) % 4
			elif phase == 2: a = "weary"; i = int(t * 8) % 10
		"ready": a = "ready"; i = _step(a, u * 1.25)
		"cut": a = ["cut1", "cut2", "cut3"][beat]; i = _step(a, minf(0.99, u * 1.5 + (0.12 if beat < 2 else 0.2)))
		"between": a = ["cut2", "cut2", "cut3"][beat]; i = 0 if beat < 2 else mini(1, int(u * 3))
		"crouch": a = "crouch"; i = _step(a, u * 1.6)
		"leap": a = "rise" if u < 0.45 else "fall"; i = _step(a, u / 0.45 if u < 0.45 else (u - 0.45) / 0.55)
		"slam": a = "slam"; i = _step(a, maxf(0, u - 0.3))
		"brace": a = "brace"; i = _step(a, u)
		"charge": a = "run"; i = int(t * 17) % 8
		"daze": a = "wall" if u < 0.25 else "weary"; i = _step("wall", u * 4) if u < 0.25 else int(t * 8) % 10
		"offer": a = "throw_up"; i = _step(a, u)
		"throw": a = "throw"; i = _step(a, u * 1.6)
		"await": a = "weary"; i = int(t * 7) % 10
		"call", "rain", "roar": a = "call"; i = 0 if u < 0.3 and state == "call" else 1
		"hurt", "stagger": a = "hurt"; i = 0
		"kneel": a = "kneel"; i = 0
		"impaled": a = "impaled"; i = _step(a, u * 30)
		"dying": a = "death"; i = mini(7, int((length - clock) / 0.12))
	_show(a, i)
	_light(state in ["ready", "brace", "crouch", "offer", "call"] and clock < 0.22 and fmod(clock, 0.1) < 0.05)
	if lamp: lamp.position = neck() - pos; lamp.color = Color(1, 0.55, 0.25); lamp.energy = 0.0 if state == "dying" else 0.55 + 0.1 * sin(t * 11) + (0.3 if phase == 2 else 0.0)

func _draw() -> void: draw_rect(Rect2(-22, -1 + floor_y - pos.y, 44, 2), Color(0, 0, 0, 0.35))

# ---- drawing, all in flat tones

func _draw_loose() -> void:
	var hot: Array = RoomView.HOT
	if state != "dying" or clock > length - 0.8: RoomView.tongues(layer, neck() + Vector2(0, 3), (6.0 if phase == 1 else 9.0) * (0.55 if headless() else 1.0), t, hot)
	if state == "offer": layer.draw_texture(HELM, (neck() + Vector2(-11, -26 - 10 * (1.0 - clock / length))).round())
	if state == "cut":
		var big := beat == 2; crescent(layer, pos + Vector2(face * 6, -42), 82, 40 if beat == 0 else (56 if beat == 1 else 66), 1.0 - clock / length, face, beat == 1, [hot[0], hot[1] if not big else hot[1], hot[2] if phase == 1 else hot[3]])
	if state == "brace" and fmod(t, 0.2) < 0.12:
		for i in 5: layer.draw_rect(Rect2(pos.x + face * (50 + i * 22), floor_y - 4, 10, 2), hot[2])
	for f in loose:
		match f.k:
			"wave": RoomView.tongues(layer, f.p + Vector2(0, 1), 13.0 * minf(1.0, f.t * 3), f.a, hot); RoomView.tongues(layer, f.p + Vector2(-signf(f.v.x) * 15, 1), 7.0 * minf(1.0, f.t * 3), f.a + 2, hot)
			"helm":
				for i in 5: RoomView.tongues(layer, f.p - f.v.normalized() * (5 + i * 6) + Vector2(0, 7), 8.0 - i * 1.4, f.a + i, hot)
				layer.draw_set_transform(f.p.round(), snappedf(f.a * 13 * signf(f.v.x), PI / 4)); layer.draw_texture(HELM, Vector2(-11, -10)); layer.draw_set_transform(Vector2.ZERO)
			"sword":
				if f.wait > 0:
					if fmod(f.a, 0.16) < 0.1: layer.draw_rect(Rect2(f.p.x - 10, floor_y - 2, 20, 2), hot[1]); layer.draw_rect(Rect2(f.p.x - 1, floor_y - 16, 2, 12), hot[2])
				else:
					var fade := clampf(f.t / 0.2, 0, 1) if f.p.y >= floor_y - 4 else 1.0; var h := 150.0 * fade; layer.draw_texture_rect_region(SWORD, Rect2(f.p.x - 20, floor_y - h if fade < 1 else f.p.y - 142, 40, h if fade < 1 else 146), Rect2(0, 0, 40, h if fade < 1 else 146))
