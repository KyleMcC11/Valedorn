class_name Reaper
extends Foe
## A field hand who never stopped working. Slow to turn, long in the reach: one low sweep, or a leaping one.
## Swing past him, roll under him, or turn the blade aside.

const REACH := 74.0
var leap := false
var low := 0.0
func parry_due(_h: Hero) -> bool: return state == "strike" and length - clock < 0.07

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	if state == "dying":
		if clock <= 0: queue_free()
		return
	var d := hero.m.pos - pos; var far := absf(d.x)
	if hero.dead and state != "idle": go("idle")
	if state in ["idle", "chase"] and far > 4: face = 1 if d.x > 0 else -1
	if push != 0: _walk(push * dt, r)
	match state:
		"idle": if far < 250 and absf(d.y) < 90 and not hero.dead: go("chase", 0.4)
		"chase":
			if far > 430 or absf(d.y) > 170: go("idle")
			elif far > 60: _walk(face * INFO.reaper.speed * dt, r)
			if clock <= 0 and absf(d.y) < 56:
				if far < 70: leap = false; go("windup", 0.52)
				elif far > 100 and far < 170 and randf() < 0.03: leap = true; go("windup", 0.66)
		"windup": if clock <= 0: go("strike", 0.3 if not leap else 0.42); Game.sfx("heavy", 1.25); low = pos.y
		"strike":
			var u := 1.0 - clock / length
			if u < 0.75: _walk(face * (70.0 if not leap else 300.0) * dt, r)
			if not hit_done and u > 0.18 and u < 0.7 and Rect2(pos.x + (-8.0 if face > 0 else 8.0 - REACH), pos.y - 44, REACH, 44).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self)
				elif hero.harm(pos.x): main.impact(3, 5)
			if state == "strike" and clock <= 0: go("recover", 0.8)
		"recover": if clock <= 0: go("chase", 0.4)
		"hurt", "stagger", "kneel": if clock <= 0: go("chase", 0.3)
	var g := _ground(r)
	pos.y = minf(g, pos.y + 300 * dt) if pos.y < g else g

func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := int(t * 6) % 8
	match state:
		"chase": if absf(main.hero.m.pos.x - pos.x) > 60: a = "walk"; i = int(stride * 10) % 10
		"windup": a = "windup"; i = _step(a, u * 1.5)
		"strike": a = "strike"; i = _step(a, u * 1.3)
		"recover": a = "recover"; i = _step(a, u)
		"hurt", "stagger": a = "hurt"; i = 0 if u < 0.6 else 1
		"kneel": a = "kneel"; i = int(t * 6) % 8
		"impaled": a = "impaled"; i = mini(2, int((length - clock) / 0.09))
		"dying": a = "death"; i = mini(8, int((length - clock) / 0.08))
	_show(a, i); _light(state == "windup" and u > 0.5 and fmod(clock, 0.12) < 0.05)
	if state == "strike" and leap: spr.offset.y -= sin(PI * u) * 22

func _draw() -> void:
	draw_rect(Rect2(-14, -1, 28, 2), Color(0, 0, 0, 0.35))
	if state == "strike": crescent(self, Vector2(0, -24), 70, 26, 1.0 - clock / length, face, false, [Color("f6eed8"), Color("c9ad74"), Color("6b4a26")])
