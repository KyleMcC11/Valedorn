class_name Foe
extends Node2D
## Enemies. Each telegraphs, strikes, then leaves an opening.

## wide and tall: as large as they are drawn, for blows to land on. core: the solid middle nobody walks through.
const INFO := {
	pilgrim = {hp = 9, w = 112, h = 84, speed = 46.0, name = "Hollow Pilgrim", wide = 36, tall = 60, core = 13, fall = 2.6},
	sister = {hp = 7, w = 144, h = 124, speed = 38.0, name = "Veiled Sister", wide = 44, tall = 82, core = 15, fall = 1.5},
	widow = {hp = 9, w = 144, h = 124, speed = 46.0, name = "Ash Widow", wide = 44, tall = 82, core = 15, fall = 1.5},
	guard = {hp = 14, w = 176, h = 112, speed = 62.0, name = "Iron Guard", wide = 36, tall = 58, core = 13, fall = 1.6},
	reaper = {hp = 11, w = 190, h = 120, speed = 54.0, name = "Starved Reaper", wide = 38, tall = 74, core = 13, fall = 1.6},
	hushed = {hp = 13, w = 200, h = 140, speed = 40.0, name = "The Hushed", wide = 40, tall = 70, core = 14, fall = 1.6},
	hound = {hp = 8, w = 150, h = 90, speed = 138.0, name = "Gallows Hound", wide = 54, tall = 42, core = 16, fall = 1.5},
	archer = {hp = 10, w = 150, h = 110, speed = 50.0, name = "The Last Arbalest", wide = 36, tall = 72, core = 13, fall = 1.6},
	unwed = {hp = 12, w = 190, h = 140, speed = 60.0, name = "The Unwed", wide = 42, tall = 64, core = 14, fall = 1.7},
	death = {hp = 162, w = 360, h = 240, speed = 56.0, name = "Death, the Last Shepherd", wide = 68, tall = 138, core = 28, fall = 4.0, boss = true, last = "\"Then it is done,\" he says. \"Hold on to each other.\""},
	mother = {hp = 240, w = 360, h = 240, speed = 52.0, name = "Vaelith, the Mother of Mourning", wide = 72, tall = 150, core = 30, fall = 4.4, boss = true, last = "\"But who will hold them,\" she says, \"if I put them down?\""},
	famine = {hp = 92, w = 336, h = 216, speed = 62.0, name = "Famine, the Empty King", wide = 62, tall = 130, core = 28, fall = 3.4, boss = true, last = "The scythe falls into dry stalks. The third seal is broken."},
	doctor = {hp = 66, w = 160, h = 148, speed = 58.0, name = "The Plague Doctor", wide = 56, tall = 96, core = 22, fall = 3.2, boss = true, last = "His lantern gutters out. Something still breathes."},
	general = {hp = 66, w = 190, h = 154, speed = 74.0, name = "The Headless General", wide = 48, tall = 80, core = 18, fall = 3.2, boss = true, last = "War's seal is broken. A third flask is yours."}}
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
var floats := false
var boss := false
var rig := {}            # frame lists for enemies drawn in moving parts; empty for the simpler ones
var stride := 0.0
var lift := 0.0          # smooths single steps
var shown := INF
var flinched := 0.0
var faded := 0.0
var length := 1.0        # how long the current state lasts
var world := -1          # 0: only among the living. 1: only among the dead. -1: in both
## Standing in the other world: neither can touch the other.
func absent() -> bool: return world >= 0 and main.hero.m.elara != (world == 1) and not state in ["dying", "impaled"]
const PARTED := {pilgrim = preload("res://art/pilgrim.json"), sister = preload("res://art/sister.json"), doctor = preload("res://art/doctor.json"),
	widow = preload("res://art/widow.json"), guard = preload("res://art/guard.json"), reaper = preload("res://art/reaper.json"), hushed = preload("res://art/hushed.json"), death = preload("res://art/death.json"), mother = preload("res://art/mother.json"), famine = preload("res://art/famine.json"), hound = preload("res://art/hound.json"), archer = preload("res://art/archer.json"), unwed = preload("res://art/unwed.json"), general = preload("res://art/general.json")}
