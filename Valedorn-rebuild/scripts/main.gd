extends Node2D
## Runs the game: rooms, camera, combat results, shrines and screens.

const SHEETS := {fx_hit_spark = preload("res://art/fx_hit_spark.png"), fx_parry = preload("res://art/fx_parry.png"), fx_heavy_landing = preload("res://art/fx_heavy_landing.png")}
const RISE := {fx_hit_spark = 32, fx_parry = 40}   # these are drawn above their own footing
const PIC := {urn = preload("res://art/urn.png"), lever = preload("res://art/lever.png"), pedestal = preload("res://art/pedestal.png")}
var room: Room
var beloved: Beloved        # the other one, where they can stand together
var view: RoomView
var hero: Hero
var cam: Camera2D
var hud: Control
var post: ShaderMaterial
var over: Node2D            # sparks, bolts and numbers
var foes: Array[Foe] = []
var fallen: Array[Foe] = []
var bolts: Array = []
var bits: Array = []
var numbers: Array = []
var effects: Array = []     # short sprite effects from pixelfx
var blood: Array = []
var victim: Foe
var cut := 0
const FX := preload("res://art/fx.json")
const GORE := {pilgrim = Color("b8141f"), sister = Color("2f7f96"), doctor = Color("5a6b1c"), guard = Color("a8161c"), widow = Color("e07a2c"), reaper = Color("7a4a1c"), hushed = Color("8c1220"), hound = Color("8a1a18"), archer = Color("a01820"), unwed = Color("7fb0dc"), death = Color("cfdcee"), mother = Color("c22c38"), famine = Color("c98a2a"), general = Color("d9481e")}
var clock := 0.0
var hold := 0.0             # hit-stop
var closing := 0               # which ending is being told, 1 to 4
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
var songs := {}
var tale: Array = []        # the story pictures being shown
var leaf := 0
var speech: Array = []      # [who, line] pairs being spoken
const TITLE := ["Continue", "New vow", "Options", "Keys and buttons", "Quit"]
const PAUSE := ["Return", "Options", "Keys and buttons", "The Two Vows", "Leave for the title", "Quit the game"]
var came_from := "title"    # which menu the options were opened from
var lesson := ""            # what is being taught just now
var lesson_id := ""
var lesson_time := 0.0
var grief_time := 0.0
var motes: Array = []       # grief on its way to you
var acting: Foe = null      # the enemy whose turn it is
var ahead: Ahead
var awaiting := ""          # a tale to tell once a fallen Horseman is still

func _ready() -> void:
	ahead = Ahead.new(); add_child(ahead)
	hero = Hero.new(); hero.main = self; add_child(hero)
	cam = Camera2D.new(); cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT; add_child(cam); cam.make_current()
	over = Node2D.new(); over.z_index = 20; over.draw.connect(_draw_over); add_child(over)
	var am := CanvasItemMaterial.new(); am.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; over.material = am
	var l := CanvasLayer.new(); l.layer = 5; add_child(l)
	var c := ColorRect.new(); c.set_anchors_preset(Control.PRESET_FULL_RECT); c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	post = ShaderMaterial.new(); post.shader = Ahead.shader("post"); c.material = post; l.add_child(c)
	var h := CanvasLayer.new(); h.layer = 6; add_child(h)
	hud = load("res://scripts/hud.gd").new(); hud.main = self; hud.set_anchors_preset(Control.PRESET_FULL_RECT); h.add_child(hud)
	has_save = Game.read_save()
	if not has_save: Game.fresh()
	respawn(); mode = "title"
	# every effect is drawn once behind the title, so that none has to be made ready in the middle of a fight
	for n in ["water", "cloth", "layer", "layer!", "figure", "fog"]:
		var p := Sprite2D.new(); p.texture = PIC.urn; p.z_index = -60; p.position = cam_pos + Vector2(320, 180); var pm := ShaderMaterial.new(); pm.shader = Ahead.shader(n.trim_suffix("!"), n.ends_with("!")); p.material = pm; add_child(p)
		get_tree().create_timer(0.5).timeout.connect(p.queue_free)
	if DisplayServer.get_name() != "headless": Input.mouse_mode = Input.MOUSE_MODE_HIDDEN
	for n in ["chapel", "depths", "citadel", "battle", "fields", "silence", "cradle"]:
		var p := AudioStreamPlayer.new(); var w: AudioStreamOggVorbis = load("res://sound/music_%s.ogg" % n).duplicate(); w.loop = true
		p.stream = w; p.volume_db = -60; p.bus = "Music"; add_child(p); songs[n] = p

## Each part of the kingdom has its own piece; a boss has the last. They fade across one another.
func _music(dt: float) -> void:
	if DisplayServer.get_name() == "headless": return
	var want := "battle" if room.sealed else "cradle" if room.both() else "silence" if room.bg == "silence" else ("citadel" if room.theme == "iron" else ("fields" if room.theme == "wheat" else "depths" if room.theme in ["sanctuary", "roots"] else "chapel"))
	if mode in ["dead", "end"]: want = ""
	elif mode in ["choose", "fin"] or closing > 0: want = "cradle" if closing != 4 else "chapel"
	for n in songs:
		var p: AudioStreamPlayer = songs[n]; var to := (-9.0 if mode in ["play", "finish", "rest"] else -15.0) if n == want else -60.0
		if to > -60 and not p.playing: p.volume_db = -36; p.play()
		p.volume_db = move_toward(p.volume_db, to, dt * 22.0)
		if p.playing and p.volume_db <= -59: p.stop()

func start(new_game: bool) -> void:
	if new_game: Game.fresh()
	respawn(); set_mode("play"); banner_time = 3.0
	Game.playing = true; lesson = ""; motes.clear()
	if new_game: Game.flags["learning"] = true

## Every shot in the air near her burns away, and everything close is struck.
func starfall(p: Vector2) -> void:
	var c := p + Vector2(0, -26); Game.sfx("bolt", 0.6); Game.sfx("shrine", 1.6); shake = maxf(shake, 7)
	effects.append({n = "ring", p = c, way = 1.0, t = 0.0, wide = 130.0}); effects.append({n = "ring", p = c, way = 1.0, t = -0.08, wide = 96.0})
	burst(c, Color(0.6, 1.7, 2.3), 40)
	for b in bolts: if not b.ours and b.p.distance_to(c) < 140: b.t = 0; burst(b.p, _bolt_color(b), 6)
	strike(Rect2(p.x - 125, p.y - 100, 250, 110), 7, hero.struck, true)

func last_breath() -> void:
	if Game.hp > 0 or Game.spared or not Game.vow("breath"): return
	Game.hp = 1; Game.spared = true; say("One breath is given back."); Game.sfx("relic", 0.8); burst(hero.m.pos + Vector2(0, -26), Color(1.0, 1.7, 2.2), 30)

func tell(id: String) -> void: tale = Story.TALES[id]; leaf = 0; set_mode("tale")
func speak(lines: Array) -> void: speech = lines; leaf = 0; set_mode("talk")

## Written down at once: nothing that has been won can be lost by closing the game.
func keep() -> void: Game.write_save(); has_save = true

func set_mode(m: String) -> void: mode = m; mode_time = 0.0; choice = 0
func say(s: String) -> void: toast = s; toast_time = 5.0

