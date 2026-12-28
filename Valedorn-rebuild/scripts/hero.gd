class_name Hero
extends Node2D
## Caelen and Elara: reads input, drives the Motor, plays the poses and lands the blows.

const SHEET := {false: preload("res://art/caelen.json"), true: preload("res://art/elara.json")}
const STRIDE := [80.0, 90.0]         # ground covered by one full turn of the legs, so that the feet hold where they fall
static func count(elara: bool, n: String) -> int: return int(SHEET[elara].data.anims[n][1])
## The picture for a movement: which one, and how far through it.
static func at(elara: bool, n: String, i: int) -> int:
	var a: Array = SHEET[elara].data.anims.get(n, SHEET[elara].data.anims["rise"]); return int(a[0]) + clampi(i, 0, int(a[1]) - 1)
static func round_at(elara: bool, n: String, i: int) -> int: return at(elara, n, i % count(elara, n))
static func through(elara: bool, n: String, u: float) -> int: return at(elara, n, int(clampf(u, 0.0, 0.999) * count(elara, n)))

var m := Motor.new()
var main: Node
var spr: Sprite2D
var mat: ShaderMaterial
var act := ""            # light, heavy, parry, cast, hurt, drink, rest
var age := 0.0
var span := 0.0
var combo := 0
var queued := false
var wish := 0.0          # a strike asked for a moment too early is remembered
var struck := {}
var want := {heavy = 0.0, parry = 0.0, dash = 0.0}   # presses made a moment too early are kept, not lost
var caught := {}         # presses made while a blow holds the picture still
var safe_time := 0.0
var blink := false
var parry_time := 0.0
var land_time := 0.0
var swap_time := 0.0
var run_phase := 0.0
var still := 0.0         # how long they have stood
var still_air := 0.0
var lift := 0.0          # smooths single steps
var last_safe := Vector2.ZERO
var ghosts: Array = []
var ghost_clock := 0.0
var lamp: PointLight2D
var dead := false
var untouched := false   # what is acting now stands in the other world

func _ready() -> void:
	z_index = 5
	spr = Sprite2D.new(); spr.hframes = 8; spr.vframes = int(SHEET[false].data.rows); spr.offset = Vector2(8, -38); add_child(spr)
	mat = ShaderMaterial.new(); mat.shader = load("res://shaders/figure.gdshader"); spr.material = mat
	lamp = PointLight2D.new(); lamp.texture = RoomView.glow_texture(); lamp.position = Vector2(0, -40); lamp.height = 40; add_child(lamp)
	skin()

func skin() -> void:
	spr.texture = RoomView.art("elara" if m.elara else "caelen")
	lamp.color = Color(0.45, 0.85, 1.0) if m.elara else Color(1.0, 0.8, 0.6)
	lamp.energy = 0.34 if m.elara else 0.24; lamp.texture_scale = 2.4 if m.elara else 2.1
	mat.set_shader_parameter("rim_color", Color(0.45, 0.85, 1.0) if m.elara else Color(1.0, 0.68, 0.42))
	mat.set_shader_parameter("rim", 1.0 if Game.fx[5] else 0.0)

func begin(a: String, time: float) -> void:
	act = a; age = 0; span = time; struck.clear(); queued = false

## While a blow holds the picture still, the hands go on listening.
func listen() -> void:
	for k in ["light", "heavy", "parry", "dash", "jump", "swap", "bolt", "thread"]: if Input.is_action_just_pressed(k): caught[k] = true
func pressed(k: String) -> bool: return Input.is_action_just_pressed(k) or caught.has(k)
func begin_light() -> void:
	if m.ax != 0: m.face = m.ax       # each blow may turn
	aim = "up" if Input.is_action_pressed("up") else ("down" if Input.is_action_pressed("down") and not m.grounded else "")
	if combo == 2 and m.grounded and m.ax == 0 and aim == "": m.vel.x = m.face * 190.0       # the last blow carries the body with it
	begin("light", (0.36 if combo < 2 else 0.44) * (0.74 if m.elara else 1.0)); main.swing()