const STRIDE := {pilgrim = 26.0, sister = 60.0, widow = 60.0, doctor = 34.0, guard = 30.0, reaper = 44.0, hushed = 30.0, death = 60.0, mother = 60.0, famine = 76.0, hound = 92.0, archer = 34.0, unwed = 60.0, general = 46.0}
const WEAK := 15          # a boss can only be finished once he is this worn down

func setup(k: String, p: Vector2, owner_main: Node) -> void:
	floats = k in ["sister", "widow", "unwed"]; boss = INFO[k].has("boss")
	kind = k; pos = p; home = p; main = owner_main; hp = INFO[k].hp; z_index = 4; t = randf() * 5
	spr = Sprite2D.new(); spr.texture = RoomView.art(k); spr.hframes = 14; spr.offset = Vector2(0, -INFO[k].h / 2.0 + 4.0 * float(PARTED.has(k))); add_child(spr)
	if PARTED.has(k):
		rig = PARTED[k].data; spr.hframes = int(rig.cols); spr.vframes = int(rig.rows)
	mat = ShaderMaterial.new(); mat.shader = load("res://shaders/figure.gdshader"); spr.material = mat
	mat.set_shader_parameter("rim", 0.8 if Game.fx[5] else 0.0); mat.set_shader_parameter("lift", 1.08)
	mat.set_shader_parameter("rim_color", Color(0.4, 0.8, 0.95) if k == "sister" else Color(1, 0.65, 0.4))
	if k == "widow": mat.set_shader_parameter("rim_color", Color(1, 0.5, 0.25))
	if not k in ["pilgrim", "guard", "reaper", "hushed", "hound", "archer"]:
		lamp = PointLight2D.new(); lamp.texture = RoomView.glow_texture(); lamp.height = 24; lamp.texture_scale = 1.5
		lamp.color = Color(0.3, 0.9, 1) if k == "sister" else Color(1, 0.7, 0.3); lamp.energy = 0.35; add_child(lamp)

func body() -> Rect2:
	var w: float = INFO[kind].wide; var h: float = INFO[kind].tall
	return Rect2(pos.x - w / 2, pos.y - h, w, h)

## Can he be walked through? Not while he stands; a rolling man slips past, and a sleeper can be stepped around.
func firm() -> bool: return not floats and not absent() and not state in ["dying", "impaled", "pray", "gone", "scatter", "crows"]
## Attacks that carry him bodily through the room.
func rushing() -> bool: return state in ["charge", "leap", "whirl", "dash"]
func core() -> float: return INFO[kind].core

## What each of them sounds like before a blow, and at the end: the sound, how high.
const VOICE := {pilgrim = ["groan", 1.0], sister = ["wail", 1.25], widow = ["wail", 0.8], guard = ["clank", 0.9], reaper = ["groan", 0.72], hushed = ["gasp", 0.8], archer = ["clank", 1.4]}
func go(s: String, time := 0.0) -> void:
	if main != null and VOICE.has(kind) and s in ["windup", "dying"] and state != s: Game.sfx(VOICE[kind][0], VOICE[kind][1] * (0.7 if s == "dying" else 1.0))
	elif kind in ["hound", "unwed"] and s == "dying" and state != s: Game.sfx("growl" if kind == "hound" else "wail", 0.7)
	state = s; clock = time; length = maxf(time, 0.01); hit_done = false