func respawn() -> void:
	Game.hp = Game.max_hp; Game.flasks = Game.max_flasks; Game.mana = 100; Game.spared = false
	awaiting = ""; hero.dead = false; hero.act = ""; hero.m = Motor.new(); hero.m.elara = bool(Game.home.elara) and Game.has("ring")
	hero.m.pos = Vector2(Game.home.x, Game.home.y); hero.safe_time = 0; hero.last_safe = hero.m.pos; hero.skin()
	enter(Game.find(Game.home.room)); darkness = 1.0

func enter(r: Room) -> void:
	if room: room.sealed = false
	room = r
	if view: view.queue_free()
	for f in foes: if is_instance_valid(f): f.queue_free()
	foes.clear(); fallen.clear(); bolts.clear(); blood.clear(); wicks.clear(); effects.clear()
	view = RoomView.new(); add_child(view); move_child(view, 0); view.setup(r, hero.m.elara)
	for th in r.things:
		if th.kind in Foe.INFO and not Game.flags.has("boss:" + th.kind):
			var f: Foe
			match th.kind:
				"doctor": f = Doctor.new()
				"general": f = General.new()
				"guard": f = Guard.new()
				"reaper": f = Reaper.new()
				"famine": f = Famine.new()
				"hushed": f = Hushed.new()
				"death": f = Death.new()
				"mother": f = Mother.new()
				"hound": f = Hound.new()
				"archer": f = Arbalest.new()
				"unwed": f = Unwed.new()
				_: f = Foe.new()
			view.add_child(f); f.setup(th.kind, Vector2(th.x, th.y), self); foes.append(f); f.world = {"living": 0, "dead": 1}.get(th.note, 0 if th.kind == "unwed" else -1)
	if beloved: beloved.queue_free(); beloved = null
	if r.both(): beloved = Beloved.new(); add_child(beloved); beloved.setup(self)
	banner_time = 2.6
	cam_pos = _cam_goal(); _place_cam(); ahead.look(r)

func _cam_goal() -> Vector2:
	var s := room.size()
	return Vector2(clampf(hero.m.pos.x - 320 + look, 0, s.x - 640), clampf(hero.m.pos.y - 215, 0, s.y - 360))

var cam_was := Vector2.ZERO
var cam_gap := Vector2.ZERO
func _place_cam() -> void:
	var j := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * (shake if Game.shaking else 0.0)
	# while the picture travels with the hero, the two move by whole pixels together, or the hero would tremble against the screen
	var at := cam_pos.round(); var me := hero.m.pos.round()
	for a in 2:
		if absf(cam_pos[a] - cam_was[a]) > 0.2 and absf(cam_pos[a] - hero.m.pos[a] - cam_gap[a]) < 0.8: at[a] = me[a] + cam_gap[a]
		cam_gap[a] = at[a] - me[a]
	cam_was = cam_pos; cam.position = at + j.round(); view.follow(at, hero.m.pos)

func _physics_process(dt: float) -> void:
	clock += dt; mode_time += dt; banner_time -= dt; toast_time -= dt
	darkness = move_toward(darkness, 1.0 if mode == "dead" and mode_time > 1.6 else 0.0, dt * 2.0); hurt_glow = move_toward(hurt_glow, 0, dt * 1.6); shake = move_toward(shake, 0, dt * 22)
	post.set_shader_parameter("bloom", 1.0 if Game.fx[3] else 0.0); post.set_shader_parameter("dark", darkness)
	post.set_shader_parameter("hurt", hurt_glow + (0.35 if Game.hp <= 1 and mode == "play" else 0.0))
	post.set_shader_parameter("grade", Vector3(0.98, 1.0, 1.03) if hero.m.elara else Vector3(1.02, 1.0, 0.98))
	for p in bits: p.v.y += p.g * dt; p.p += p.v * dt; p.t -= dt
	bits = bits.filter(func(p): return p.t > 0)
	_drops(dt)
	for e in effects: e.t += dt
	effects = effects.filter(func(e): return e.t < (0.34 if e.n in ["crack", "ring"] else FX.data[e.n].count / 30.0))
	for n in numbers: n.p.y -= 26 * dt; n.t -= dt
	numbers = numbers.filter(func(n): return n.t > 0)
	if randf() < 0.12: bits.append({p = cam_pos + Vector2(randf() * 640, 360), v = Vector2(randf_range(-8, 8), randf_range(-30, -12)), t = 6.0, g = 0.0, c = Color(1.2, 0.6, 0.25, 0.7) if not hero.m.elara else Color(0.3, 0.9, 1.2, 0.7), s = 1})
	match mode:
		"play": _play(dt)
		"dead":
			hero.age += dt
			if mode_time > 2.2:
				var other := not hero.m.elara; respawn(); set_mode("play")
				if Game.has("ring"):   # one falls silent and the other gets up
					hero.m.elara = other; hero.skin(); view.set_realm(other, Vector2.ZERO, true); say("One breath returns. The other falls silent.")
		"finish": _finishing(dt)
		"rest":
			if mode_time > 0.9:
				set_mode("play")
				if Game.affords(): set_mode("offer")
				if Game.has("ring") and Story.SHRINES.has(room.name) and not Game.flags.has("said:" + room.name): Game.flags["said:" + room.name] = true; speak(Story.SHRINES[room.name])
		_: _menus()
	_music(dt); hero.show_frame(dt)
	if beloved: beloved.tick(dt)
	_place_cam(); over.queue_redraw(); hud.queue_redraw()

