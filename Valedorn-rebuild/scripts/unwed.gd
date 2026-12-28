class_name Unwed
extends Foe
## She died on the way to the church, and has not decided which side of it to be on. She is only ever in one world:
## gold about her, and only the living can touch her or be touched; blue, and only the dead. After every flight she crosses over.

var aim := Vector2.ZERO
var from := Vector2.ZERO
func parry_due(_h: Hero) -> bool: return state == "strike" and length - clock < 0.16
func body() -> Rect2: return Rect2(pos.x - 21, pos.y - (76 if state != "strike" else 66), 42, 64 if state != "strike" else 34)
func rushing() -> bool: return state == "strike"

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	if state == "dying":
		if clock <= 0: queue_free()
		return
	var d := hero.m.pos - pos; var far := absf(d.x)
	if hero.dead and state != "idle": go("idle")
	if state in ["idle", "chase", "turn"] and far > 6: face = 1 if d.x > 0 else -1
	if push != 0: _move(push * dt, r)
	match state:
		"idle":
			if far < 260 and absf(d.y) < 130 and not hero.dead: go("chase", 0.9)
			else: pos.y = home.y + sin(t * 1.6) * 6
		"chase":
			if far > 460: go("idle"); return
			var want := clampf(hero.m.pos.y - 58 + sin(t * 1.6) * 8, 90, r.size().y - 60); pos.y = move_toward(pos.y, want, 62 * dt)
			_walk((-face if far < 104 else (face if far > 150 else 0)) * INFO.unwed.speed * dt, r)
			if clock <= 0 and far < 230: go("windup", 0.6); Game.sfx("wail", 1.0 if world == 0 else 1.2)
		"windup": if clock <= 0: from = pos; aim = (hero.m.pos + Vector2(0, 18) - pos).limit_length(260); aim += aim.normalized() * 60; face = 1 if aim.x > 0 else -1; go("strike", 0.62); Game.sfx("dash", 0.8)
		"strike":
			var u := clampf(1.0 - clock / length, 0, 1); var k := u * u * (3 - 2 * u); var to := from + aim * k
			pos = Vector2(clampf(to.x, 40, r.size().x - 40), minf(to.y, minf(_floor(r) + 2, r.size().y - 10)))
			if not hit_done and u > 0.12 and u < 0.92 and Rect2(pos.x + (0.0 if face > 0 else -38.0), pos.y - 70, 38, 40).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(from.x - hero.m.pos.x) == hero.m.face: main.parried(self)
				elif hero.harm(pos.x): main.impact(3, 5)
			if state == "strike" and clock <= 0: go("recover", 0.85)
		"recover": if clock <= 0: go("turn", 0.7)
		"turn":       # she crosses over
			if clock < 0.3 and not hit_done and world >= 0: hit_done = true; world = 1 - world; Game.sfx("swap", 1.3); main.burst(pos + Vector2(0, -44), Color(1.9, 1.4, 0.6) if world == 0 else Color(0.6, 1.5, 2.0), 20)
			pos.y = move_toward(pos.y, home.y, 50 * dt)
			if clock <= 0: go("chase", 1.1)
		"hurt", "stagger", "kneel":
			if state == "kneel": pos.y = minf(_floor(r) + 2, pos.y + 260 * dt)
			if clock <= 0: go("chase", 0.6)
func _floor(r: Room) -> float:
	var cx := floori(pos.x / 20); var cy := floori((pos.y - 30) / 20)
	while cy < r.lines and not r.solid(cx, cy) and r.top(pos.x, cy) == INF: cy += 1
	return cy * 20.0 if r.top(pos.x, cy) == INF else r.top(pos.x, cy)

func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := -1
	match state:
		"windup": a = "windup"; i = _step(a, u)
		"strike": a = "launch" if length - clock < 0.1 else "lull"; i = _step(a, (length - clock) / 0.1) if a == "launch" else _loop(a, 2.2)
		"recover": a = "recover"; i = _step(a, u)
		"turn": a = "turn"; i = _step(a, u)
		"hurt", "stagger": a = "hurt"; i = _step(a, u)
		"kneel": a = "kneel"; i = _loop(a, 0.75)
		"impaled": a = "impaled"; i = _step(a, (length - clock) / 0.27)
		"dying": a = "death"; i = _step(a, (length - clock) / 0.81)
	if i < 0: var q := _stand(0.65, "walk"); a = q[0]; i = q[1]
	_show(a, i); _light(state == "windup" and u > 0.4 and fmod(clock, 0.12) < 0.05)
	if lamp: lamp.color = Color(1, 0.75, 0.4) if world == 0 else Color(0.4, 0.85, 1.0); lamp.position = Vector2(0, -46); lamp.energy = 0.0 if state == "dying" else 0.4 + 0.08 * sin(t * 5)