var aim := ""            # which way a light blow goes: ahead, up, or down
func rolling() -> bool: return m.dash > 0.0 and not m.elara
func body() -> Rect2: return Rect2(m.pos.x - 8, m.pos.y - 46, 16, 46) if not rolling() else Rect2(m.pos.x - 9, m.pos.y - 26, 18, 26)

func reach() -> Rect2:
	if act == "light" and aim == "up": return Rect2(m.pos.x - 30, m.pos.y - 112, 60, 72)
	if act == "light" and aim == "down": return Rect2(m.pos.x - 24, m.pos.y - 24, 48, 54)
	if m.elara and act == "light": return Rect2(m.pos.x + (-10.0 if m.face > 0 else -84.0), m.pos.y - 54, 94, 48)
	var w: float = 68.0 if act == "heavy" else [58.0, 58.0, 64.0][combo]      # as far as the drawn blade goes, and a hand behind
	return Rect2(m.pos.x + (-10.0 if m.face > 0 else -w), m.pos.y - 62, w + 10.0, 64)

func tick(dt: float, r: Room) -> void:
	wish -= dt; safe_time -= dt; parry_time -= dt; land_time -= dt; swap_time -= dt; age += dt
	Game.mana = minf(100, Game.mana + (6 + 3 * Game.step_of("fire")) * dt)
	if act == "finish": return
	for k in want: want[k] = (0.15 if k != "dash" else 0.12) if pressed(k) else want[k] - dt
	var free := act == ""
	if act != "" and age >= span:
		if act == "light" and queued: combo = (combo + 1) % 3; m.ax = int(Input.is_action_pressed("right")) - int(Input.is_action_pressed("left")); begin_light()
		else: rising = 0.3 if act == "rest" else 0.0; act = ""; free = true
	var locked := act in ["hurt", "rest", "drink"] or dead
	m.ax = 0 if locked else int(Input.is_action_pressed("right")) - int(Input.is_action_pressed("left"))
	m.jump_press = not locked and pressed("jump")
	m.jump_hold = Input.is_action_pressed("jump"); m.down = Input.is_action_pressed("down"); m.up = Input.is_action_pressed("up") and not locked
	m.swap_press = not locked and pressed("swap") and swap_time < 0.0 and (main.beloved == null or main.beloved.bound <= 0.0)
	m.dash_press = not locked and want.dash > 0.0 and m.dash_wait <= 0.0
	m.thread_press = not locked and pressed("thread")
	m.plunge_press = not locked and free and pressed("heavy")
	# light blows never stop the feet; a dodge breaks out of one, and a jump carries it into the air
	if act == "light" and age > 0.1 and m.dash_press: act = ""
	if act == "light" and age > span * 0.5 and m.grounded and (want.parry > 0.0 and not m.elara or (want.heavy > 0.0 and age > span * 0.62)): act = ""; free = true
	if act in ["heavy", "parry"] and age > span * 0.55 and (m.jump_press or m.dash_press): act = ""
	m.striding = act == "light"
	m.rooted = act in ["heavy", "parry", "cast", "drink", "rest"] and m.grounded
	if not locked and m.grounded and act in ["", "parry", "light"] and want.heavy > 0.0 and main.try_finish(): return
	if not locked and pressed("light"): wish = 0.16
	if not locked and not m.plunge and m.dash <= 0 and not m.climb:
		if wish > 0.0:
			wish = 0.0
			if act == "": combo = 0; begin_light()
			elif act == "light" and age > 0.08: queued = true
			elif act != "": wish = 0.1
		elif want.heavy > 0.0 and free and m.grounded: want.heavy = 0.0; m.face = m.ax if m.ax != 0 else m.face; begin("heavy", 0.62); Game.sfx("heavy")
		elif want.parry > 0.0 and free and m.grounded and not m.elara: want.parry = 0.0; m.face = m.ax if m.ax != 0 else m.face; begin("parry", 0.42); parry_time = 0.26
		elif pressed("bolt") and free and m.elara and Game.mana >= 24:
			Game.mana -= 24; begin("cast", 0.34); main.shoot(m.pos + Vector2(m.face * 22, -34), Vector2(m.face * 330, 0), true); Game.sfx("bolt")
		elif Input.is_action_just_pressed("star") and free and m.elara and Game.vow("starfall") and Game.mana >= 55:
			Game.mana -= 55; begin("cast", 0.5); main.starfall(m.pos)
		elif Input.is_action_just_pressed("flask") and free and m.grounded and Game.flasks > 0 and Game.hp < Game.max_hp:
			Game.flasks -= 1; begin("drink", 0.7); Game.hp = mini(Game.max_hp, Game.hp + 3 + Game.step_of("flask")); main.burst(m.pos + Vector2(0, -30), Color(1.8, 0.5, 0.5), 14); Game.sfx("shrine", 1.4)
	var y0 := m.pos.y; var was_ground := m.grounded
	m.step(dt, r); caught.clear()
	if was_ground and m.grounded and absf(m.pos.y - y0) > 1: lift += y0 - m.pos.y
	lift = clampf(move_toward(lift, 0, (340.0 if lift > 0.0 else 200.0) * dt), -20.0, 9.0)      # never deep in the step he is climbing
	for e in m.events:
		match e:
			"jump", "jump2": Game.sfx("jump"); main.dust(m.pos, 4 if e == "jump" else 9)
			"land": land_time = 0.1; landing = 0.2; setting = 0.2; run_phase = 3.0; Game.sfx("land"); main.dust(m.pos, 5)
			"roll": act = ""; want.dash = 0.0; safe_time = maxf(safe_time, 0.3); Game.sfx("dash", 0.75); main.dust(m.pos, 8)
			"kick": Game.sfx("jump", 1.1); main.dust(m.pos + Vector2(-m.face * 8, -14), 7)
			"dash": act = ""; want.dash = 0.0; safe_time = maxf(safe_time, 0.24); Game.sfx("dash"); main.dust(m.pos, 6)
			"swap": act = ""; swap_time = 0.26; skin(); main.exchanged()
			"plunge": want.heavy = 0.0; begin("plunge", 9.0)
			"thread": act = ""; Game.sfx("slash", 1.6); main.burst(m.ring, Color(1.8, 0.4, 0.4), 8)
			"fling": Game.sfx("jump", 1.2); main.dust(m.pos, 3)
			"slam": act = ""; land_time = 0.22; landing = 0.2; main.slam(m.pos)
			"break": main.broke()
			"spike": main.spiked()
			"refused": Game.sfx("land", 0.7); main.dust(m.pos + Vector2(0, -26), 4)
	if m.grounded and act != "plunge" and r.solid(floori(m.pos.x / 20), floori((m.pos.y + 2) / 20)): last_safe = m.pos
	if act in ["light", "heavy"]:
		var p := age / span
		if p > (0.2 if act == "light" else 0.46) and p < (0.62 if act == "light" else 0.75):
			if act == "light" or not m.elara: main.strike(reach(), (2 if combo < 2 else (3 if m.elara else 4)) if act == "light" else (7 if Game.vow("oath") and not m.elara else 5), struck, act == "heavy" or combo == 2)
			if act == "light" and aim == "down" and not struck.has("up") and not m.grounded and struck.keys().any(func(k): return k is Foe and not k.absent()):
				struck["up"] = true; m.vel.y = -345.0; m.air_jump = true; m.air_dash = true; Game.sfx("jump", 1.3)       # thrown back up off whatever was below
		if act == "heavy" and p > 0.52 and not struck.has("done"):
			struck["done"] = true
			if m.elara: main.ring(m.pos)
			else: main.quake(m.pos, m.face)
	if act == "plunge": main.strike(Rect2(m.pos.x - 16, m.pos.y - 30, 32, 46), 4, struck, true)