func _menus() -> void:
	var go := Input.is_action_just_pressed("jump") or Input.is_action_just_pressed("use") or Input.is_action_just_pressed("light")
	match mode:
		"title":
			var n := 5 if has_save else 4; _pick(n)
			if go and mode_time > 0.3:
				match choice + 5 - n:
					0: start(false)
					1: if has_save: set_mode("anew")
					2: came_from = "title"; set_mode("options")
					3: came_from = "title"; set_mode("controls")
					4: get_tree().quit()
				if choice == 0 and not has_save and mode == "title": _begin()
		"anew":
			_pick(2)
			if Input.is_action_just_pressed("pause") or (go and choice == 0 and mode_time > 0.2): set_mode("title")
			elif go and mode_time > 0.2: _begin()
		"options":
			var o := options(); _pick(o.size()); var d := int(Input.is_action_just_pressed("right")) - int(Input.is_action_just_pressed("left"))
			if d != 0 or go: _option(choice, d if d != 0 else 1, go and d == 0)
			if Input.is_action_just_pressed("pause"): Game.write_settings(); var c := came_from; set_mode(c); choice = 1 if c == "pause" else (2 if has_save else 1)
		"controls":
			if Game.waiting != "": return
			_pick(Game.DOES.size() + 1)
			if go and mode_time > 0.2:
				if choice < Game.DOES.size(): Game.waiting = Game.DOES.keys()[choice]; mode_time = 0.0
				else: Game.keys = Game.KEYS.duplicate(); Game.pads = Game.PADS.duplicate(); Game.bind(); Game.write_settings()
			if Input.is_action_just_pressed("pause"): var c := came_from; set_mode(c); choice = 2 if c == "pause" else (3 if has_save else 2)
		"offer":
			_pick(Game.GIFTS.size())
			if go and mode_time > 0.25: Game.sfx("relic", 1.2) if Game.give(choice) else Game.sfx("land")
			if Input.is_action_just_pressed("pause"): set_mode("play")
		"tale", "talk":
			var all: Array = tale if mode == "tale" else speech; var kept := mode
			if Input.is_action_just_pressed("pause"): leaf = all.size(); mode_time = 1.0
			elif go and mode_time > (0.5 if mode == "tale" else 0.15): leaf += 1; mode_time = 0.0
			if leaf >= all.size() and kept == "tale" and closing > 0: leaf = 0; set_mode("fin"); return
			if leaf >= all.size() and kept == "tale" and Room.unlocked() and not Game.flags.has("said:door"): Game.flags["said:door"] = true; say("High in the Belfry, a door swings open.")
			if leaf >= all.size(): leaf = 0; set_mode("play"); darkness = 1.0 if kept == "tale" else 0.0; banner_time = 3.0 if kept == "tale" else 0.0
		"vows":
			if Input.is_action_just_pressed("left"): choice = choice / 4 * 4 + (choice + 3) % 4
			if Input.is_action_just_pressed("right"): choice = choice / 4 * 4 + (choice + 1) % 4
			if Input.is_action_just_pressed("up") or Input.is_action_just_pressed("down"): choice = (choice + 4) % 8
			if go: Game.sfx("shrine", 1.3) if Game.swear(choice) else Game.sfx("land")
			if Input.is_action_just_pressed("vows") or Input.is_action_just_pressed("pause"): set_mode("play")
		"map": if Input.is_action_just_pressed("map") or Input.is_action_just_pressed("pause"): set_mode("play")
		"pause":
			_pick(PAUSE.size())
			if Input.is_action_just_pressed("pause"): set_mode("play"); return
			if go and mode_time > 0.15:
				match choice:
					0: set_mode("play")
					1: came_from = "pause"; set_mode("options")
					2: came_from = "pause"; set_mode("controls")
					3: set_mode("vows")
					4: keep(); Game.playing = false; respawn(); set_mode("title")
					5: keep(); get_tree().quit()
		"choose":
			var n := 4 if Game.remembers() else 3
			if Input.is_action_just_pressed("down"): choice = (choice + 1) % n
			if Input.is_action_just_pressed("up"): choice = (choice + n - 1) % n
			if Input.is_action_just_pressed("pause"): set_mode("play")
			elif go and mode_time > 0.6: closing = choice + 1; Game.flags["ending:%d" % closing] = true; keep(); Game.sfx("relic", 0.6); tell("end%d" % closing)
		"fin": if go and mode_time > 2.0: closing = 0; respawn(); set_mode("title")
		"relic", "read", "end": if go and mode_time > 0.5: set_mode("play")

func _pick(n: int) -> void:
	if Input.is_action_just_pressed("down"): choice = (choice + 1) % n; Game.sfx("land", 1.6)
	if Input.is_action_just_pressed("up"): choice = (choice + n - 1) % n; Game.sfx("land", 1.6)
func _begin() -> void: start(true); tell("prologue")

## Each line: its name, and either how loud or whether it is on.
func options() -> Array:
	var l := [["Music", Game.music], ["Sounds", Game.effects], ["Full screen", "On" if Game._full() else "Off"], ["Screen shake", "On" if Game.shaking else "Off"]]
	for i in Game.EFFECTS.size(): l.append([Game.EFFECTS[i], "On" if Game.fx[i] else "Off"])
	l.append(["All of the lighting", "Off" if Game.fx.has(false) else "On"]); return l
func _option(i: int, d: int, press: bool) -> void:
	match i:
		0: if not press: Game.music = clampi(Game.music + d, 0, 10); Game.hear()
		1: if not press: Game.effects = clampi(Game.effects + d, 0, 10); Game.hear(); Game.sfx("hit")
		2: Game.fullscreen(not Game._full())
		3: Game.shaking = not Game.shaking
		_: toggle(i - 4)

## The last line switches everything at once.
func toggle(i: int) -> void:
	if i < Game.fx.size(): Game.fx[i] = not Game.fx[i]
	else: var on: bool = Game.fx.has(false); Game.fx.fill(on)
	view.refresh(); hero.skin()
	for f in foes: if is_instance_valid(f): f.mat.set_shader_parameter("rim", 0.8 if Game.fx[5] else 0.0)

func _play(dt: float) -> void:
	ahead.walker = hero.m.pos
	if hold > 0: hold -= dt; hero.listen(); return
	if Input.is_action_just_pressed("map"): set_mode("map"); return
	if Input.is_action_just_pressed("vows"): set_mode("vows"); return
	if Input.is_action_just_pressed("pause"): set_mode("pause"); return
	var from_x := hero.m.pos.x
	hero.tick(dt, room); _bodies(from_x, dt)
	var n: Room = Game.cross(hero.m, room)
	if n != room: hero.last_safe = hero.m.pos; enter(n); hero.ghosts.clear(); keep()
	var s := room.size(); var mid := hero.m.pos - Vector2(0, 23)
	if mid.x < 4 or mid.x > s.x - 4: hero.m.pos.x = clampf(hero.m.pos.x, 4, s.x - 4) if not Game.by_cell.has(room.cell + Vector2i(floori((mid.x + signf(mid.x - 100) * 8) / 640), floori(mid.y / 360))) else hero.m.pos.x
	Game.visited[_cell_key()] = true
	for f in fallen:
		if is_instance_valid(f): f.clock -= dt; f.t += dt; if f.clock <= 0: f.queue_free()
	fallen = fallen.filter(func(f): return is_instance_valid(f) and not f.is_queued_for_deletion())
	for f in foes:
		if is_instance_valid(f):
			var was := f.pos; hero.untouched = f.absent(); acting = f; f.tick(dt, room, hero); f.carry(dt, room); hero.untouched = false; acting = null
			if _meet(f) and absf(was.x - hero.m.pos.x) >= _room_for(f) - 0.5 and not f.rushing(): f.pos = was; f.pace = 0.0      # he stops in front of you, not inside you
	for i in foes.size():
		for j in i:
			var a := foes[i]; var b := foes[j]
			if is_instance_valid(a) and is_instance_valid(b) and a.state == "chase" and b.state == "chase" and not a.floats and not b.floats and absf(a.pos.y - b.pos.y) < 30 and absf(a.pos.x - b.pos.x) < a.core() + b.core() + 4: var way := 1.0 if a.pos.x >= b.pos.x else -1.0; a._move(way * 34 * dt, room); b._move(-way * 34 * dt, room)
	for f in foes: if is_instance_valid(f) and f.state == "dying": fallen.append(f)
	foes = foes.filter(func(f): return is_instance_valid(f) and f.state != "dying")
	_vents(dt); _wicks(dt)
	if awaiting != "" and fallen.is_empty(): var a := awaiting; awaiting = ""; tell(a); return
	var boss: Foe = null
	for f in foes: if f.boss: boss = f
	if boss and hero.m.pos.x > 90 and hero.m.pos.x < room.size().x - 70 and not room.sealed: room.sealed = true; say(Story.GREET[boss.kind]); Game.sfx("break", 0.8)
	_bolts(dt); _nearby(); _teach(dt); _motes(dt)
	if beloved and not Game.flags.has("said:reunion"): Game.flags["said:reunion"] = true; speak(Story.REUNION); return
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
		"cache": return Game.flags.has("cache:" + room.name)
		"lever": return Game.flags.has(th.note)
		"hint": return room.name == "Tree of Vows" and Game.has("breath" if "branches" in th.note else "mist")
	return false