## Down on his knees after a parry: one press ends it.
func helpless() -> bool: return not absent() and state == "kneel" and clock > 0.05 and (not boss or hp <= WEAK)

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
			elif floats: pos.y = home.y + sin(t * 1.7) * 5
		"chase":
			if hero.dead or far > 420: go("idle")
			elif floats:
				var want := hero.m.pos.y - 14 + sin(t * 1.7) * 6
				pos.y = move_toward(pos.y, clampf(want, 70, r.size().y - 90), 34 * dt)
				_walk((-face if far < 110 else (face if far > 170 else 0)) * info.speed * dt, r)
				if clock <= 0 and far < 260: attack = 1 if kind == "widow" and randf() < 0.4 else 0; go("windup", 0.62 if attack == 0 else 0.8)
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
				if kind == "widow": _embers(hero)
				elif kind == "sister": main.shoot(pos + Vector2(face * 30, -52), (hero.m.pos + Vector2(0, -26) - pos - Vector2(face * 30, -52)).normalized() * 165, false); Game.sfx("bolt", 0.7)
				elif attack == 1:
					for i in (3 if angry else 2): main.shoot(pos + Vector2(face * 40, -52), Vector2(face * (110 + i * 75), -190 + i * 25), false, true)
					Game.sfx("bolt", 0.6)
				elif attack == 3:
					for i in 5: main.shoot(Vector2(hero.m.pos.x + (i - 2) * 58, 46), Vector2(0, 40 + (i % 2) * 40), false, true)
					Game.sfx("shrine", 0.5)
				else: Game.sfx("heavy", 0.8)
		"strike":
			if not floats and attack in [0, 2]:
				_walk(face * (120 if attack == 0 else 330) * dt, r)
				var w := 46.0 if kind == "pilgrim" else 58.0
				if not hit_done and Rect2(pos.x + (0.0 if face > 0 else -w), pos.y - 58, w, 58).intersects(hero.body()):
					hit_done = true
					if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self)
					elif hero.harm(pos.x): main.impact(3, 5)
			if state == "strike" and clock <= 0: go("recover", 0.75 if kind == "pilgrim" else (0.55 if not angry else 0.38))
		"recover": if clock <= 0: go("chase", {pilgrim = 0.5, sister = 1.5, widow = 1.1}.get(kind, 0.9))
		"stagger", "hurt", "kneel":
			if floats and state == "kneel":   # knocked out of the air
				var floor_y := _ground(r) + 4
				pos.y = minf(floor_y, pos.y + 260 * dt)
			if clock <= 0: go("chase", 0.4)
	if not floats:
		_settle(dt, r)

## The Ash Widow throws three embers at once, or lets fire fall in a row beneath her.
func _embers(hero: Hero) -> void:
	var p := pos + Vector2(face * 30, -52); Game.sfx("bolt", 0.6)
	if attack == 0:
		var aim := (hero.m.pos + Vector2(0, -26) - p).angle()
		for i in 3: main.shoot(p, Vector2.from_angle(aim + (i - 1) * 0.3) * 160, false, false, true)
	else:
		for i in 5: main.shoot(p + Vector2(0, -10), Vector2((i - 2) * 62.0 + face * 60, -190 - absf(i - 2) * 14), false, true)

func _ground(r: Room) -> float:
	var cy := floori((pos.y - 2) / 20)
	for c in range(floori((pos.y - 13) / 20), floori((pos.y + 13) / 20) + 1):
		var t0 := r.top(pos.x, c)
		if t0 != INF and absf(t0 - pos.y) < 13.0: return t0
	while cy < r.lines and not r.solid(floori(pos.x / 20), cy):
		if r.top(pos.x, cy) != INF: return r.top(pos.x, cy)
		cy += 1
	return cy * 20.0

## On the ground, or falling to it; if he is in it, up again.
func _settle(dt: float, r: Room) -> void:
	for i in 5:
		if not r.solid(floori(pos.x / 20), floori((pos.y - 2) / 20)): break
		pos.y = floorf((pos.y - 2) / 20) * 20.0
	var g := _ground(r); pos.y = minf(g, pos.y + 300 * dt) if pos.y < g else g

func _walk(dx: float, r: Room) -> void:
	var x := pos.x + dx; var cx := floori((x + signf(dx) * 16) / 20)
	if x < 30 or x > r.size().x - 30: return
	if state == "chase": stride += absf(dx) / STRIDE[kind]
	if not floats:
		var cy := floori((pos.y - 6) / 20)
		if r.slope(floori(pos.x / 20), floori((pos.y - 0.5) / 20)) or r.slope(floori(x / 20), floori((pos.y + 0.5) / 20)):
			if r.solid(cx, floori((pos.y - 24) / 20)): return
			pos.x = x; pos.y = _ground(r); return
		if r.solid(cx, cy) or r.solid(cx, cy - 1):
			if r.solid(cx, cy - 1) or r.solid(cx, cy - 2) : return
			pos.y = cy * 20.0
		elif not (r.solid(cx, cy + 1) or r.solid(cx, cy + 2)): return
		if r.at(cx, cy + 1) in ["^", "m"] or r.at(cx, cy + 2) in ["^", "m"]: return
	pos.x = x