func harm(from_x: float, amount := 1) -> bool:
	if safe_time > 0 or dead or untouched: return false
	Game.hp -= amount; main.last_breath(); safe_time = 1.1; blink = true; begin("hurt", 0.32); m.plunge = false; m.dash = 0; m.reel = false
	m.vel = Vector2(signf(m.pos.x - from_x) * 170, -170); m.stun = 0.28; m.grounded = false
	Game.sfx("hurt")
	return true

## One movement flows into the next: which is showing, and which picture of it.
var showing := "idle"
var step_at := 0
var setting := 0.0       # how long since they set off
var stopping := 0.0
var turning := 0.0
var landing := 0.0
var rising := 0.0        # getting up from prayer
var air_time := 0.0
func pose() -> int:
	var e := m.elara; var p := clampf(age / maxf(span, 0.01), 0, 0.999); showing = "idle"; step_at = 0
	if dead: return _through("die", age / 1.05)
	match act:
		"light":
			if aim == "up": return _through("cutup" if m.grounded else "airup", p)
			if aim == "down": return _through("airdown", p)
			if not m.grounded: return _through("air%d" % (combo % 2 + 1), p)
			return _through("cut%d%s" % [combo + 1, "run" if absf(m.vel.x) > 36 else ""], p)
		"heavy", "parry", "cast", "hurt", "drink": return _through(act, p)
		"rest": return _through("kneel", age / 0.5) if age < 0.5 else _round("pray", int(age * 8))
		"finish": return _through("finish", age / 1.6)
		"plunge": return _round("plunge", int(age * 20))
	if m.dash > 0: return _through("dash", 1.0 - m.dash / Motor.DASH_TIME) if e else _through("roll", 1.0 - m.dash / Motor.ROLL_TIME)
	if m.reel: return _round("reel", int(air_time * 18))
	if m.climb: return _round("climb", posmod(int(-m.pos.y / 5.0), 8))
	if m.wall != 0 and not m.grounded: return _round("wall", int(air_time * 11))
	if m.gliding: return _round("glide", int(still_air * 12))
	if swap_time > 0 and m.grounded and absf(m.vel.x) < 20: return _through("swap", 1.0 - swap_time / 0.26)
	if not m.grounded:
		var v := m.vel.y
		if v < -170: return _through("rise", (v + 432.0) / 262.0)
		if v < 190: return _through("apex", (v + 170.0) / 360.0)
		return _round("fall", int(air_time * 20))
	if absf(m.vel.x) > 20 and m.ax != 0:
		if turning > 0: return _through("turn", 1.0 - turning / 0.15)
		if landing > 0.1: return _through("landrun", (0.2 - landing) / 0.1)
		if setting < 0.11: return _through("start", setting / 0.11)
		return _round("run", int(run_phase))
	if landing > 0: return _through("land", 1.0 - landing / 0.2)
	if stopping > 0: return _through("stop", 1.0 - stopping / 0.26)
	if rising > 0: return _through("kneel", rising / 0.3)
	if Game.hp <= maxi(2, Game.max_hp / 3): return _round("tired", int(still * 10))
	var g := fmod(still, 14.0) - 8.0        # left alone, each has a gesture of their own
	return _through("gesture", g / 2.9) if g >= 0 and g < 2.9 else _round("idle", int(still * 9))
