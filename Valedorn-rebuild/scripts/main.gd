extends Node2D
## Runs the game: rooms, camera, combat results, shrines and screens.

const PIC := {urn = preload("res://art/urn.png"), lever = preload("res://art/lever.png"), pedestal = preload("res://art/pedestal.png")}
var room: Room
var view: RoomView
var hero: Hero
var cam: Camera2D
var hud: Control
var post: ShaderMaterial
var over: Node2D            # sparks, bolts and numbers
var foes: Array[Foe] = []
var bolts: Array = []
var bits: Array = []
var numbers: Array = []
var clock := 0.0
var hold := 0.0             # hit-stop
var shake := 0.0
var cam_pos := Vector2.ZERO
var look := 0.0
var mode := "title"         # title, play, map, pause, relic, read, dead, end
var mode_time := 0.0
var choice := 0
var relic := ""
var words := ""
var near := {}
var banner_time := 0.0
var toast := ""
var toast_time := 0.0
var darkness := 1.0
var hurt_glow := 0.0
var has_save := false

func _ready() -> void:
	hero = Hero.new(); hero.main = self; add_child(hero)
	cam = Camera2D.new(); cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT; add_child(cam); cam.make_current()
	over = Node2D.new(); over.z_index = 20; over.draw.connect(_draw_over); add_child(over)
	var am := CanvasItemMaterial.new(); am.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; over.material = am
	var l := CanvasLayer.new(); l.layer = 5; add_child(l)
	var c := ColorRect.new(); c.set_anchors_preset(Control.PRESET_FULL_RECT); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	post = ShaderMaterial.new(); post.shader = load("res://shaders/post.gdshader"); c.material = post; l.add_child(c)
	var h := CanvasLayer.new(); h.layer = 6; add_child(h)
	hud = load("res://scripts/hud.gd").new(); hud.main = self; hud.set_anchors_preset(Control.PRESET_FULL_RECT); h.add_child(hud)
	has_save = Game.read_save()
	if not has_save: Game.fresh()
	respawn(); mode = "title"
	if DisplayServer.get_name() != "headless":
		var p := AudioStreamPlayer.new(); var w: AudioStreamWAV = load("res://sound/drone.wav").duplicate()
		w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_end = int(w.get_length() * w.mix_rate); p.stream = w; p.volume_db = -14; add_child(p); p.play()

func start(new_game: bool) -> void:
	if new_game: Game.fresh()
	respawn(); set_mode("play"); banner_time = 3.0
	if new_game: say("A / D  move     Space  jump     J  strike     L  parry")

func set_mode(m: String) -> void: mode = m; mode_time = 0.0; choice = 0
func say(s: String) -> void: toast = s; toast_time = 5.0

func respawn() -> void:
	Game.hp = Game.max_hp; Game.flasks = 2; Game.mana = 100
	hero.dead = false; hero.act = ""; hero.m = Motor.new(); hero.m.elara = bool(Game.home.elara) and Game.has("ring")
	hero.m.pos = Vector2(Game.home.x, Game.home.y); hero.safe_time = 0; hero.last_safe = hero.m.pos; hero.skin()
	enter(Game.find(Game.home.room)); darkness = 1.0

func enter(r: Room) -> void:
	if room: room.sealed = false
	room = r
	if view: view.queue_free()
	for f in foes: if is_instance_valid(f): f.queue_free()
	foes.clear(); bolts.clear()
	view = RoomView.new(); add_child(view); move_child(view, 0); view.setup(r, hero.m.elara)
	for th in r.things:
		if th.kind in Foe.INFO and not (th.kind == "doctor" and Game.flags.has("boss:doctor")):
			var f := Foe.new(); view.add_child(f); f.setup(th.kind, Vector2(th.x, th.y), self); foes.append(f)
	banner_time = 2.6
	cam_pos = _cam_goal(); _place_cam()

func _cam_goal() -> Vector2:
	var s := room.size()
	return Vector2(clampf(hero.m.pos.x - 320 + look, 0, s.x - 640), clampf(hero.m.pos.y - 215, 0, s.y - 360))

func _place_cam() -> void:
	var j := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake
	cam.position = (cam_pos + j).round(); view.follow(cam_pos.round(), hero.m.pos)