func _nearby() -> void:
	near = {}
	for th in room.things:
		if th.kind in ["shrine", "relic", "vessel", "cache", "urn", "lever", "door", "stair", "hint", "talk"] and absf(th.x - hero.m.pos.x) < (50 if th.kind == "hint" else 28) and absf(th.y - hero.m.pos.y) < 36 and not taken(th) and (th.kind != "hint" or near.is_empty()): near = th
	if near.get("kind", "") == "stair" and not Game.flags.has("boss:mother" if room.name == "The Cradle" else "boss:death"): near = {}
	if Game.flags.has("boss:doctor") and room.name == "Plague Doctor" and not Game.has("breath") and absf(hero.m.pos.x - 320) < 30: near = {kind = "relic", note = "breath", x = 320, y = 260}
	if near.is_empty() or near.kind == "hint" or not Input.is_action_just_pressed("use") or not hero.m.grounded: return
	match near.kind:
		"shrine":
			Game.home = {room = room.name, x = near.x, y = near.y, elara = hero.m.elara}
			Game.hp = Game.max_hp; Game.flasks = Game.max_flasks; Game.mana = 100; Game.spared = false; keep()
			var at := hero.m.pos; enter(room); hero.m.pos = at; hero.begin("rest", 0.9); set_mode("rest"); say("The vow is kept. Progress saved."); Game.sfx("shrine")
			burst(Vector2(near.x, near.y - 50), Color(1.8, 1.2, 0.5), 26)
		"relic": Game.abilities[near.note] = true; keep(); relic = near.note; Game.sfx("relic"); burst(Vector2(near.x, near.y - 46), Color(1.9, 1.4, 0.6), 34); set_mode("relic")
		"cache":
			Game.flags["cache:" + room.name] = true; keep(); Game.sfx("relic", 1.2); var n := int(near.note); say("Coins laid out for the ferryman.   %d grief" % n)
			for i in 15: motes.append({p = Vector2(near.x + randf_range(-9, 9), near.y - 12), v = Vector2(randf_range(-110, 110), randf_range(-190, -60)), t = 0.0, n = n / 15 + int(i < n % 15)})
		"vessel": Game.flags["vessel:" + room.name] = true; Game.max_hp += 1; Game.hp = Game.max_hp; keep(); say("A sealed vessel. Your life grows."); Game.sfx("relic"); burst(Vector2(near.x, near.y - 20), Color(1.9, 0.5, 0.5), 24)
		"urn":
			if not Game.flags.has("memory:" + room.name): say("A memory kept. One point for the Two Vows   ( {vows} )")
			words = near.note; Game.flags["memory:" + room.name] = true; keep(); Game.sfx("shrine", 1.3); set_mode("read")
		"lever": Game.flags[near.note] = true; keep(); say("Far off, a gate grinds open."); Game.sfx("break", 0.7); shake = 5
		"door":
			if not Room.unlocked() and room.name == "Belfry": set_mode("end"); return
			travel("door")
		"stair":
			if room.name == "The Cradle": set_mode("choose")
			else: travel("stair")
		"talk": hero.m.face = 1 if near.x > hero.m.pos.x else -1; var w: Array = Story.TALKS[near.note]; speak(w[1].map(func(l): return [w[0], l]))

func travel(kind: String) -> void:
	var to: Array = Room.way(room.name, kind); Game.sfx("break", 0.45); hero.m.pos = to[1]; hero.m.vel = Vector2.ZERO; hero.last_safe = to[1]; look = 0.0; enter(Game.find(to[0])); hero.ghosts.clear(); darkness = 1.0; keep()

# ---- the first lessons

const LESSONS := [["move", "{walk}   Walk"], ["jump", "{jump}   Jump"], ["light", "{light}   Strike, three in a row"], ["parry", "{parry}   Parry, just as the blow falls"], ["dash", "{dash}   Roll through danger"], ["flask", "{flask}   Drink a flask"], ["heavy", "{heavy}   Heavy strike"], ["below", "In the air, {down} and {light}   Strike below, and be thrown back up"], ["above", "{up} and {light}   Strike above"], ["map", "{map}   Map"]]
## The way out of the first rooms, told step by step until West Walk has been reached.
func _guide() -> String:
	if Game.visited.has("6,3") or not room.name in ["First Vow", "Broken Bridge", "Burial Vault"]: return ""
	var p := hero.m.pos
	if not Game.has("ring"):
		if room.name == "Burial Vault": return "Step off to the right, and drop further down" if p.y < 280 else "Take the ring from the pedestal, on the right"
		if room.name == "Broken Bridge" and p.y > 300: return "Step off to the right, and drop further down"
		if room.name == "Broken Bridge": return "Drop down into the gap" if p.x < 460 else "Go back, and drop down into the gap"
		return "Go right, to Broken Bridge" if Game.flags.has("taught:move") and p.x < 560 else ""
	if room.name == "First Vow": return "Go right, to Broken Bridge"
	if not hero.m.grounded: return lesson if lesson_id == "guide" else ""
	var under := room.at(floori(p.x / 20), floori((p.y + 2) / 20)); var she: bool = hero.m.elara
	if room.name == "Broken Bridge" and under == "#" and p.x > 1090: return "Go right, to West Walk"
	if room.name == "Burial Vault" and under == "#": return "{swap}   Become Caelen. Gold ledges hold only him" if she else "Jump up to the gold ledge. Gold holds Caelen"
	if she and under == "#": return "Jump to the blue ledge. Blue holds Elara"
	return "{jump}, then {swap} in the air:   gold ledges hold only Caelen" if she else "{jump}, then {swap} in the air:   blue ledges hold only Elara"
func _teach(dt: float) -> void:
	var g := _guide()
	if g != "":
		if lesson_id != "guide": lesson_time = 0.0
		lesson = g; lesson_id = "guide"; lesson_time += dt
		if Game.has("ring") and not room.both(): view.beckon("c" if hero.m.elara else "e", 0.65 + 0.3 * sin(clock * 6.0))      # the ledge to change for
		return
	if lesson_id == "guide": lesson = ""; lesson_id = ""
	if not Game.flags.has("learning"): return
	var close := false; var warned := false
	for f in foes: if is_instance_valid(f) and absf(f.pos.x - hero.m.pos.x) < 150 and absf(f.pos.y - hero.m.pos.y) < 60: close = true; warned = warned or f.state == "windup"
	var done := {move = absf(hero.m.vel.x) > 60, jump = not hero.m.grounded and hero.m.vel.y < 0, light = hero.act == "light", parry = hero.act == "parry", dash = hero.rolling(), flask = hero.act == "drink", heavy = hero.act == "heavy", map = mode == "map", below = hero.act == "light" and hero.aim == "down", above = hero.act == "light" and hero.aim == "up"}
	var due := {move = true, jump = hero.m.pos.x > 560 or room.name != "First Vow", light = close, parry = close and warned, dash = close and Game.flags.has("taught:parry"), flask = Game.hp <= Game.max_hp - 2 and Game.flasks > 0, heavy = close and Game.flags.has("taught:dash"), below = close and Game.flags.has("taught:heavy"), above = close and Game.flags.has("taught:below"), map = Game.visited.size() > 4 and not close}
	for l in LESSONS: if done[l[0]] and not Game.flags.has("taught:" + l[0]) and (due[l[0]] or l[0] == lesson_id): Game.flags["taught:" + l[0]] = true; if lesson_id == l[0]: lesson = ""; lesson_id = ""
	if lesson != "":
		lesson_time += dt
		if lesson_time > 14.0 or (lesson_id in ["light", "parry", "dash", "heavy", "below", "above"] and not close): lesson = ""; if lesson_time > 14.0: Game.flags["taught:" + lesson_id] = true; lesson_id = ""
		return
	for l in LESSONS: if due[l[0]] and not Game.flags.has("taught:" + l[0]): lesson = l[1]; lesson_id = l[0]; lesson_time = 0.0; return