func _through(n: String, u: float) -> int: showing = n; step_at = int(clampf(u, 0.0, 0.999) * count(m.elara, n)); return at(m.elara, n, step_at)
func _round(n: String, i: int) -> int: showing = n; step_at = i % count(m.elara, n); return at(m.elara, n, step_at)

func show_frame(dt: float) -> void:
	position = (m.pos + Vector2(0, lift)).round()
	still = still + dt if m.grounded and act == "" and absf(m.vel.x) < 8 and not dead else 0.0
	turning -= dt; stopping -= dt; landing -= dt; rising -= dt; air_time = 0.0 if m.grounded else air_time + dt
	var going := m.grounded and m.ax != 0 and act == ""; var fast := absf(m.vel.x)
	if going and signf(m.vel.x) == -m.ax and fast > 60:
		turning = 0.15; run_phase = 4.0
		if randf() < 0.5: main.dust(m.pos, 1)
	if going: stopping = 0.0; rising = 0.0; setting += dt
	elif m.grounded and act == "" and m.ax == 0 and setting > 0.1 and fast > 90: stopping = 0.26; main.dust(m.pos + Vector2(m.face * 8, 0), 2)
	if not going: setting = 0.0 if m.grounded else 0.2
	if act != "": stopping = 0.0; landing = 0.0; turning = 0.0
	var before := int(run_phase)
	if m.grounded and fast > 20 and (setting >= 0.11 or act == "light"): run_phase = fmod(run_phase + fast * dt / STRIDE[int(m.elara)] * 16.0, 16.0)
	elif not m.grounded or fast <= 20: run_phase = 2.0
	if act == "" and going and int(run_phase) != before and int(run_phase) in [1, 9] and randf() < 0.6: main.dust(m.pos - Vector2(m.face * 6, 0), 1)      # where the foot comes down
	spr.frame = pose(); spr.flip_h = m.face < 0; spr.offset = Vector2(8.0 * m.face, -38)
	still_air = still_air + dt if m.gliding else 0.0
	if m.gliding and randf() < 0.35: main.bits.append({p = m.pos + Vector2(randf_range(-20, 20), randf_range(-30, 0)), v = Vector2(randf_range(-10, 10), -60), t = 0.35, g = 0.0, c = Color(0.5, 1.3, 1.7, 0.8), s = 1})
	if m.wall != 0 and m.vel.y > 20 and randf() < 0.3: main.dust(m.pos + Vector2(m.wall * 9, -20), 1)
	mat.set_shader_parameter("rim_dir", Vector2(-1.0 if m.face > 0 else 1.0, -1))
	mat.set_shader_parameter("flash", clampf(1.0 - age * 9, 0, 1) if act == "hurt" else clampf(swap_time * 3, 0, 0.7))
	mat.set_shader_parameter("flash_color", Color(1, 0.9, 0.8) if act == "hurt" else (Color(0.5, 0.9, 1) if m.elara else Color(1, 0.8, 0.4)))
	if safe_time <= 0: blink = false
	spr.visible = dead or act == "hurt" or not blink or m.dash > 0 or fmod(safe_time, 0.12) < 0.07
	ghost_clock -= dt
	if ((m.dash > 0 and m.elara) or m.plunge) and ghost_clock <= 0:
		ghost_clock = 0.035; ghosts.append([m.pos, spr.frame, m.face, 0.22])
	for g in ghosts: g[3] -= dt
	ghosts = ghosts.filter(func(g): return g[3] > 0)
	queue_redraw()

