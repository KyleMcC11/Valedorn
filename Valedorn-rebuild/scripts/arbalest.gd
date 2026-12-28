class_name Arbalest
extends Foe
## The wall's last crossbowman. He takes aim along a red line, holds his breath, and looses. Strike the bolt out of the air
## and it goes home; get close and he has nothing but a boot. While he winds the bow again he is anyone's.

const KICK := 44.0
var aim := Vector2.RIGHT
var kick := false
func parry_due(_h: Hero) -> bool: return state == "strike" and kick and length - clock < 0.08
func _eye() -> Vector2: return pos + Vector2(face * 26, -50)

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
		"idle": if far < 330 and absf(d.y) < 150 and not hero.dead: go("chase", 0.5)
		"chase":
			if far > 520 or absf(d.y) > 220: go("idle"); return
			if far < 110 and far > 50: _walk(-face * INFO.archer.speed * dt, r)
			elif far > 270: _walk(face * INFO.archer.speed * dt, r)
			if clock <= 0:
				if far < 50 and absf(d.y) < 40: kick = true; go("windup", 0.36)
				elif _sees(r, hero): kick = false; go("windup", 0.85); Game.sfx("land", 1.5)
				else: clock = 0.3
		"windup":
			if not kick and clock > 0.28: face = 1 if d.x > 0 else -1; aim = (hero.m.pos + Vector2(0, -26) - _eye()).normalized()
			if not kick and signf(aim.x) != face: aim = Vector2(face, 0)
			if clock <= 0:
				go("strike", 0.26)
				if kick: Game.sfx("heavy", 1.4)
				else: main.shoot(_eye(), aim * 430.0, false); main.bolts[-1].quarrel = true; Game.sfx("twang"); push = -face * 60.0
		"strike":
			if kick and not hit_done and clock < length * 0.8 and Rect2(pos.x + (0.0 if face > 0 else -KICK), pos.y - 40, KICK, 34).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self)
				elif hero.harm(pos.x): main.impact(3, 5)
			if state == "strike" and clock <= 0: go("recover", 0.5 if kick else 1.35)
		"recover": if clock <= 0: go("chase", 0.45)
		"hurt", "stagger", "kneel": if clock <= 0: go("chase", 0.4)
	_settle(dt, r)

func _sees(r: Room, hero: Hero) -> bool:
	var a := _eye(); var b := hero.m.pos + Vector2(0, -26); var n := int(a.distance_to(b) / 10.0)
	for i in n: if r.deep(a.lerp(b, float(i) / n)): return false
	return true

func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := int(t * 6) % 8
	match state:
		"chase": var f := absf(main.hero.m.pos.x - pos.x); if (f < 110 and f > 50) or f > 270: a = "walk"; i = int(stride * 10) % 10
		"windup": a = "aim" if u < 0.35 or kick else "hold"; i = _step("aim", u / 0.35 if not kick else u) if a == "aim" else int(t * 8) % 4
		"strike": a = "loose"; i = _step(a, u)
		"recover": a = "load" if not kick else "idle"; i = _step(a, u) if a == "load" else i
		"hurt", "stagger": a = "hurt"; i = 0 if u < 0.6 else 1
		"kneel": a = "kneel"; i = int(t * 6) % 8
		"impaled": a = "impaled"; i = mini(2, int((length - clock) / 0.09))
		"dying": a = "death"; i = mini(8, int((length - clock) / 0.08))
	_show(a, i); _light(state == "windup" and clock < 0.28 and fmod(clock, 0.1) < 0.05)

func _draw() -> void:
	draw_rect(Rect2(-14, -1, 28, 2), Color(0, 0, 0, 0.35))
	if state == "windup" and not kick:        # the line of his aim, which stops moving a moment before he looses
		var a := _eye() - pos; var sure := clock < 0.28
		for i in 34 if sure else 22:
			var q := a + aim * (14 + i * 11.0)
			if main.room.deep(pos + q): break
			draw_rect(Rect2(q.round(), Vector2(3, 2) if sure else Vector2(2, 1)), Color(2.0, 0.35, 0.3, 0.9 if sure else 0.45))
	if state == "strike" and kick: crescent(self, Vector2(face * 4, -20), 38, 16, 1.0 - clock / length, face, true, [Color("e8dcc6"), Color("9d8262"), Color("4a3423")])