# ---- grief

func leave(f: Foe, more := 1.0) -> void:
	var n := roundi(Game.LEFT.get(f.kind, 0) * more); var parts := clampi(n / 3, 1, 14)
	if n <= 0: return
	for i in parts: motes.append({p = f.pos + Vector2(randf_range(-14, 14), randf_range(-46, -14)), v = Vector2(randf_range(-90, 90), randf_range(-150, -30)), t = 0.0, n = n / parts + (1 if i < n % parts else 0)})
func _motes(dt: float) -> void:
	grief_time -= dt; var to := hero.m.pos + Vector2(0, -26)
	for q in motes:
		q.t += dt
		if q.t > 0.45: q.v = q.v.lerp((to - q.p).normalized() * (240.0 + q.t * 260.0), 1.0 - exp(-9.0 * dt))
		else: q.v *= 1.0 - 2.5 * dt
		q.p += q.v * dt
		if q.t > 0.45 and q.p.distance_to(to) < 14 or q.t > 3.0: Game.grief += q.n; q.n = 0; grief_time = 0.8; Game.sfx("shrine", 2.2)
	motes = motes.filter(func(q): return q.n > 0)

# ---- bodies

func _room_for(f: Foe) -> float: return f.core() + 14.0
func _meet(f: Foe) -> bool:
	return f.firm() and hero.m.dash <= 0.0 and not hero.m.reel and absf(f.pos.x - hero.m.pos.x) < _room_for(f) and hero.m.pos.y > f.pos.y - f.body().size.y * 0.85 and hero.m.pos.y - 44 < f.pos.y
## Nobody walks through anybody. Coming from outside he stops short; if a roll or a fall ends inside, he is eased out.
func _bodies(from_x: float, dt: float) -> void:
	for f in foes:
		if not is_instance_valid(f) or not _meet(f): continue
		var gap := _room_for(f); var side := signf(from_x - f.pos.x) if absf(from_x - f.pos.x) > 0.5 else -float(hero.m.face); var x0 := hero.m.pos.x
		if absf(from_x - f.pos.x) >= gap - 0.5: hero.m.shove(f.pos.x + side * gap - x0, room); hero.m.vel.x = 0.0 if hero.m.vel.x * side < 0.0 else hero.m.vel.x
		else:
			hero.m.shove(side * minf((150.0 if hero.m.grounded else 220.0) * dt, gap - absf(x0 - f.pos.x)), room)
			if absf(hero.m.pos.x - x0) < 0.1 and not f.boss: f._walk(-side * 90.0 * dt, room)

# ---- blows

func swing() -> void:
	if beloved: beloved.answer()
	Game.sfx("slash", 1.0 if not hero.m.elara else 1.25)

func impact(freeze_frames: int, power: float) -> void: hold = freeze_frames / 60.0; shake = maxf(shake, power); hurt_glow = 0.8 if hero.act == "hurt" else hurt_glow

var over_edge := 0.0        # a keener blade adds a sixth to every blow; the part that is less than one is kept for the next
func _edge(n: int) -> int: over_edge += n * Game.step_of("blade") / 6.0; var more := int(over_edge); over_edge -= more; return n + more

func strike(area: Rect2, damage: int, struck: Dictionary, strong: bool) -> void:
	if not struck.has("wick"): struck["wick"] = true; light_wick(area, hero.m.elara)
	for f in foes:
		if f.absent() and not struck.has(f) and area.intersects(f.body()): struck[f] = true; burst(f.pos + Vector2(0, -34), Color(1.5, 1.2, 0.6, 0.7) if f.world == 0 else Color(0.6, 1.1, 1.5, 0.7), 5); _hint_world()
		if f.state != "dying" and not struck.has(f) and area.intersects(f.body()):
			struck[f] = true; f.hurt(_edge(damage), hero.m.pos.x, strong); Game.sfx("hit"); impact(5 if strong else 3, 4 if strong else 2)
			if hero.m.elara: Game.mana = minf(100, Game.mana + 12)
			if hero.act == "plunge": hero.m.vel.y = -260; hero.m.plunge = false; hero.act = ""
	if beloved and beloved.bound > 0.0 and not struck.has(beloved) and area.intersects(beloved.box()): struck[beloved] = true; beloved.cut()

## The first time a blow goes through one of them, say why.
func _hint_world() -> void:
	if not Game.flags.has("taught:world"): Game.flags["taught:world"] = true; say("Your blade finds nothing. This one stands in the other world.")

func parried(f: Foe) -> void:
	if hero.untouched: return
	f.go("kneel", 1.5 if f.boss and f.hp > Foe.WEAK else 2.6); play_fx("fx_parry", hero.m.pos + Vector2(hero.m.face * 26, -36), hero.m.face); Game.sfx("parry"); impact(9, 5); hero.safe_time = 0.4; hero.blink = false; hero.span = minf(hero.span, hero.age + 0.1); Game.mana = minf(100, Game.mana + (45 if Game.vow("kindling") else 15))
	if Game.vow("mercy"): Game.hp = mini(Game.max_hp, Game.hp + 1)
	burst(hero.m.pos + Vector2(hero.m.face * 24, -36), Color(2.4, 2.0, 1.2), 22)

func felled(f: Foe) -> void:
	leave(f, 1.5 if mode == "finish" else 1.0)
	impact(8, 6); spray(f.pos + Vector2(0, -34), signf(f.pos.x - hero.m.pos.x), 34, f.kind)
	if f.boss:
		f.quiet()
		Game.flags["boss:" + f.kind] = true; room.sealed = false; bolts.clear(); view.rebuild(); say(Foe.INFO[f.kind].last); awaiting = f.kind; if f.kind == "famine": Game.max_hp += 1; Game.hp = Game.max_hp
		Game.flasks = Game.max_flasks; Game.sfx("relic", 0.7); shake = 12; keep()

func shoot(p: Vector2, v: Vector2, ours: bool, heavy := false, hot := false) -> void: bolts.append({p = p, v = v, ours = ours, back = false, g = 420.0 if heavy else 0.0, t = 3.0, hot = hot, quarrel = false, world = acting.world if acting != null and not ours else -1})

func _bolts(dt: float) -> void:
	for b in bolts:
		b.v.y += b.g * dt; b.p += b.v * dt; b.t -= dt
		if randf() < 0.6: bits.append({p = b.p, v = Vector2(randf_range(-14, 14), randf_range(-14, 14)), t = 0.3, g = 0.0, c = _bolt_color(b), s = 1})
		if b.ours and not b.back: light_wick(Rect2(b.p - Vector2(4, 4), Vector2(8, 8)), true)
		if room.deep(b.p) and b.p.y > 40: b.t = 0; burst(b.p, _bolt_color(b), 8)
		elif b.ours:
			if beloved and beloved.bound > 0.0 and beloved.box().has_point(b.p): beloved.cut(); b.t = 0
			for f in foes:
				if b.t > 0 and f.state != "dying" and not f.absent() and f.body().has_point(b.p): f.hurt(5 if Game.vow("cold") else 3, b.p.x - b.v.x, false); b.t = 0; if b.back and (f.floats or f.kind == "archer") and f.state != "dying": f.go("kneel", 2.6)
				if b.t <= 0: Game.sfx("hit", 1.3); impact(2, 2)
		elif _swinging() and b.v.x * hero.m.face < 0 and hero.reach().grow(5).has_point(b.p):
			burst(b.p, _bolt_color(b), 10); Game.sfx("parry", 1.3)
			if b.g == 0.0: b.ours = true; b.back = true; b.v = _homeward(b.p); b.t = 2.0; impact(4, 3)   # her fire goes home
			else: b.t = 0
		elif b.world >= 0 and hero.m.elara != (b.world == 1): pass
		elif hero.body().grow(1).has_point(b.p) and hero.harm(b.p.x - b.v.x * 0.1): b.t = 0; impact(3, 4)
	bolts = bolts.filter(func(b): return b.t > 0)