func _draw() -> void:
	if m.grounded:   # contact shadow
		draw_rect(Rect2(-15, -1, 30, 2), Color(0, 0, 0, 0.35)); draw_rect(Rect2(-10, -2, 20, 4), Color(0, 0, 0, 0.3))
	for g in ghosts:
		var o: Vector2 = (g[0] - position).round(); var f: int = g[1]
		draw_set_transform(o, 0, Vector2(g[2], 1))
		draw_texture_rect_region(RoomView.art("elara" if m.elara else "caelen"), Rect2(-80, -94, 176, 112), Rect2(f % 8 * 176, f / 8 * 112, 176, 112), (Color(0.5, 1.2, 1.7) if m.elara else Color(1.7, 0.7, 0.4)) * Color(1, 1, 1, g[3] * 2.2))
	draw_set_transform(Vector2.ZERO)
	if m.reel: _thread()
	if act in ["light", "heavy"]:
		var p := age / span; var a := 0.19 if act == "light" else 0.46
		if p > a and p < a + 0.4:
			if not m.elara or aim != "": _arc((p - a) / 0.4)
			elif act == "light": _lunge((p - a) / 0.4)

## The thread that ties them: taut, with a little shiver in it.
func _thread() -> void:
	var a := Vector2(12 * m.face, -63); var b := m.ring - position; var n := int(a.distance_to(b) / 2.0); var side := (b - a).normalized().orthogonal()
	for i in n:
		var u := i / float(n); var q := a.lerp(b, u) + side * sin(u * 14.0 + still + Time.get_ticks_msec() * 0.03) * 2.0 * sin(PI * u)
		draw_rect(Rect2(q.round() - Vector2(1, 1), Vector2(3, 3)), Color("7d1a26")); draw_rect(Rect2(q.round(), Vector2(2, 1)), Color("ff6a5a"))