func _physics_process(dt: float) -> void:
	clock += dt; mode_time += dt; banner_time -= dt; toast_time -= dt
	darkness = move_toward(darkness, 1.0 if mode == "dead" and mode_time > 1.6 else 0.0, dt * 2.0); hurt_glow = move_toward(hurt_glow, 0, dt * 1.6); shake = move_toward(shake, 0, dt * 22)
	post.set_shader_parameter("bloom", 1.0 if Game.fx[3] else 0.0); post.set_shader_parameter("dark", darkness)
	post.set_shader_parameter("hurt", hurt_glow + (0.35 if Game.hp <= 1 and mode == "play" else 0.0))
	post.set_shader_parameter("grade", Vector3(0.95, 1.02, 1.1) if hero.m.elara else Vector3(1.07, 1.0, 0.96))
	for p in bits: p.v.y += p.g * dt; p.p += p.v * dt; p.t -= dt
	bits = bits.filter(func(p): return p.t > 0)
	for n in numbers: n.p.y -= 26 * dt; n.t -= dt
	numbers = numbers.filter(func(n): return n.t > 0)
	if randf() < 0.12: bits.append({p = cam_pos + Vector2(randf() * 640, 360), v = Vector2(randf_range(-8, 8), randf_range(-30, -12)), t = 6.0, g = 0.0, c = Color(1.2, 0.6, 0.25, 0.7) if not hero.m.elara else Color(0.3, 0.9, 1.2, 0.7), s = 1})
	match mode:
		"play": _play(dt)
		"dead":
			hero.age += dt
			if mode_time > 2.2: respawn(); set_mode("play")
		"rest": if mode_time > 0.9: set_mode("play")
		_: _menus()
	hero.show_frame(dt); _place_cam(); over.queue_redraw(); hud.queue_redraw()

func _menus() -> void:
	var go := Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("use") or Input.is_action_just_pressed("light")
	match mode:
		"title":
			if has_save and (Input.is_action_just_pressed("up") or Input.is_action_just_pressed("down")): choice = 1 - choice
			if go and mode_time > 0.3: start(not has_save or choice == 1)
		"map": if Input.is_action_just_pressed("map") or Input.is_action_just_pressed("pause"): set_mode("play")
		"pause":
			var n := Game.EFFECTS.size() + 1
			if Input.is_action_just_pressed("down"): choice = (choice + 1) % n
			if Input.is_action_just_pressed("up"): choice = (choice + n - 1) % n
			if go: toggle(choice)
			if Input.is_action_just_pressed("pause"): set_mode("play")
		"relic", "read", "end": if go and mode_time > 0.5: set_mode("play")

## The last line switches everything at once.
func toggle(i: int) -> void:
	if i < Game.fx.size(): Game.fx[i] = not Game.fx[i]
	else: var on: bool = Game.fx.has(false); Game.fx.fill(on)
	view.refresh(); hero.skin()
	for f in foes: if is_instance_valid(f): f.mat.set_shader_parameter("rim", 0.8 if Game.fx[5] else 0.0)

func _play(dt: float) -> void:
	if hold > 0: hold -= dt; return
	if Input.is_action_just_pressed("map"): set_mode("map"); return
	if Input.is_action_just_pressed("pause"): set_mode("pause"); return
	hero.tick(dt, room)
	var n: Room = Game.cross(hero.m, room)
	if n != room: hero.last_safe = hero.m.pos; enter(n); hero.ghosts.clear()
	var s := room.size(); var mid := hero.m.pos - Vector2(0, 23)
	if mid.x < 4 or mid.x > s.x - 4: hero.m.pos.x = clampf(hero.m.pos.x, 4, s.x - 4) if not Game.by_cell.has(room.cell + Vector2i(floori((mid.x + signf(mid.x - 100) * 8) / 640), floori(mid.y / 360))) else hero.m.pos.x
	Game.visited[_cell_key()] = true
	for f in foes:
		if is_instance_valid(f): f.tick(dt, room, hero)
	foes = foes.filter(func(f): return is_instance_valid(f) and f.state != "dying")
	var boss := foes.any(func(f): return f.kind == "doctor")
	if boss and hero.m.pos.x > 90 and not room.sealed: room.sealed = true; say("The Plague Doctor bars the way."); Game.sfx("break", 0.8)
	_bolts(dt); _nearby()
	look = lerpf(look, hero.m.face * 34.0, 1.0 - exp(-2.2 * dt))
	cam_pos = cam_pos.lerp(_cam_goal(), 1.0 - exp(-9.0 * dt))
	if Game.hp <= 0 and not hero.dead: hero.dead = true; hero.age = 0; set_mode("dead"); Game.sfx("break", 0.6)