## Flame bursts from floor grates on a steady beat: a hiss, a column of fire, then rest.
func vent_state(th: Dictionary) -> float: return fposmod(clock + float(th.note), 2.8)
func _vents(_dt: float) -> void:
	for th in room.things:
		if th.kind != "vent": continue
		var u := vent_state(th)
		if u > 1.7 and u < 2.6 and Rect2(th.x - 15, th.y - 84, 30, 84).intersects(hero.body()) and hero.harm(th.x + 0.1): impact(2, 3)

## Candles that only one of them can light. When every one in the room burns at once, the gate opens; they do not burn for long.
var wicks := {}             # which are lit, and how much longer they will burn
func burning(th: Dictionary) -> float: return 1.0 if Game.flags.has("wick:" + room.name) else wicks.get(th.x * 10000 + th.y, 0.0) / _burns(th)
func _burns(th: Dictionary) -> float: var p: PackedStringArray = th.note.split(" "); return float(p[1]) if p.size() > 1 else 9.0
func light_wick(area: Rect2, dead: bool) -> void:
	if Game.flags.has("wick:" + room.name): return
	for th in room.things:
		if th.kind != "wick" or not area.intersects(Rect2(th.x - 9, th.y - 58, 18, 58)) or wicks.get(th.x * 10000 + th.y, 0.0) > _burns(th) - 0.4: continue
		if th.note.begins_with("dead") != dead: burst(Vector2(th.x, th.y - 52), Color(0.6, 0.6, 0.7, 0.8), 4); continue
		wicks[th.x * 10000 + th.y] = _burns(th); Game.sfx("wick", 0.8 if not dead else 1.2); burst(Vector2(th.x, th.y - 54), Color(0.6, 1.6, 2.2) if dead else Color(2.2, 1.5, 0.5), 16)
		if room.things.all(func(q): return q.kind != "wick" or wicks.get(q.x * 10000 + q.y, 0.0) > 0.0): Game.flags["wick:" + room.name] = true; keep(); Game.sfx("break", 0.6); shake = 6; view.rebuild(); say("Both flames burn. Something heavy lifts.")
func _wicks(dt: float) -> void:
	for k in wicks.keys():
		wicks[k] -= dt
		if wicks[k] <= 0.0: wicks.erase(k); if not Game.flags.has("wick:" + room.name): Game.sfx("land", 1.8)

func _swinging() -> bool: return hero.act in ["light", "heavy"] and hero.age > 0.04 and hero.age < hero.span * 0.75

## A struck bolt flies back to the nearest Sister ahead.
func _homeward(p: Vector2) -> Vector2:
	var best := Vector2(hero.m.face * 330, 0); var near_by := 460.0
	for f in foes:
		var to: Vector2 = f.pos + Vector2(0, -44) - p
		if (f.floats or f.kind == "archer") and not f.absent() and to.x * hero.m.face > 0 and to.length() < near_by: near_by = to.length(); best = to.normalized() * 350
	return best

func _bolt_color(b: Dictionary) -> Color: return Color(0.5, 1.6, 2.2) if (b.ours or b.g == 0.0) and not b.hot else Color(2.2, 1.1, 0.35)

## Caelen's heavy blow splits the floor ahead of him.
func quake(p: Vector2, way: int) -> void:
	shake = maxf(shake, 6); Game.sfx("break", 1.2); play_fx("fx_heavy_landing", p + Vector2(way * 34, 0), way)
	for i in 5: effects.append({n = "crack", p = p + Vector2(way * (34 + i * 20), 0), way = way, t = -i * 0.035})
	strike(Rect2(p.x + (20 if way > 0 else -140), p.y - 26, 120, 30), 5 if Game.vow("oath") else 3, {}, true)

## Elara's heavy blow is a ring of cold fire, on both sides at once.
func ring(p: Vector2) -> void: Game.sfx("bolt", 0.8); effects.append({n = "ring", p = p + Vector2(0, -26), way = 1.0, t = 0.0}); strike(Rect2(p.x - 68, p.y - 62, 136, 66), 4, hero.struck, true)

func slam(p: Vector2) -> void: play_fx("fx_heavy_landing", p, 1); shake = 6; Game.sfx("break", 1.3); dust(p, 16); var w := 125 if Game.vow("after") else 60; strike(Rect2(p.x - w, p.y - 30, w * 2, 34), 3, hero.struck, true); if w > 60: for i in 8: effects.append({n = "crack", p = p + Vector2((i / 2 * 26 + 34) * (1 if i % 2 else -1), 0), way = 1 if i % 2 else -1, t = -(i / 2) * 0.04})
func broke() -> void: Game.sfx("break"); keep(); shake = 9; view.rebuild(); for i in 40: bits.append({p = hero.m.pos + Vector2(randf_range(-40, 40), randf_range(0, 40)), v = Vector2(randf_range(-90, 90), randf_range(-180, 20)), t = randf_range(0.5, 1.1), g = 600.0, c = Color(0.45, 0.4, 0.42), s = randi_range(2, 4)})
func spiked() -> void:
	if hero.dead: return
	Game.hp -= 1; Game.sfx("hurt"); impact(6, 7); hurt_glow = 1; hero.safe_time = 1.2; hero.blink = true; hero.act = ""
	hero.m.pos = hero.last_safe; hero.m.vel = Vector2.ZERO; hero.m.plunge = false; hero.m.dash = 0; darkness = 0.8
func exchanged() -> void:
	if not room.both():      # side by side there is nothing for her to feed on
		Game.swaps += 1
		if Story.WHISPERS.has(Game.swaps): say(Story.WHISPERS[Game.swaps])
	view.set_realm(hero.m.elara, hero.m.pos - Vector2(0, 24)); Game.sfx("swap", 1.0 if hero.m.elara else 0.8)
	burst(hero.m.pos + Vector2(0, -26), Color(0.5, 1.5, 2.0) if hero.m.elara else Color(2, 1.2, 0.5), 20)
func burst(p: Vector2, c: Color, n: int) -> void:
	for i in n: bits.append({p = p, v = Vector2.from_angle(randf() * TAU) * randf_range(20, 150), t = randf_range(0.2, 0.6), g = 240.0, c = c, s = randi_range(1, 2)})
func dust(p: Vector2, n: int) -> void:
	for i in n: bits.append({p = p + Vector2(randf_range(-10, 10), -1), v = Vector2(randf_range(-40, 40), randf_range(-30, -5)), t = randf_range(0.2, 0.45), g = 30.0, c = Color(0.5, 0.45, 0.45, 0.5), s = 2})
