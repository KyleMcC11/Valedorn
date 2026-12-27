class_name Foe
extends Node2D
## Enemies. Each telegraphs, strikes, then leaves an opening.

const INFO := {
	pilgrim = {hp = 9, w = 83, h = 72, speed = 46.0, name = "Hollow Pilgrim"},
	sister = {hp = 7, w = 101, h = 84, speed = 38.0, name = "Veiled Sister"},
	doctor = {hp = 60, w = 107, h = 100, speed = 62.0, name = "The Plague Doctor"}}
var kind := "pilgrim"
var main: Node
var pos := Vector2.ZERO
var home := Vector2.ZERO
var hp := 9
var face := -1
var state := "idle"      # idle, chase, windup, strike, recover, stagger, dying
var clock := 0.0
var t := 0.0
var attack := 0
var flash := 0.0
var spr: Sprite2D
var mat: ShaderMaterial
var hit_done := false
var lamp: PointLight2D
var push := 0.0

func setup(k: String, p: Vector2, owner_main: Node) -> void:
	kind = k; pos = p; home = p; main = owner_main; hp = INFO[k].hp; z_index = 4; t = randf() * 5
	spr = Sprite2D.new(); spr.texture = RoomView.art(k); spr.hframes = 14; spr.offset = Vector2(0, -INFO[k].h / 2.0); add_child(spr)
	mat = ShaderMaterial.new(); mat.shader = load("res://shaders/figure.gdshader"); spr.material = mat
	mat.set_shader_parameter("rim", 0.8 if Game.fx[5] else 0.0)
	mat.set_shader_parameter("rim_color", Color(0.4, 0.8, 0.95) if k == "sister" else Color(1, 0.65, 0.4))
	if k != "pilgrim":
		lamp = PointLight2D.new(); lamp.texture = RoomView.glow_texture(); lamp.height = 24; lamp.texture_scale = 1.5
		lamp.color = Color(0.3, 0.9, 1) if k == "sister" else Color(1, 0.7, 0.3); lamp.energy = 1.0; add_child(lamp)

func body() -> Rect2:
	var w: float = {pilgrim = 26, sister = 30, doctor = 36}[kind]; var h: float = INFO[kind].h - 16
	return Rect2(pos.x - w / 2, pos.y - h, w, h)

func go(s: String, time := 0.0) -> void: state = s; clock = time; hit_done = false

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	var d := hero.m.pos - pos; var far := absf(d.x); var info: Dictionary = INFO[kind]
	var angry := kind == "doctor" and hp < 30
	if state == "dying":
		if clock <= 0: queue_free()
		return
	if state in ["idle", "chase"] and far > 4: face = 1 if d.x > 0 else -1
	if push != 0: _walk(push * dt, r)
	match state:
		"idle":
			if far < 240 and absf(d.y) < 110 and not hero.dead: go("chase", 0.5)
			elif kind == "sister": pos.y = home.y + sin(t * 1.7) * 5
		"chase":
			if hero.dead or far > 420: go("idle")
			elif kind == "sister":
				var want := hero.m.pos.y - 14 + sin(t * 1.7) * 6
				pos.y = move_toward(pos.y, clampf(want, 70, r.size().y - 90), 34 * dt)
				_walk((-face if far < 110 else (face if far > 170 else 0)) * info.speed * dt, r)
				if clock <= 0 and far < 260: go("windup", 0.62)
			else:
				if far > 46: _walk(face * info.speed * (1.35 if angry else 1.0) * dt, r)
				if kind == "doctor" and clock <= 0:
					attack = 1 if far > 120 else (0 if far < 62 else 2)
					if angry and randf() < 0.3: attack = 3
					if far < 62 or attack != 0: go("windup", [0.5, 0.65, 0.42, 0.8][attack] * (0.82 if angry else 1.0))
				elif kind == "pilgrim" and far < 52 and absf(d.y) < 60 and clock <= 0: attack = 0; go("windup", 0.55)
		"windup":
			if clock <= 0:
				go("strike", 0.2 if attack != 2 else 0.34)
				if kind == "sister": main.shoot(pos + Vector2(face * 24, -48), (hero.m.pos + Vector2(0, -26) - pos - Vector2(face * 24, -48)).normalized() * 165, false); Game.sfx("bolt", 0.7)
				elif attack == 1:
					for i in (3 if angry else 2): main.shoot(pos + Vector2(face * 26, -40), Vector2(face * (110 + i * 75), -190 + i * 25), false, true)
					Game.sfx("bolt", 0.6)
				elif attack == 3:
					for i in 5: main.shoot(Vector2(hero.m.pos.x + (i - 2) * 58, 46), Vector2(0, 40 + (i % 2) * 40), false, true)
					Game.sfx("shrine", 0.5)
				else: Game.sfx("heavy", 0.8)
		"strike":
			if kind != "sister" and attack in [0, 2]:
				_walk(face * (120 if attack == 0 else 330) * dt, r)
				var w := 46.0 if kind == "pilgrim" else 58.0
				if not hit_done and Rect2(pos.x + (0.0 if face > 0 else -w), pos.y - 58, w, 58).intersects(hero.body()):
					hit_done = true
					if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self)
					elif hero.harm(pos.x): main.impact(3, 5)
			if state == "strike" and clock <= 0: go("recover", 0.75 if kind == "pilgrim" else (0.55 if not angry else 0.38))
		"recover": if clock <= 0: go("chase", {pilgrim = 0.5, sister = 1.5, doctor = 0.55 if angry else 0.95}[kind])
		"stagger": if clock <= 0: go("chase", 0.4)
	if kind != "sister":
		var g := _ground(r)
		if pos.y < g: pos.y = minf(g, pos.y + 300 * dt)

