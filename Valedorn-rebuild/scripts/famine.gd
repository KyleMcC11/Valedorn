class_name Famine
extends Foe
## The third Horseman. He reaps, he calls up black wheat, he sends out the locusts, and he opens himself and draws you in.
## Hungrier with every wound: below half he never sits long between courses.

const REACH := 122.0
var phase := 1
var last := ""
var beat := 0
var fresh := true
var loose: Array = []          # spears of wheat, locusts
var chaff: Array = []
var layer: Node2D
var sown := 0
var floor_y := 0.0

func setup(k: String, p: Vector2, owner_main: Node) -> void:
	super(k, p, owner_main); floor_y = p.y
	layer = Node2D.new(); layer.top_level = true; layer.z_index = 7; layer.draw.connect(_draw_loose); add_child(layer)
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; layer.material = m
	lamp.color = Color(1, 0.62, 0.25); lamp.texture_scale = 2.4

func parry_due(h: Hero) -> bool: return state in ["reap", "back"] and length - clock < 0.09 and absf(h.m.pos.x - pos.x) < REACH
func heart() -> Vector2: return pos + Vector2(face * 6, -74)

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	_loose(dt, r, hero)
	if state == "dying":
		if clock <= 0: queue_free()
		return
	if hero.dead:
		if state != "idle": go("idle")
		return
	var d := hero.m.pos - pos; var far := absf(d.x); var quick := 1.0 if phase == 1 else 0.78
	if state in ["idle", "chase"] and far > 6: face = 1 if d.x > 0 else -1
	if push != 0: _move(push * dt, r)
	if phase == 1 and hp <= 46 and state in ["chase", "rest"]:
		phase = 2; go("gorge", 1.3); main.shake = 8; Game.sfx("break", 0.45); main.say("There is nothing left on the table. He looks up.")
	match state:
		"idle": if far < 340: go("chase", 0.9)
		"chase":
			if far > 88: _walk(face * INFO.famine.speed * (1.3 if phase == 2 else 1.0) * dt, r)
			if clock <= 0: _choose(far, quick)
		# ---- the scythe: out, and back again
		"reap_up": if clock <= 0: go("reap", 0.36); Game.sfx("heavy", 0.6)
		"reap", "back":
			var u := 1.0 - clock / length
			if u < 0.6: _walk(face * (150.0 if state == "reap" else 60.0) * _burst(u / 0.6) * dt, r)
			var high := state == "back"
			if not hit_done and u > 0.16 and u < 0.62 and Rect2(pos.x + (-16.0 if face > 0 else 16.0 - REACH), pos.y - (46.0 if not high else 104.0), REACH, 46.0 if not high else 84.0).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self); return
				elif hero.harm(pos.x): main.impact(4, 6)
			if clock <= 0:
				if state == "reap" and (phase == 2 or randf() < 0.7): go("turn_up", 0.3 * quick); face = 1 if d.x > 0 else -1
				else: go("rest", 0.9 * quick)
		"turn_up": if clock <= 0: go("back", 0.36); Game.sfx("heavy", 0.75)
		# ---- black wheat
		"lift": if clock <= 0: go("plant", 0.3); Game.sfx("break", 0.8)
		"plant":
			if clock <= 0:
				main.shake = 7; main.dust(pos + Vector2(face * 40, 0), 14); go("sow", 1.35 if phase == 1 else 1.7)
				for way in ([face] if phase == 1 else [-1, 1]):
					for i in 9: _spear(pos.x + way * (62 + i * 38), 0.12 + i * 0.085)
				for i in 3 if phase == 2 else 2: _spear(hero.m.pos.x + (i - 1) * 90, 1.0 + i * 0.12)
		"sow": if clock <= 0: go("rest", 0.7 * quick)
		# ---- the open ribs
		"draw": if clock <= 0: go("gape", 2.0 if phase == 1 else 2.4); Game.sfx("swap", 0.45)
		"gape":
			var u := 1.0 - clock / length; var pull := 118.0 * minf(1.0, u * 5) * (1.0 if phase == 1 else 1.14)
			if d.x * face > -10 and hero.m.dash <= 0: hero.m._move_x(-signf(d.x) * pull * dt, r)
			for i in 2: chaff.append({p = heart() + Vector2(face * randf_range(120, 330), randf_range(-60, 74)), t = 1.2})
			if not hit_done and far < 52 and hero.m.pos.y > pos.y - 90 and hero.harm(pos.x, 2 if phase == 2 else 1):
				hit_done = true; hp = mini(INFO.famine.hp, hp + 5); main.impact(5, 7); main.burst(heart(), Color(2.2, 1.3, 0.4), 22); go("rest", 0.5)
			elif clock <= 0: go("choke", 1.5); main.shake = 4
		"choke": if clock <= 0: go("chase", 0.4)
		# ---- locusts
		"call":
			if clock <= 0:
				go("swarm", 1.5); Game.sfx("shrine", 0.4)
				for i in 2 if phase == 1 else 3: loose.append({k = "swarm", p = Vector2((-30.0 if hero.m.pos.x > pos.x else r.size().x + 30.0) if i % 2 == 0 else (r.size().x + 30.0 if hero.m.pos.x > pos.x else -30.0), floor_y - (16.0 if i % 2 == 0 else 66.0)), v = 0.0, way = (1.0 if hero.m.pos.x > pos.x else -1.0) * (1.0 if i % 2 == 0 else -1.0), t = 6.0, wait = 0.3 + i * 0.75, a = randf() * 9})
		"swarm": if clock <= 0: go("rest", 0.5 * quick)
		"gorge": if clock <= 0: last = "gape"; go("draw", 0.5)
		"rest": if clock <= 0: go("chase", 0.55 * quick)
		"kneel", "stagger", "hurt": if clock <= 0: go("chase", 0.3)