func number(p: Vector2, n: int, big: bool) -> void: numbers.append({p = p + Vector2(randf_range(-6, 6), 0), n = n, t = 0.7, big = big})

func play_fx(n: String, p: Vector2, way: float) -> void: effects.append({n = n, p = (p + Vector2(0, RISE.get(n, 0))).round(), way = -1.0 if way < 0 else 1.0, t = 0.0})

## Blood flies away from the blow, falls, and marks whatever stone it lands on.
func spray(p: Vector2, way: float, n: int, kind: String) -> void:
	if not Game.fx[7]: burst(p, Color(1.4, 1.1, 0.8), n / 2); return
	for i in n:
		var fast := randf()
		blood.append({p = p + Vector2(randf_range(-4, 4), randf_range(-8, 8)), v = Vector2(way * lerpf(20, 230, fast * fast) + randf_range(-30, 30), randf_range(-190, 10)), c = GORE[kind].lerp(Color(0.12, 0.01, 0.03), randf() * 0.55), s = 1 if randf() < 0.55 else (2 if randf() < 0.8 else 3), t = 2.5})

func _drops(dt: float) -> void:
	for b in blood:
		b.v.y += 640 * dt; var to: Vector2 = b.p + b.v * dt; b.t -= dt
		var cx := floori(to.x / 20); var cy := floori(to.y / 20)
		if room.deep(to) or room.ledge(cx, cy, hero.m.elara):
			if b.v.y > 0 and floori(b.p.y / 20) < cy and not room.slope(cx, cy): view.stain(Vector2(to.x, cy * 20), b.c, b.s)
			b.t = 0
		b.p = to
	blood = blood.filter(func(b): return b.t > 0)

# ---- the finishing blow

func _open_foe() -> Foe:
	for f in foes:
		if is_instance_valid(f) and f.helpless() and absf(f.pos.x - hero.m.pos.x) < 80 and absf(f.pos.y - hero.m.pos.y) < 40: return f
	return null

func try_finish() -> bool:
	var f := _open_foe()
	if f == null: return false
	victim = f; cut = 0; hero.m.face = 1 if f.pos.x > hero.m.pos.x else -1; f.face = -hero.m.face
	hero.begin("finish", 9.0); hero.m.vel = Vector2.ZERO; hero.safe_time = 0; f.go("kneel", 9.0); set_mode("finish"); near = {}
	return true

func _finishing(dt: float) -> void:
	if hold > 0: hold -= dt; return
	hero.age += dt; victim.t += dt; victim.clock -= dt
	var way := float(hero.m.face); var stand := victim.pos.x - way * (34 if not victim.boss else 42)
	if hero.age < 0.3 and not room.solid(floori(stand / 20), floori((hero.m.pos.y - 4) / 20)): hero.m.pos.x = move_toward(hero.m.pos.x, stand, 190 * dt)
	var wound := victim.pos + Vector2(-way * 2, -30)
	if cut == 0 and hero.age >= 0.52:
		cut = 1; victim.go("impaled", 9.0); hold = 0.12; shake = 7; Game.sfx("hit", 0.7); Game.sfx("heavy", 0.7)
		spray(wound + Vector2(way * 10, 0), way, 46, victim.kind); play_fx("fx_hit_spark", wound, way)
	elif cut == 1 and hero.age < 1.12:
		if randf() < 0.45: spray(wound, way * 0.25, 1, victim.kind)
	elif cut == 1:
		cut = 2; hold = 0.07; shake = 5; Game.sfx("slash", 0.8); spray(wound, -way, 26, victim.kind); spray(wound, way, 16, victim.kind)
		victim.go("dying", Foe.INFO[victim.kind].fall)
		if victim.boss: felled(victim)
		else: leave(victim, 1.5)
		Game.mana = minf(100, Game.mana + 40); Game.hp = mini(Game.max_hp, Game.hp + 1)
	elif cut == 2 and hero.age > 1.6:
		foes.erase(victim); fallen.append(victim); hero.act = ""; hero.safe_time = 0.5; set_mode("play")

