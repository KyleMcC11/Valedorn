class_name Hushed
extends Foe
## A monk who sealed his own mouth so that Death would not hear him. He kneels until something makes a noise:
## Caelen's boots, a blow, a roll. Elara can walk past. Awake, he swings a bell with no tongue.
## The bell brings up a wave along the floor to be jumped, and rouses any others who are close.

const REACH := 62.0
const HEARS := {steps = 125.0, blows = 240.0, breath = 26.0}
var low := false               # the sweep, or the bell brought down
var waves: Array = []          # {x, way, t}

func parry_due(_h: Hero) -> bool: return state == "strike" and low and length - clock < 0.08

func setup(k: String, p: Vector2, owner_main: Node) -> void: super(k, p, owner_main); state = "pray"

## How far off the noise the hero makes this moment can be heard.
func noise(hero: Hero) -> float:
	if hero.act in ["light", "heavy", "cast", "slam"] or hero.m.plunge: return HEARS.blows
	if not hero.m.elara and (hero.m.dash > 0.0 or (hero.m.grounded and absf(hero.m.vel.x) > 60.0)): return HEARS.steps
	return HEARS.breath

func rouse() -> void:
	if state == "pray": go("rise", 0.75); Game.sfx("dash", 0.45)

func hurt(n: int, from: float, strong: bool) -> void:
	var asleep := state == "pray"          # a blow he never heard coming counts double
	super(n * 2 if asleep else n, from, strong)
	if asleep and state != "dying": go("rise", 0.75)

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	if state == "dying":
		waves.clear()
		if clock <= 0: queue_free()
		return
	_roll(dt, r, hero)
	var d := hero.m.pos - pos; var far := absf(d.x)
	if hero.dead and state != "pray": go("pray")
	if state in ["idle", "chase"] and far > 4: face = 1 if d.x > 0 else -1
	if push != 0: _walk(push * dt, r)
	match state:
		"pray": if not hero.dead and absf(d.y) < 70 and far < noise(hero): rouse()
		"rise": if clock <= 0: go("chase", 0.25)
		"idle": go("chase", 0.4)
		"chase":
			if far > 440 or absf(d.y) > 180: go("pray")
			elif far > 54: _walk(face * INFO.hushed.speed * dt, r)
			if clock <= 0 and absf(d.y) < 60:
				if far < 64: low = randf() < 0.55; go("windup", 0.5 if low else 0.7)
				elif far < 190 and randf() < 0.025: low = false; go("windup", 0.7)
		"windup": if clock <= 0: go("strike", 0.32); Game.sfx("heavy", 0.75)
		"strike":
			var u := 1.0 - clock / length
			if low and u < 0.7: _walk(face * 90.0 * dt, r)
			var box := Rect2(pos.x + (-6.0 if face > 0 else 6.0 - REACH), pos.y - 46, REACH, 46) if low else Rect2(pos.x + (18.0 if face > 0 else -66.0), pos.y - 40, 48, 40)
			if not hit_done and u > 0.2 and u < 0.7 and box.intersects(hero.body()):
				hit_done = true
				if low and hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self)
				elif hero.harm(pos.x): main.impact(3, 5)
			if not low and u > 0.45 and waves.is_empty() and state == "strike":
				for way in [-1, 1]: waves.append({x = pos.x + face * 42.0 + way * 8.0, way = way, t = 0.0, y = pos.y})
				main.shake = maxf(main.shake, 5.0); Game.sfx("break", 0.5)
				for f in main.foes: if is_instance_valid(f) and f is Hushed and f != self and f.pos.distance_to(pos) < 260: f.rouse()
			if state == "strike" and clock <= 0: go("recover", 0.75 if low else 1.05)
		"recover": if clock <= 0: go("chase", 0.5)
		"hurt", "stagger", "kneel": if clock <= 0: go("chase", 0.3)
	var g := _ground(r)
	pos.y = minf(g, pos.y + 300 * dt) if pos.y < g else g

## The ripple runs both ways along the floor and dies against a wall or an edge.
func _roll(dt: float, r: Room, hero: Hero) -> void:
	for w in waves:
		w.t += dt; w.x += w.way * 175.0 * dt
		if r.solid(floori(w.x / 20), floori((w.y - 8) / 20)) or not r.deep(Vector2(w.x, w.y + 14)): w.t = 9.0
		elif hero.m.grounded and absf(hero.m.pos.x - w.x) < 13 and absf(hero.m.pos.y - w.y) < 16 and hero.harm(w.x - w.way * 8.0): main.impact(2, 4); w.t = 9.0
	waves = waves.filter(func(w): return w.t < 0.8)

func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := int(t * 6) % 8
	match state:
		"pray": a = "pray"; i = int(t * 3) % 8
		"rise": a = "rise"; i = _step(a, u)
		"chase": if absf(main.hero.m.pos.x - pos.x) > 54: a = "walk"; i = int(stride * 10) % 10
		"windup": a = "windup" if not low else "draw"; i = _step(a, u * 1.5)
		"strike": a = "slam" if not low else "sweep"; i = _step(a, u * 1.5)
		"recover": a = "lift" if not low else "after"; i = _step(a, maxf(0.0, u * 1.6 - 0.6))
		"hurt", "stagger": a = "hurt"; i = 0 if u < 0.6 else 1
		"kneel": a = "kneel"; i = int(t * 6) % 8
		"impaled": a = "impaled"; i = mini(2, int((length - clock) / 0.09))
		"dying": a = "death"; i = mini(8, int((length - clock) / 0.08))
	_show(a, i); _light(state == "windup" and u > 0.5 and fmod(clock, 0.12) < 0.05)

func _draw() -> void:
	draw_rect(Rect2(-16, -1, 32, 2), Color(0, 0, 0, 0.35))
	if state == "strike" and low: crescent(self, Vector2(0, -26), 62, 24, 1.0 - clock / length, face, false, [Color("eef3fb"), Color("93a7c9"), Color("3f4f73")])
	for w in waves:       # rings pressed up out of the floor, one behind another
		var q := Vector2(w.x, w.y) - pos; var k: float = 1.0 - w.t / 0.8
		for j in 4:
			var h := roundf((17.0 - j * 4.0) * (0.45 + 0.55 * k)); var x: float = q.x - w.way * j * 6.0
			for y in range(0, int(h), 2): draw_rect(Rect2(Vector2(x - w.way * y * y * 0.035, q.y - y - 2).round(), Vector2(3 if j == 0 else 2, 2)), Color("f2f7ff" if j == 0 else "9db4d8", (0.95 - j * 0.2) * minf(1.0, k * 2.5)))