func _ground(r: Room) -> float:
	var cy := floori((pos.y - 2) / 20)
	while cy < r.lines and not r.solid(floori(pos.x / 20), cy): cy += 1
	return cy * 20.0

func _walk(dx: float, r: Room) -> void:
	var x := pos.x + dx; var cx := floori((x + signf(dx) * 16) / 20)
	if x < 30 or x > r.size().x - 30: return
	if kind != "sister":
		var cy := floori((pos.y - 6) / 20)
		if r.solid(cx, cy) or r.solid(cx, cy - 1):
			if r.solid(cx, cy - 1) or r.solid(cx, cy - 2) : return
			pos.y = cy * 20.0
		elif not (r.solid(cx, cy + 1) or r.solid(cx, cy + 2)): return
		if r.at(cx, cy + 1) == "^" or r.at(cx, cy + 2) == "^": return
	pos.x = x

func hurt(n: int, from: float, strong: bool) -> void:
	if state == "dying": return
	if state == "stagger": n *= 2
	hp -= n; flash = 0.12; push = signf(pos.x - from) * (150 if kind != "doctor" else 40) * (1.5 if strong else 1.0)
	main.number(pos + Vector2(0, -INFO[kind].h + 10), n, state == "stagger")
	main.burst(pos + Vector2(0, -34), Color(1.5, 0.15, 0.2) if kind != "sister" else Color(0.3, 1.2, 1.6), 9)
	if hp <= 0:
		go("dying", 0.7); main.felled(self)
	elif kind != "doctor" and strong and state != "strike": go("stagger", 0.5)
	elif state == "idle": go("chase", 0.4)

func _process(dt: float) -> void:
	position = pos.round(); spr.flip_h = face > 0
	var f := int(t * (9 if state == "chase" else 6)) % 8
	match state:
		"windup": f = 8 if clock > 0.3 else 9
		"strike": f = 10 if clock > 0.14 else 11
		"recover": f = 12
		"stagger", "dying": f = 13
	spr.frame = f
	var warn := state == "windup" and fmod(clock, 0.14) < 0.07
	mat.set_shader_parameter("flash", 0.9 if flash > 0 else (0.35 if warn else 0.0))
	mat.set_shader_parameter("flash_color", Color(1, 0.95, 0.9) if flash > 0 else Color(1, 0.2, 0.15))
	mat.set_shader_parameter("fade", clampf(1.0 - clock / 0.7, 0, 1) if state == "dying" else 0.0)
	if lamp: lamp.position = Vector2(face * 24, -50 if kind == "sister" else -40); lamp.energy = 0.9 + 0.15 * sin(t * 9) + (0.8 if state == "windup" else 0.0)
	queue_redraw()

func _draw() -> void:
	if kind != "sister": draw_rect(Rect2(-18, -1, 36, 2), Color(0, 0, 0, 0.35))
	if state == "strike" and attack in [0, 2] and kind != "sister":
		for i in 16:
			var a := lerpf(-1.2, 0.8, i / 16.0); draw_rect(Rect2((Vector2(cos(a) * 46 * face, sin(a) * 40 - 32)).round(), Vector2(3, 2)), Color(2, 0.7, 0.4, 0.8))