func hurt(n: int, from: float, strong: bool) -> void:
	if state == "dying" or absent(): return
	if state in ["stagger", "kneel"]: n *= 2
	hp -= n; flash = 0.12; push = signf(pos.x - from) * (150 if not boss else 40) * (1.5 if strong else 1.0)
	main.number(pos + Vector2(0, -INFO[kind].tall - 10), n, state in ["stagger", "kneel"])
	var way := signf(pos.x - from)
	main.spray(pos + Vector2(-way * 6, -34), way, 22 if strong else 12, kind)
	main.play_fx("fx_hit_spark", pos + Vector2(-way * 8, -34), way)
	if hp <= 0:
		go("dying", INFO[kind].fall); main.felled(self)
	elif state == "kneel": pass
	elif not boss and strong and state != "strike": go("stagger" if rig.is_empty() else "hurt", 0.5)
	elif not boss and state in ["chase", "recover"] and flinched < 2.0: flinched += 1.0; go("hurt", 0.24)      # two in a row stop him; then he sets his teeth
	elif state == "idle": go("chase", 0.4)

func _process(dt: float) -> void:
	flinched = maxf(0.0, flinched - dt * 0.7)
	if world >= 0:      # an outline, when they are on the other side
		var far := absent(); var tone := Color(1.25, 1.0, 0.68) if world == 0 else Color(0.7, 1.02, 1.3); faded = move_toward(faded, 1.0 if far else 0.0, dt * 6.0); spr.modulate = Color(tone.r, tone.g, tone.b, lerpf(1.0, 0.30, faded))
		mat.set_shader_parameter("rim_color", Color(1, 0.75, 0.35) if world == 0 else Color(0.35, 0.85, 1))
	if shown != INF and absf(pos.y - shown) > 6.0 and absf(pos.y - shown) < 24.0 and not floats and not boss: lift = shown - pos.y
	lift = clampf(move_toward(lift, 0.0, 200.0 * dt), -20.0, 9.0); shown = pos.y
	position = (pos + Vector2(0, lift)).round(); spr.flip_h = face > 0
	if not rig.is_empty(): _pose_parts(); return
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
	if lamp: lamp.position = Vector2(face * 24, -50 if kind == "sister" else -40); lamp.energy = 0.32 + 0.05 * sin(t * 9) + (0.5 if state == "windup" else 0.0)
	queue_redraw()