func _choose(far: float, quick: float) -> void:
	var bag := ["reap", "sow", "gape", "swarm"]
	if far < 120: bag = ["reap", "reap", "sow", "gape"]
	elif far > 230: bag = ["sow", "gape", "swarm"]
	if fresh: bag = ["reap" if far < 140 else "sow"]; fresh = false
	bag = bag.filter(func(b): return b != last)
	last = bag.pick_random()
	match last:
		"reap": go("reap_up", 0.62 * quick)
		"sow": go("lift", 0.6 * quick)
		"gape": go("draw", 0.6 * quick)
		"swarm": go("call", 0.7 * quick)

func _spear(x: float, wait: float) -> void:
	if x > 30 and x < main.room.size().x - 30: loose.append({k = "spear", p = Vector2(x, floor_y), wait = wait + 0.4, t = 0.75, a = randf() * 5, warn = 0.4})

func _loose(dt: float, r: Room, hero: Hero) -> void:
	var who := hero.body()
	for f in loose:
		f.a += dt
		if f.wait > 0:
			f.wait -= dt
			if f.wait <= 0 and f.k == "spear": Game.sfx("slash", 0.6); main.dust(f.p, 4)
			continue
		f.t -= dt
		if f.k == "spear":
			if f.t > 0.3 and Rect2(f.p.x - 9, f.p.y - 62, 18, 62).intersects(who) and hero.harm(f.p.x + 0.1): main.impact(3, 4)
		else:
			f.p.x += f.way * 235.0 * dt; f.p.y += sin(f.a * 5.0) * 14.0 * dt
			if (f.p.x < -60 or f.p.x > r.size().x + 60) and f.t < 5.0: f.t = 0
			if Rect2(f.p.x - 22, f.p.y - 9, 44, 18).intersects(who):
				if hero.harm(f.p.x - f.way * 20): main.impact(2, 3)
			if main._swinging() and hero.reach().has_point(f.p): f.t = 0; main.burst(f.p, Color(0.9, 0.7, 0.3), 16); Game.sfx("hit", 1.5)
	loose = loose.filter(func(f): return f.t > 0)
	for c in chaff: c.t -= dt; c.p = c.p.move_toward(heart(), (150 + (1.2 - c.t) * 330) * dt)
	chaff = chaff.filter(func(c): return c.t > 0 and c.p.distance_to(heart()) > 8)
	layer.queue_redraw()

func quiet() -> void: loose.clear(); chaff.clear(); layer.queue_redraw()