func _cell_key() -> String:
	var c := room.cell + Vector2i(clampi(int(hero.m.pos.x / 640), 0, room.span.x - 1), clampi(int((hero.m.pos.y - 23) / 360), 0, room.span.y - 1))
	return "%d,%d" % [c.x, c.y]

func taken(th: Dictionary) -> bool:
	match th.kind:
		"relic": return Game.has(th.note)
		"vessel": return Game.flags.has("vessel:" + room.name)
		"lever": return Game.flags.has(th.note)
	return false

func _nearby() -> void:
	near = {}
	for th in room.things:
		if th.kind in ["shrine", "relic", "vessel", "urn", "lever", "door", "hint"] and absf(th.x - hero.m.pos.x) < 28 and absf(th.y - hero.m.pos.y) < 36 and not taken(th): near = th
	if Game.flags.has("boss:doctor") and room.name == "Plague Doctor" and not Game.has("breath") and absf(hero.m.pos.x - 320) < 30: near = {kind = "relic", note = "breath", x = 320, y = 260}
	if near.is_empty() or near.kind == "hint" or not Input.is_action_just_pressed("use") or not hero.m.grounded: return
	match near.kind:
		"shrine":
			Game.home = {room = room.name, x = near.x, y = near.y, elara = hero.m.elara}
			Game.hp = Game.max_hp; Game.flasks = 2; Game.mana = 100; Game.write_save(); has_save = true
			var at := hero.m.pos; enter(room); hero.m.pos = at; hero.begin("rest", 0.9); set_mode("rest"); say("The vow is kept. Progress saved."); Game.sfx("shrine")
			burst(Vector2(near.x, near.y - 50), Color(1.8, 1.2, 0.5), 26)
		"relic": Game.abilities[near.note] = true; relic = near.note; Game.sfx("relic"); burst(Vector2(near.x, near.y - 46), Color(1.9, 1.4, 0.6), 34); set_mode("relic")
		"vessel": Game.flags["vessel:" + room.name] = true; Game.max_hp += 1; Game.hp = Game.max_hp; say("A sealed vessel. Your life grows."); Game.sfx("relic"); burst(Vector2(near.x, near.y - 20), Color(1.9, 0.5, 0.5), 24)
		"urn": words = near.note; Game.flags["memory:" + room.name] = true; Game.sfx("shrine", 1.3); set_mode("read")
		"lever": Game.flags[near.note] = true; say("Far off, a gate grinds open."); Game.sfx("break", 0.7); shake = 5
		"door": set_mode("end")

# ---- blows

func swing() -> void: Game.sfx("slash", 1.0 if not hero.m.elara else 1.25)

func impact(freeze_frames: int, power: float) -> void: hold = freeze_frames / 60.0; shake = maxf(shake, power); hurt_glow = 0.8 if hero.act == "hurt" else hurt_glow

func strike(area: Rect2, damage: int, struck: Dictionary, strong: bool) -> void:
	for f in foes:
		if f.state != "dying" and not struck.has(f) and area.intersects(f.body()):
			struck[f] = true; f.hurt(damage, hero.m.pos.x, strong); Game.sfx("hit"); impact(5 if strong else 3, 4 if strong else 2)
			if hero.m.elara: Game.mana = minf(100, Game.mana + 12)
			if hero.act == "plunge": hero.m.vel.y = -260; hero.m.plunge = false; hero.act = ""