func _arc(k: float) -> void:
	var pale := Color("f4efe0") if not m.elara else Color("e6fbff"); var mid := Color("c9343a") if not m.elara else Color("5fc3dc"); var deep := Color("7d1a26") if not m.elara else Color("2a6f92")
	var big := act == "heavy" or combo == 2; var rx := 58.0 if big else 50.0; var ry: float = 40.0 if act == "heavy" else [17.0, 34.0, 38.0][combo]
	var a0 := -2.5; var a1 := 1.15
	if combo == 1 and act == "light": a0 = 1.9; a1 = -1.3
	if act == "heavy": a0 = -2.7; a1 = 1.3
	var mid_y := -30.0
	if act == "light" and aim == "up": a0 = 0.7; a1 = -2.7; rx = 38.0; ry = 56.0; mid_y = -46.0
	if act == "light" and aim == "down": a0 = -0.7; a1 = 2.7; rx = 36.0; ry = 44.0; mid_y = -18.0
	var head := minf(1.0, k * 2.2); var tail := clampf(k * 2.4 - 1.05, 0, 1)
	if tail >= head: return
	var steps := 64
	for i in steps:
		var u := i / float(steps)
		if u > head or u < tail: continue
		var along := (u - tail) / maxf(0.01, head - tail); var ang := lerpf(a0, a1, u)
		var thick := (18.0 if big else 14.0) * pow(along, 0.8) * (1.0 - smoothstep(0.86, 1.0, along) * 0.8) * (1.0 - k * 0.45)
		var j := 0.0
		while j < thick:
			var q := Vector2(cos(ang) * (rx - j) * m.face, sin(ang) * (ry - j * ry / rx) + mid_y)
			draw_rect(Rect2(q.round(), Vector2(3, 3)), pale if j < thick * 0.34 else (mid if j < thick * 0.75 else deep)); j += 2.0

## Elara's rapier: a needle of light, three heights in turn.
func _lunge(k: float) -> void:
	var y: float = [-36.0, -28.0, -42.0][combo]; var tip := 84.0 * minf(1.0, k * 3.0); var tail := 84.0 * clampf(k * 1.7 - 0.6, 0, 1); var x := tail
	while x < tip:
		var u := (x - tail) / maxf(1.0, tip - tail); var w := (10.0 if combo == 2 else 7.0) * sin(PI * pow(u, 0.6)) * (1.0 - k * 0.5)
		if w >= 1:
			var q := Vector2(x * m.face, y + (x * 0.05 if combo == 1 else 0.0))
			draw_rect(Rect2((q - Vector2(1, w * 0.5)).round(), Vector2(3, ceilf(w))), Color("2a6f92")); draw_rect(Rect2((q - Vector2(1, w * 0.32)).round(), Vector2(3, ceilf(w * 0.64))), Color("5fc3dc")); draw_rect(Rect2((q - Vector2(1, w * 0.14)).round(), Vector2(3, maxf(1, w * 0.28))), Color("f2feff"))
		x += 2.0
	if k < 0.5:
		for i in 6: var a := i / 6.0 * TAU; draw_rect(Rect2((Vector2(tip * m.face, y) + Vector2(cos(a) * 3, sin(a) * 9 * (0.4 + k))).round(), Vector2(2, 2)), Color("a9e6f2"))