var swung := false      # the second blow leaves him somewhere else than the first
func _pose_parts() -> void:
	if state != "rest": swung = state == "back"
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := -1
	match state:
		"reap_up": a = "reap_up"; i = _step(a, u)
		"reap": a = "reap"; i = _step(a, u * 1.35)
		"turn_up": a = "turn_up"; i = _step(a, u)
		"back": a = "back"; i = _step(a, u * 1.3)
		"lift", "call": a = "lift"; i = _step(a, u)
		"swarm": a = "lift"; i = _step(a, 0.99)
		"plant": a = "plant"; i = _step(a, u)
		"sow": a = "plant"; i = _step(a, 0.99)
		"draw": a = "draw"; i = _step(a, u)
		"gape", "gorge": a = "gape"; i = _loop(a, 1.83)
		"choke": a = "kneel"; i = _loop(a, 1.50)
		"rest": a = "rest3" if swung else "rest"; i = _step(a, u * 1.4)
		"hurt", "stagger": a = "hurt"; i = _step(a, u)
		"kneel": a = "kneel"; i = _loop(a, 0.75)
		"impaled": a = "impaled"; i = _step(a, (length - clock) / 0.30)
		"dying": a = "death"; i = _step(a, (length - clock) / 1.17)
	if i < 0: var q := _stand(0.6, "walk"); a = q[0]; i = q[1]
	_show(a, i); _light(state in ["reap_up", "lift", "draw", "call", "turn_up"] and clock < 0.24 and fmod(clock, 0.1) < 0.05)
	lamp.position = heart() - pos; lamp.energy = 0.0 if state == "dying" else (1.1 if state in ["gape", "gorge"] else 0.3 + 0.05 * sin(t * 8)) + (0.2 if phase == 2 else 0.0)

func _draw() -> void:
	draw_rect(Rect2(-26, -1, 52, 2), Color(0, 0, 0, 0.35))
	var u := 1.0 - clock / length
	if state == "reap": crescent(self, Vector2(face * 6, -34), 116, 38, u, face, false, [Color("fff6d8"), Color("d9ae5c"), Color("6d4420")])
	elif state == "back": crescent(self, Vector2(face * 4, -58), 112, 72, u, face, true, [Color("fff6d8"), Color("d9ae5c"), Color("6d4420")])

func _draw_loose() -> void:
	for c in chaff: layer.draw_rect(Rect2(c.p.round(), Vector2(3, 1)), Color("f2cf7a") if c.t < 0.7 else Color("b98a3f"))
	for f in loose:
		if f.k == "spear":
			if f.wait > 0:
				if f.wait < f.warn and fmod(f.a, 0.14) < 0.09: layer.draw_rect(Rect2(f.p.x - 10, f.p.y - 2, 20, 2), Color("e8b04a")); layer.draw_rect(Rect2(f.p.x - 4, f.p.y - 7, 1, 5), Color("e8b04a")); layer.draw_rect(Rect2(f.p.x + 3, f.p.y - 9, 1, 7), Color("e8b04a"))
				continue
			var h := 66.0 * minf(1.0, (0.75 - f.t) * 14) * minf(1.0, f.t * 5)
			for i in 5:   # five black stalks with burning beards
				var x: float = f.p.x - 9 + i * 4.5; var tall: float = h * [0.62, 0.9, 1.0, 0.82, 0.55][i]; var lean := (i - 2) * 0.09
				for j in range(0, int(tall), 4): layer.draw_rect(Rect2(roundf(x + lean * j), roundf(f.p.y - j - 4), 2, 4), Color("0d0709") if i % 2 else Color("24130f"))
				for j in 5: layer.draw_rect(Rect2(roundf(x + lean * tall + (j % 2) * 2 - 1), roundf(f.p.y - tall - j * 3), 3, 3), [Color("ffe49a"), Color("ff9d2e"), Color("e8741a"), Color("b8420c"), Color("7a2408")][j])
		elif f.wait <= 0:
			for i in 46:
				var a: float = f.a * 9.0 + i * 2.4; var q: Vector2 = f.p + Vector2(sin(a * 0.7 + i) * 27 - f.way * (i % 7) * 4, cos(a + i * 1.7) * 10)
				layer.draw_rect(Rect2(q.round(), Vector2(3, 1)), Color("1a0f0a")); layer.draw_rect(Rect2((q + Vector2(1, -1 - int(a) % 2)).round(), Vector2(2, 1)), Color("a8803c") if i % 3 else Color("e2b85e"))