func parried(f: Foe) -> void:
	f.go("stagger", 1.3); Game.sfx("parry"); impact(9, 5); hero.safe_time = 0.4; Game.mana = minf(100, Game.mana + 25)
	burst(hero.m.pos + Vector2(hero.m.face * 24, -36), Color(2.4, 2.0, 1.2), 22)

func felled(f: Foe) -> void:
	impact(8, 6); burst(f.pos + Vector2(0, -36), Color(1.4, 0.9, 0.5), 30)
	if f.kind == "doctor":
		Game.flags["boss:doctor"] = true; room.sealed = false; bolts.clear(); say("His lantern gutters out. Something still breathes."); Game.sfx("relic", 0.7); shake = 12

func shoot(p: Vector2, v: Vector2, ours: bool, heavy := false) -> void: bolts.append({p = p, v = v, ours = ours, g = 420.0 if heavy else 0.0, t = 3.0})

func _bolts(dt: float) -> void:
	for b in bolts:
		b.v.y += b.g * dt; b.p += b.v * dt; b.t -= dt
		if randf() < 0.6: bits.append({p = b.p, v = Vector2(randf_range(-14, 14), randf_range(-14, 14)), t = 0.3, g = 0.0, c = _bolt_color(b), s = 1})
		if room.solid(floori(b.p.x / 20), floori(b.p.y / 20)) and b.p.y > 40: b.t = 0; burst(b.p, _bolt_color(b), 8)
		elif b.ours:
			for f in foes:
				if b.t > 0 and f.state != "dying" and f.body().has_point(b.p): f.hurt(3, b.p.x - b.v.x, false); b.t = 0; Game.sfx("hit", 1.3); impact(2, 2)
		elif hero.body().grow(3).has_point(b.p):
			if hero.act in ["light", "heavy"] and signf(b.p.x - hero.m.pos.x) == hero.m.face: b.t = 0; burst(b.p, _bolt_color(b), 10); Game.sfx("parry", 1.3)
			elif hero.harm(b.p.x - b.v.x * 0.1): b.t = 0; impact(3, 4)
	bolts = bolts.filter(func(b): return b.t > 0)

func _bolt_color(b: Dictionary) -> Color: return Color(0.5, 1.6, 2.2) if b.ours or b.g == 0.0 else Color(2.2, 1.1, 0.35)

func slam(p: Vector2) -> void: shake = 6; Game.sfx("break", 1.3); dust(p, 16); strike(Rect2(p.x - 60, p.y - 30, 120, 34), 3, hero.struck, true)
func broke() -> void: Game.sfx("break"); shake = 9; view.rebuild(); for i in 40: bits.append({p = hero.m.pos + Vector2(randf_range(-40, 40), randf_range(0, 40)), v = Vector2(randf_range(-90, 90), randf_range(-180, 20)), t = randf_range(0.5, 1.1), g = 600.0, c = Color(0.45, 0.4, 0.42), s = randi_range(2, 4)})
func spiked() -> void:
	if hero.dead: return
	Game.hp -= 1; Game.sfx("hurt"); impact(6, 7); hurt_glow = 1; hero.safe_time = 1.2; hero.act = ""
	hero.m.pos = hero.last_safe; hero.m.vel = Vector2.ZERO; hero.m.plunge = false; hero.m.dash = 0; darkness = 0.8
func exchanged() -> void:
	view.set_realm(hero.m.elara, hero.m.pos - Vector2(0, 24)); Game.sfx("swap", 1.0 if hero.m.elara else 0.8)
	burst(hero.m.pos + Vector2(0, -26), Color(0.5, 1.5, 2.0) if hero.m.elara else Color(2, 1.2, 0.5), 20)
func burst(p: Vector2, c: Color, n: int) -> void:
	for i in n: bits.append({p = p, v = Vector2.from_angle(randf() * TAU) * randf_range(20, 150), t = randf_range(0.2, 0.6), g = 240.0, c = c, s = randi_range(1, 2)})
func dust(p: Vector2, n: int) -> void:
	for i in n: bits.append({p = p + Vector2(randf_range(-10, 10), -1), v = Vector2(randf_range(-40, 40), randf_range(-30, -5)), t = randf_range(0.2, 0.45), g = 30.0, c = Color(0.5, 0.45, 0.45, 0.5), s = 2})
