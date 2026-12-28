class_name Hound
extends Foe
## A dog cut down from the gallows. It never stands still: it runs in, leaps for the throat, and circles away.
## Turn it aside in the air, or let it sail overhead and catch it as it lands.

var from := Vector2.ZERO
var to := 0.0
var low := 0.0
var away := false
func parry_due(_h: Hero) -> bool: return state == "strike" and length - clock < 0.1
func rushing() -> bool: return state == "strike"
func body() -> Rect2: return Rect2(pos.x - 27, pos.y - (42 if state != "strike" else 48), 54, 42)

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	if state == "dying":
		_settle(dt, r)
		if clock <= 0: queue_free()
		return
	var d := hero.m.pos - pos; var far := absf(d.x)
	if hero.dead and state != "idle": go("idle")
	if state in ["idle", "chase"] and far > 4 and not (state == "chase" and away): face = 1 if d.x > 0 else -1
	if push != 0: _walk(push * dt, r)
	match state:
		"idle": if far < 270 and absf(d.y) < 90 and not hero.dead: go("chase", 0.25); away = false; Game.sfx("growl")
		"chase":
			if far > 460 or absf(d.y) > 170: go("idle"); return
			if away:      # a few strides off, then round again
				face = -1 if d.x > 0 else 1; var x := pos.x; _walk(face * INFO.hound.speed * dt, r)
				if clock <= 0 or absf(pos.x - x) < 0.01 or far > 190: away = false; clock = 0.25
			else:
				if far > 96: _walk(face * INFO.hound.speed * dt, r)
				elif far < 52: _walk(-face * 60.0 * dt, r)
				if clock <= 0 and absf(d.y) < 60 and far < 128: go("windup", 0.46); Game.sfx("growl", 1.25)
		"windup":
			if clock > 0.16 and far > 4: face = 1 if d.x > 0 else -1
			if clock <= 0: from = pos; low = pos.y; to = pos.x + face * clampf(far + 34, 90, 150); go("strike", 0.5); Game.sfx("dash", 1.2)
		"strike":
			var u := clampf(1.0 - clock / length, 0, 1); var x := lerpf(from.x, to, u); _walk(x - pos.x, r); low = _under(r)
			if not hit_done and u > 0.1 and u < 0.9 and Rect2(pos.x + (-8.0 if face > 0 else -30.0), pos.y - 40 - sin(PI * u) * 26, 38, 30).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(from.x - hero.m.pos.x) == hero.m.face: main.parried(self)
				elif hero.harm(pos.x): main.impact(3, 5)
			if state == "strike" and clock <= 0: go("recover", 0.62); main.dust(pos, 6); Game.sfx("land")
		"recover": if clock <= 0: go("chase", 0.75); away = randf() < 0.65
		"hurt", "stagger", "kneel": if clock <= 0: go("chase", 0.5); away = randf() < 0.5
	_settle(dt, r)
func _under(r: Room) -> float: return _ground(r)

func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := int(t * 6) % 8
	match state:
		"chase": if away or absf(main.hero.m.pos.x - pos.x) > 96 or absf(main.hero.m.pos.x - pos.x) < 52: a = "walk"; i = int(stride * 10) % 10
		"windup": a = "windup"; i = _step(a, u * 1.4)
		"strike": a = "strike" if u < 0.78 else "bite"; i = _step(a, u * 1.7 if u < 0.78 else (u - 0.78) / 0.22)
		"recover": a = "recover"; i = _step(a, u)
		"hurt", "stagger": a = "hurt"; i = 0 if u < 0.6 else 1
		"kneel": a = "kneel"; i = int(t * 6) % 8
		"impaled": a = "impaled"; i = mini(2, int((length - clock) / 0.09))
		"dying": a = "death"; i = mini(8, int((length - clock) / 0.07))
	_show(a, i); _light(state == "windup" and u > 0.4 and fmod(clock, 0.12) < 0.05)
	if state == "strike": spr.offset.y -= roundf(sin(PI * u) * 26)
func _draw() -> void: draw_rect(Rect2(-22, -1, 44, 2), Color(0, 0, 0, 0.35))