func _draw_over() -> void:
	for b in blood: over.draw_rect(Rect2(b.p.round(), Vector2(b.s, b.s + (1 if absf(b.v.y) > 120 else 0))), b.c)
	for e in effects:
		if e.n == "crack":
			if e.t < 0: continue
			var k: float = e.t / 0.34; var h := roundf(30.0 * sin(PI * minf(1.0, k * 1.3)) * (1.0 - k * 0.3))
			for j in 4: over.draw_rect(Rect2(e.p + Vector2(-8 + j * 4 + e.way * h * 0.2, -h * [0.55, 1.0, 0.8, 0.4][j]), Vector2(4, h * [0.55, 1.0, 0.8, 0.4][j])), [Color("7d1a26"), Color("f4efe0"), Color("e0575a"), Color("a3232f")][j])
			continue
		if e.n == "ring":
			if e.t < 0: continue
			var k: float = e.t / 0.34; var w := lerpf(18, e.get("wide", 72.0), 1.0 - pow(1.0 - k, 3)); var fat := 9.0 * (1.0 - k)
			for i in 90:
				var a := i / 90.0 * TAU + k * 2.0; var out := Vector2(cos(a) * w, sin(a) * w * 0.42); var f := fat * (0.55 + 0.45 * sin(a * 5 + k * 9))
				if f < 0.8: continue
				over.draw_rect(Rect2((e.p + out - Vector2(f, f) * 0.5).round(), Vector2(f, f)), Color("2a6f92")); over.draw_rect(Rect2((e.p + out - Vector2(f, f) * 0.35).round(), Vector2(f, f) * 0.7), Color("5fc3dc")); over.draw_rect(Rect2((e.p + out - Vector2(f, f) * 0.18).round(), Vector2(f, f) * 0.36), Color("e6fbff"))
			continue
		var d: Dictionary = FX.data[e.n]; var i := int(e.t * 30.0); var w := int(d.w); var h := int(d.h)
		over.draw_set_transform(e.p, 0, Vector2(e.way, 1))
		over.draw_texture_rect_region(SHEETS[e.n], Rect2(-d.px, -d.py, w, h), Rect2(i % int(d.cols) * w, i / int(d.cols) * h, w, h))
	over.draw_set_transform(Vector2.ZERO)
	for p in bits: over.draw_rect(Rect2(p.p.round(), Vector2(p.s, p.s)), Color(p.c, p.c.a * clampf(p.t * 4, 0, 1)))
	for b in bolts:
		var c := _bolt_color(b); var q: Vector2 = b.p.round(); var k := int(clock * 20) % 2
		if b.quarrel:       # iron-headed, red-fletched, and in no doubt
			var v: Vector2 = b.v.normalized()
			for i in 9: over.draw_rect(Rect2((q - v * i * 2.4 - Vector2(1, 1)).round(), Vector2(3, 3)), Color(1.6, 1.6, 1.7) if i < 2 else (Color("8b683b") if i < 7 else Color("c23a3a")))
			for i in 7: over.draw_rect(Rect2((q - v * (24 + i * 7)).round(), Vector2(4, 1)), Color(1.0, 0.8, 0.7, 0.5 - i * 0.07))
			continue
		over.draw_rect(Rect2(q - Vector2(4, 2), Vector2(8, 4)), c); over.draw_rect(Rect2(q - Vector2(2, 4 + k), Vector2(4, 8 + k)), c); over.draw_rect(Rect2(q - Vector2(1, 1), Vector2(3, 2)), Color(3, 3, 3))
	for q in motes: over.draw_rect(Rect2((q.p - Vector2(1, 2)).round(), Vector2(3, 5)), Color(0.5, 1.4, 1.8)); over.draw_rect(Rect2(q.p.round(), Vector2(1, 2)), Color(2.2, 2.6, 2.8))
	# things to pick up
	if room == null: return
	var hot: Array = RoomView.COLD if hero.m.elara else RoomView.HOT
	for th in room.things:
		if th.kind == "vent":
			var u := vent_state(th)
			if u > 1.7 and u < 2.6: RoomView.tongues(over, Vector2(th.x, th.y + 1), 15, clock * 1.8, hot); RoomView.tongues(over, Vector2(th.x, th.y - 22), 13, clock * 2.1 + 3, hot); RoomView.tongues(over, Vector2(th.x, th.y - 46), 10, clock * 2.4 + 5, hot)
			elif u > 1.05: RoomView.tongues(over, Vector2(th.x, th.y + 1), 5, clock * 2.0, hot)
	if mode == "play" and Game.has("thread") and not hero.m.reel:   # the ring the thread would take
		var a: Vector2 = hero.m.reachable(room)
		if a != Vector2.INF: _halo(a + Vector2(0, 2), Color(2.0, 0.5, 0.45))
	var y := roundf(sin(clock * 2.2) * 2)
	for th in room.things:
		if th.kind == "relic": _relic(th, th.note, y)
		elif th.kind == "vessel" and not taken(th): over.draw_texture(PIC.urn, Vector2(th.x - 9, th.y - 24), Color(1.6, 0.6, 0.6)); _halo(Vector2(th.x, th.y - 32 + y), Color(2, 0.5, 0.5))
		elif th.kind == "cache": _coffer(Vector2(th.x, th.y), taken(th), y)
		elif th.kind == "urn": over.draw_texture(PIC.urn, Vector2(th.x - 9, th.y - 24), Color(0.8, 0.75, 0.75) if not Game.flags.has("memory:" + room.name) else Color(0.4, 0.38, 0.4))
		elif th.kind == "wick":
			var dead: bool = th.note.begins_with("dead"); var c: Array = RoomView.COLD if dead else RoomView.HOT; var p := Vector2(th.x, th.y); var u := burning(th); var mine: bool = dead == hero.m.elara
			for q in [[-8, -3, 16, 3], [-5, -6, 10, 3], [-2, -42, 4, 36], [-4, -24, 8, 3], [-7, -45, 14, 3], [-4, -53, 8, 8]]:
				over.draw_rect(Rect2(p + Vector2(q[0] - 1, q[1] - 1), Vector2(q[2] + 2, q[3] + 2)), Color("0a070b"))
			for q in [[-8, -3, 16, 3], [-5, -6, 10, 3], [-2, -42, 4, 36], [-4, -24, 8, 3], [-7, -45, 14, 3]]: over.draw_rect(Rect2(p + Vector2(q[0], q[1]), Vector2(q[2], q[3])), Color("3a3440")); over.draw_rect(Rect2(p + Vector2(q[0], q[1]), Vector2(q[2] / 2.0, q[3])), Color("5b5361"))
			over.draw_rect(Rect2(p + Vector2(-4, -53), Vector2(8, 8)), Color("a99a80")); over.draw_rect(Rect2(p + Vector2(-4, -53), Vector2(3, 8)), Color("dccfae")); over.draw_rect(Rect2(p + Vector2(0, -56), Vector2(1, 3)), Color("241a1c"))
			for i in 16: var a := i / 16.0 * TAU; over.draw_rect(Rect2((p + Vector2(0, -33) + Vector2.from_angle(a) * 7).round(), Vector2(2, 2)), Color(c[1], 1.0 if mine else 0.45))      # a ring, to say whose it is
			if u > 0.0: RoomView.tongues(over, p + Vector2(0, -52), 5.0 + 6.0 * sqrt(u), clock, c); over.draw_rect(Rect2(p + Vector2(-9, 3), Vector2(roundf(18.0 * u), 2)), c[1])
			elif mine: _halo(p + Vector2(0, -60), Color(c[1], 0.7))
		elif th.kind == "lever": over.draw_texture(PIC.lever, Vector2(th.x - 11, th.y - 30), Color(0.8, 0.75, 0.75))
	if room.name == "Plague Doctor" and Game.flags.has("boss:doctor") and mode != "finish" and fallen.is_empty(): _relic({x = 320, y = 260}, "breath", y)

## A small iron coffer, with coins on the lid for the ferryman.
func _coffer(p: Vector2, open: bool, y: float) -> void:
	over.draw_rect(Rect2(p + Vector2(-12, -14), Vector2(24, 14)), Color("0a070b")); over.draw_rect(Rect2(p + Vector2(-11, -9), Vector2(22, 9)), Color("3d2b22")); over.draw_rect(Rect2(p + Vector2(-11, -9), Vector2(22, 1)), Color("6b4c34"))
	for x in [-11, -2, 7]: over.draw_rect(Rect2(p + Vector2(x, -9), Vector2(4, 9)), Color("5a5560")); over.draw_rect(Rect2(p + Vector2(x, -9), Vector2(1, 9)), Color("8f8a94"))
	if open: over.draw_rect(Rect2(p + Vector2(-11, -21), Vector2(22, 8)), Color("0a070b")); over.draw_rect(Rect2(p + Vector2(-10, -20), Vector2(20, 6)), Color("2a1d19")); return
	over.draw_rect(Rect2(p + Vector2(-11, -13), Vector2(22, 4)), Color("523a2b")); over.draw_rect(Rect2(p + Vector2(-11, -13), Vector2(22, 1)), Color("8a6546"))
	for i in 4: over.draw_rect(Rect2(p + Vector2(-8 + i * 4, -15 - (i % 2)), Vector2(4, 2)), Color(1.5, 1.15, 0.5))
	_halo(p + Vector2(0, -26 + y), Color(0.9, 1.6, 2.0))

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
		"thread":
			for i in 26:
				var u := i / 25.0; n.draw_rect(Rect2((p + Vector2(-12 + u * 24, sin(u * 9.0) * 5)).round(), Vector2(2, 2)), Color(1.9, 0.35, 0.35))
			for i in 14: n.draw_rect(Rect2((p + Vector2(12, 0) + Vector2.from_angle(i / 14.0 * TAU) * 4).round(), Vector2(2, 2)), g)
		"grip":
			n.draw_rect(Rect2(p + Vector2(-7, 2), Vector2(14, 6)), Color(0.75, 0.75, 0.85)); n.draw_rect(Rect2(p + Vector2(-7, 2), Vector2(14, 1)), g)
			for i in 4: n.draw_rect(Rect2(p + Vector2(-7 + i * 4, -5 + (i % 3)), Vector2(2, 8)), Color(1.4, 1.4, 1.55)); n.draw_rect(Rect2(p + Vector2(-5 + i * 4, -7 + (i % 3)), Vector2(2, 3)), Color(1.6, 1.6, 1.7))
		"breath":
			for i in 2:
				for j in 6: n.draw_rect(Rect2(p + Vector2(-j - 1, -8 + i * 9 + j), Vector2(2, 2)), b); n.draw_rect(Rect2(p + Vector2(j, -8 + i * 9 + j), Vector2(2, 2)), g)