func number(p: Vector2, n: int, big: bool) -> void: numbers.append({p = p + Vector2(randf_range(-6, 6), 0), n = n, t = 0.7, big = big})

func _draw_over() -> void:
	for p in bits: over.draw_rect(Rect2(p.p.round(), Vector2(p.s, p.s)), Color(p.c, p.c.a * clampf(p.t * 4, 0, 1)))
	for b in bolts:
		var c := _bolt_color(b); var q: Vector2 = b.p.round(); var k := int(clock * 20) % 2
		over.draw_rect(Rect2(q - Vector2(4, 2), Vector2(8, 4)), c); over.draw_rect(Rect2(q - Vector2(2, 4 + k), Vector2(4, 8 + k)), c); over.draw_rect(Rect2(q - Vector2(1, 1), Vector2(3, 2)), Color(3, 3, 3))
	# things to pick up
	if room == null: return
	var y := roundf(sin(clock * 2.2) * 2)
	for th in room.things:
		if th.kind == "relic": _relic(th, th.note, y)
		elif th.kind == "vessel" and not taken(th): over.draw_texture(PIC.urn, Vector2(th.x - 9, th.y - 24), Color(1.6, 0.6, 0.6)); _halo(Vector2(th.x, th.y - 32 + y), Color(2, 0.5, 0.5))
		elif th.kind == "urn": over.draw_texture(PIC.urn, Vector2(th.x - 9, th.y - 24), Color(0.8, 0.75, 0.75) if not Game.flags.has("memory:" + room.name) else Color(0.4, 0.38, 0.4))
		elif th.kind == "lever": over.draw_texture(PIC.lever, Vector2(th.x - 11, th.y - 30), Color(0.8, 0.75, 0.75))
	if room.name == "Plague Doctor" and Game.flags.has("boss:doctor"): _relic({x = 320, y = 260}, "breath", y)

func _halo(p: Vector2, c: Color) -> void:
	over.draw_rect(Rect2(p - Vector2(2, 2), Vector2(4, 4)), c)
	for i in 4: over.draw_rect(Rect2((p + Vector2.from_angle(i * PI / 2 + clock) * 9).round(), Vector2(1, 1)), c)

func _relic(th: Dictionary, id: String, y: float) -> void:
	over.draw_texture(PIC.pedestal, Vector2(th.x - 18, th.y - 34), Color(0.75, 0.7, 0.75))
	if not Game.has(id): icon(over, id, Vector2(th.x, th.y - 50 + y)); _halo(Vector2(th.x, th.y - 50 + y) + Vector2(0, 0), Color(2.2, 1.8, 0.9, 0.5))

static func icon(n: CanvasItem, id: String, p: Vector2) -> void:
	var g := Color(1.9, 1.35, 0.5); var b := Color(0.6, 1.5, 2.0); p = p.round()
	match id:
		"ring":
			for i in 20:
				var a := i / 20.0 * TAU; n.draw_rect(Rect2((p + Vector2(-4, 0) + Vector2.from_angle(a) * 6).round(), Vector2(2, 2)), g); n.draw_rect(Rect2((p + Vector2(4, 0) + Vector2.from_angle(a) * 6).round(), Vector2(2, 2)), b)
		"plunge": n.draw_rect(Rect2(p + Vector2(-1, -12), Vector2(3, 18)), Color(1.6, 1.6, 1.7)); n.draw_rect(Rect2(p + Vector2(0, 6), Vector2(1, 4)), Color(1.6, 1.6, 1.7)); n.draw_rect(Rect2(p + Vector2(-6, -12), Vector2(13, 2)), g); n.draw_rect(Rect2(p + Vector2(-1, -18), Vector2(3, 6)), g)
		"mist":
			for i in 3: n.draw_rect(Rect2(p + Vector2(-10 + i * 3, -6 + i * 5), Vector2(16, 2)), b)
		"breath":
			for i in 2:
				for j in 6: n.draw_rect(Rect2(p + Vector2(-j - 1, -8 + i * 9 + j), Vector2(2, 2)), b); n.draw_rect(Rect2(p + Vector2(j, -8 + i * 9 + j), Vector2(2, 2)), g)
