class_name Guard
extends Foe
## The Iron Guard. Light blows ring off his blade while he is ready for them: break his stance with a heavy
## blow, get behind him, or turn his own swing aside. An overhead cut, a rising cut and a long lunge.

const SWING := [{wait = 0.52, time = 0.3, reach = 56.0, move = 90.0}, {wait = 0.42, time = 0.28, reach = 54.0, move = 60.0}, {wait = 0.62, time = 0.3, reach = 70.0, move = 330.0}]
var chain := 0

func parry_due(h: Hero) -> bool: return state == "strike" and length - clock < 0.08 and absf(h.m.pos.x - pos.x) < 80

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	if state == "dying": if clock <= 0: queue_free()
	if state == "dying": return
	var d := hero.m.pos - pos; var far := absf(d.x)
	if hero.dead and state != "idle": go("idle")
	if state in ["idle", "chase", "block"] and far > 4 and absf(d.y) < 120: face = 1 if d.x > 0 else -1
	if push != 0: _walk(push * dt, r)
	match state:
		"idle": if far < 230 and absf(d.y) < 80 and not hero.dead: go("chase", 0.4)
		"chase":
			if far > 400 or absf(d.y) > 160: go("idle")
			elif far > 52: _walk(face * INFO.guard.speed * dt, r)
			if clock <= 0 and absf(d.y) < 50:
				if far < 58: chain = 0; _swing(0 if randf() < 0.6 else 1)
				elif far < 150 and far > 90 and randf() < 0.02: _swing(2)
				elif far < 80 and randf() < 0.03: go("block", 0.6)
		"block": if clock <= 0: _swing(0)
		"clang": if clock <= 0: _swing(1, 0.7)
		"windup": if clock <= 0: go("strike", SWING[attack].time); Game.sfx("heavy", 1.1)
		"strike":
			var s: Dictionary = SWING[attack]; var u := 1.0 - clock / length
			if u < 0.6: _walk(face * s.move * dt, r)
			if not hit_done and u > 0.12 and u < 0.7 and Rect2(pos.x + (-6.0 if face > 0 else 6.0 - s.reach), pos.y - 58, s.reach, 58).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self)
				elif hero.harm(pos.x): main.impact(3, 5)
			if state == "strike" and clock <= 0:
				if attack == 0 and chain == 0: chain = 1; _swing(1, 0.8)
				else: go("recover", 0.7)
		"recover": if clock <= 0: go("chase", 0.45)
		"hurt", "stagger", "kneel": if clock <= 0: go("chase", 0.25)
	var g := _ground(r)
	if pos.y < g: pos.y = minf(g, pos.y + 300 * dt)

func _swing(n: int, quick := 1.0) -> void: attack = n; go("windup", SWING[n].wait * quick)

func hurt(n: int, from: float, strong: bool) -> void:
	var front := signf(from - pos.x) == face
	if front and not strong and state in ["idle", "chase", "block", "clang"]:
		go("clang", 0.22); push = -face * 90.0; Game.sfx("parry", 0.8); main.play_fx("fx_hit_spark", pos + Vector2(face * 18, -36), -face); main.burst(pos + Vector2(face * 18, -36), Color(1.9, 1.5, 0.9), 7)
		return
	super(n, from, strong)
	if state != "dying" and strong and not state in ["kneel", "strike"]: go("stagger", 0.75)

func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := int(t * 7) % 12
	match state:
		"chase": if absf(main.hero.m.pos.x - pos.x) > 52: a = "walk"; i = int(stride * 4) % 4
		"block": a = "block"; i = mini(2, int(u * 8))
		"clang": a = "clang"; i = int(u * 2)
		"windup": a = ["windup", "windup2", "windup3"][attack]; i = _step(a, u * 1.3)
		"strike": a = ["strike", "strike2", "lunge"][attack]; i = _step(a, u)
		"recover": a = "recover"; i = _step(a, u)
		"hurt": a = "hurt"; i = 0 if u < 0.6 else 1
		"stagger": a = "hurt"; i = 0
		"kneel": a = "kneel"; i = 0
		"impaled": a = "impaled"; i = _step(a, u * 30)
		"dying": a = "death"; i = mini(6, int((length - clock) / 0.1))
	_show(a, i)
	var warn := state == "windup" and u > 0.45 and fmod(clock, 0.12) < 0.05
	_light(warn)

func _draw() -> void:
	draw_rect(Rect2(-15, -1, 30, 2), Color(0, 0, 0, 0.35))
	if state == "strike" and attack != 2: crescent(self, Vector2(0, -30), 50, 36, 1.0 - clock / length, face, attack == 1, [Color("f0dcc0"), Color("a8855c"), Color("4f3626")])