## Picks a frame. Wind-ups linger, blows are quick, and each attack has its own drawings.
func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var ran := length - clock; var a := "idle"; var i := int(t * 7) % 12
	var walks: bool = state == "chase" and (floats or absf(main.hero.m.pos.x - pos.x) > 46)
	match state:
		"idle", "chase", "none":
			if floats: a = "walk" if walks else "idle"; i = int(t * 9.5) % 12
			elif walks: a = "walk"; i = int(stride * 12) % 12
			elif kind == "pilgrim": i = int(t * 6) % 8
		"windup":
			a = "windup"
			if kind == "doctor": a = ["windup", "lamp_up", "crouch", "call"][attack]
			var n := int(rig.anims[a].count); i = mini(n - 1, int(u * 1.7 * n)); if i >= n - 2: i = n - 2 + int(t * 9) % 2
		"strike":
			a = "strike"
			if kind == "doctor": a = ["strike", "lamp_throw", "dash", "call"][attack]
			var n := int(rig.anims[a].count); i = mini(n - 1, int(ran / (0.045 if a != "dash" else 0.08))); if a == "call": i = 4 + int(t * 9) % 4
		"recover":
			if kind == "doctor" and attack in [1, 3]: a = "idle"
			elif u > 0.45 or floats: a = "recover"; i = int((u - 0.45) / 0.55 * 5) if not floats else mini(4, int(u * 7))
			else: a = "strike"; i = 4
		"hurt": a = "hurt"; i = 0 if u < 0.5 else 1
		"kneel": a = "kneel"; i = int(t * 7) % 8
		"impaled": a = "impaled"; i = mini(2, int(ran / 0.09))
		"dying": a = "death"; i = mini(int(rig.anims.death.count) - 1, int(ran / 0.075))
	spr.frame = int(rig.anims[a].start) + i
	var foot: Array = rig.foot; spr.offset = Vector2((rig.w / 2.0 - foot[0]) * -face, rig.h / 2.0 - foot[1])
	var warn := state == "windup" and u > 0.5 and fmod(clock, 0.12) < 0.05
	mat.set_shader_parameter("flash", 0.85 if flash > 0.05 else (0.4 if warn else 0.0))
	mat.set_shader_parameter("flash_color", Color(1, 0.95, 0.9) if flash > 0.05 else Color(1, 0.2, 0.15))
	mat.set_shader_parameter("fade", clampf(1.0 - clock / (0.6 if not floats else 1.0), 0, 1) if state == "dying" else 0.0)
	if lamp:
		lamp.position = Vector2(face * 30, -52 if floats else -48); lamp.energy = 0.0 if state == "dying" else 0.32 + 0.05 * sin(t * 9) + (0.5 if state == "windup" else 0.0)
	queue_redraw()

func _draw() -> void:
	if not floats: draw_rect(Rect2(-18, -1, 36, 2), Color(0, 0, 0, 0.35))
	if rig.is_empty() and state == "strike" and attack in [0, 2] and not floats:
		for i in 16:
			var a := lerpf(-1.2, 0.8, i / 16.0); draw_rect(Rect2((Vector2(cos(a) * 46 * face, sin(a) * 40 - 32)).round(), Vector2(3, 2)), Color(2, 0.7, 0.4, 0.8))

# ---- shared by the enemies that have scripts of their own

func _step(a: String, u: float) -> int: return mini(int(rig.anims[a].count) - 1, int(u * int(rig.anims[a].count)))

func _show(a: String, i: int) -> void:
	var d: Dictionary = rig.anims[a]; spr.frame = int(d.frames[i % d.frames.size()]) if d.has("frames") else int(d.start) + i
	var foot: Array = rig.foot; spr.offset = Vector2((rig.w / 2.0 - foot[0]) * -face, rig.h / 2.0 - foot[1])

func _light(warn: bool) -> void:
	mat.set_shader_parameter("flash", 0.85 if flash > 0.05 else (0.4 if warn else 0.0)); mat.set_shader_parameter("flash_color", Color(1, 0.95, 0.9) if flash > 0.05 else Color(1, 0.3, 0.15))
	mat.set_shader_parameter("fade", clampf(1.0 - clock / 0.6, 0, 1) if state == "dying" else 0.0); queue_redraw()

## The path of a blade: a crescent in three flat tones that thins as it passes.
static func crescent(n: CanvasItem, at: Vector2, rx: float, ry: float, u: float, way: int, rising: bool, tones: Array) -> void:
	var a0 := 1.7 if rising else -2.4; var a1 := -1.5 if rising else 1.2; var head := minf(1.0, u * 2.8); var tail := clampf(u * 2.6 - 0.75, 0, 1)
	if tail >= head: return
	for i in 72:
		var k := i / 72.0
		if k > head or k < tail: continue
		var along := (k - tail) / maxf(0.01, head - tail); var ang := lerpf(a0, a1, k); var thick := rx * 0.3 * pow(along, 0.8) * (1.0 - smoothstep(0.88, 1.0, along) * 0.8) * (1.0 - u * 0.4); var j := 0.0
		while j < thick:
			n.draw_rect(Rect2((at + Vector2(cos(ang) * (rx - j) * way, sin(ang) * (ry - j * ry / rx))).round(), Vector2(3, 3)), tones[0] if j < thick * 0.3 else (tones[1] if j < thick * 0.7 else tones[2])); j += 2.0

func quiet() -> void: pass
