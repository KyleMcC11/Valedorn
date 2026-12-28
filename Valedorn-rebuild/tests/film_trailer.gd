extends "res://tests/play.gd"
## The trailer: no menus on the picture, no music (tools/mix_trailer.py lays it under afterwards). Add --write-movie.
## All of it, or after -- the parts wanted: opening moving duels seals ending. tools/film_trailer.sh films them side by side.
var board: Node2D              # black cards with words on them, over everything
var words_ := ""
var small := ""
var dim := 1.0
var picture := false
var frames := 0
var mark := []
var sky: Texture2D = load("res://art/bg_vault_dead.png")
var queen: Texture2D = load("res://art/vaelith.png")

func note(s: String) -> void: print("MARK %s %.2f" % [s, frames / 60.0])
func _physics_process(_d: float) -> void:
	frames += 1
	if main and main.hero: main.hero.safe_time = 1.0; main.hero.blink = false; Game.hp = Game.max_hp; main.toast_time = 0.0; main.banner_time = 0.0
	if main and main.mode == "talk": main.speech = []; main.set_mode("play")      # nobody stops to talk
	if main and main.hero and main.room: _close()
	if board: board.queue_redraw()
func hold(n: int, keys: Array) -> void:
	for k in keys: Input.action_press(k)
	await wait(n)
	for k in keys: Input.action_release(k)
func fade(to: float, n := 14) -> void:
	var from := dim
	for i in n: dim = lerpf(from, to, (i + 1) / float(n)); await wait(1)
func shot(room: String, x: float, y: float, elara := false) -> void:
	dim = 1.0; words_ = ""; picture = false; _free(); await wait(8); for k in main.hero.want: main.hero.want[k] = 0.0
	main.hero.wish = 0.0; var from := Engine.get_frames_drawn(); await put(room, Vector2(x, y), elara); main.view.set_realm(elara, Vector2.ZERO, true); main.speech = []; main.mode = "play"; main.look = 34.0; main.cam_pos = main._cam_goal(); await wait(12); print("CUT %d %d" % [from + 1, Engine.get_frames_drawn() - 1])
## Leaves only the nearest of its kind (or brings one), standing where he is wanted.
func only(kind: String, at: Vector2, hp := 9) -> Foe:
	var b: Foe = null
	for f in main.foes:
		if f.kind == kind and b == null: b = f
		else: f.queue_free()
	if b == null: b = {guard = Guard, reaper = Reaper, hound = Hound, archer = Arbalest, hushed = Hushed, unwed = Unwed}.get(kind, Foe).new(); main.view.add_child(b); b.setup(kind, at, main)
	main.foes.clear(); main.foes.append(b); b.pos = at; b.home = at; b.world = -1; b.hp = hp; return b
func duel(room: String, at: Vector2, kind: String, n: int, away := -120.0, elara := false, hp := 9) -> void:
	await shot(room, at.x + away, at.y, elara); var b := only(kind, at, hp)
	await wait(20); for k in main.hero.want: main.hero.want[k] = 0.0
	main.hero.act = ""; b.pos = at; b.go("chase", 0.3); frame_now(); await wait(2); dim = 0.0; await brawl(n)
	for i in 70: if main.mode == "finish": await wait(1)      # let a last blow finish
	dim = 1.0

# ---- close shots: the same picture at exactly twice the size, following the hero and whoever they fight
var zoom := 1
var eye := Vector2.ZERO
var gap_ := Vector2.ZERO
var was_ := Vector2.ZERO
func _middle() -> Vector2:
	var h: Vector2 = main.hero.m.pos; var c := h + Vector2(main.hero.m.face * 26, 0)
	for f in main.foes: if is_instance_valid(f) and absf(f.pos.x - h.x) < 230: c.x = (h.x + f.pos.x) / 2; c.y = maxf(h.y, f.pos.y - 40)
	return c
func frame_now() -> void: eye = _middle(); was_ = eye; gap_ = Vector2.ZERO
func _close() -> void:
	main.cam.zoom = Vector2(zoom, zoom)
	if zoom == 1: main.cam.offset = Vector2.ZERO; return
	var goal := _middle(); eye.x = lerpf(eye.x, goal.x, 0.09); eye.y = lerpf(eye.y, goal.y, 0.07)
	var top := Vector2(eye.x - 160, eye.y - 132); var size: Vector2 = main.room.size(); top = top.clamp(Vector2.ZERO, size - Vector2(320, 180)); var at := top.round(); var me: Vector2 = main.hero.m.pos.round()
	for a in 2:
		if absf(top[a] - was_[a]) > 0.2 and absf(top[a] - main.hero.m.pos[a] - gap_[a]) < 0.8: at[a] = me[a] + gap_[a]
		gap_[a] = at[a] - me[a]
	was_ = top; main.cam.offset = at - main.cam_pos.round()
func card(s: String, n: int, under := "") -> void:
	dim = 1.0; words_ = s; small = under; mark = [frames, n]; await wait(n); words_ = ""; small = ""
func _paint() -> void:
	if picture:
		var a := 1.0 - dim; board.draw_texture_rect_region(sky, Rect2(0, 0, 640, 360), Rect2(250 + frames % 6000 * 0.02, 130, 320, 180), Color(a, a, a)); board.draw_rect(Rect2(0, 0, 640, 360), Color(0.02, 0.01, 0.04, 0.35))
		board.draw_texture_rect(queen, Rect2(150, 20 + roundf(sin(frames * 0.03) * 3.0), 340, 300), false, Color(a, a, a, a))
	elif dim > 0.0: board.draw_rect(Rect2(0, 0, 640, 360), Color(0, 0, 0, dim))
	if words_ != "":
		var u: float = frames - mark[0]; var a := clampf(minf(u / 22.0, (mark[1] - u) / 16.0), 0.0, 1.0)
		var big := small != "" ; _say(words_, 176 if big else 188, 64 if big else 28, Color(0.91, 0.86, 0.76, a))
		if big: board.draw_rect(Rect2(250, 190, 140, 1), Color(0.85, 0.68, 0.38, a)); _say(small, 216, 20, Color(0.85, 0.68, 0.38, a))
func _say(s: String, y: float, size: int, c: Color) -> void:
	var f: Font = main.hud.font; board.draw_string(f, Vector2(roundf(320 - f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x / 2), y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)

## Closes in on whoever is nearest and fights them.
var rolls := false            # slips through a blow instead of turning it
func brawl(n: int) -> void:
	for i in n:
		var h: Hero = main.hero; var f: Foe = null
		for q in main.foes: if is_instance_valid(q) and q.state != "dying" and absf(q.pos.y - h.m.pos.y) < 70 and (f == null or absf(q.pos.x - h.m.pos.x) < absf(f.pos.x - h.m.pos.x)): f = q
		if main.mode == "finish" or f == null: _free(); await wait(1); continue
		var held := false
		for k in ["light", "heavy", "parry"]: if Input.is_action_pressed(k): held = true
		if held: _free(); await wait(1); continue
		var gap := f.pos.x - h.m.pos.x; var way := 1 if gap > 0 else -1
		if not rolls and not h.m.elara and h.act in ["", "light"] and f.has_method("parry_due") and f.parry_due(h): h.act = ""; h.m.face = way; Input.action_press("parry")
		elif h.m.grounded and h.m.dash_wait <= 0.0 and (rolls or h.m.elara) and (f.state in ["windup", "whirl", "gather", "reap_up", "hook_up", "ready"]) and f.clock < 0.05 and absf(gap) < 130: h.m.face = way; Input.action_press("dash"); await wait(2); _free()
		elif f.helpless() and absf(gap) < 66 and h.act in ["", "parry"]: Input.action_press("heavy")
		elif absf(gap) > 54:
			if h.act == "": Input.action_release("left" if gap > 0 else "right"); Input.action_press("right" if gap > 0 else "left")
		elif h.act == "" or (h.act == "light" and not h.queued): _free(); h.m.face = way; Input.action_press("light")
		await wait(1)
	_free()
func boss(room: String, x: float, hp: int, n: int, at := 0.0) -> void:
	await shot(room, x, 260 if room in ["Plague Doctor", "Headless General"] else 280); var b: Foe = null
	for f in main.foes: if f.boss: b = f
	b.hp = hp; if at > 0.0: b.pos.x = at
	b.go("chase", 0.25); main.room.sealed = true; frame_now(); await wait(2); dim = 0.0; await brawl(n); dim = 1.0

func for_all() -> void:
	for f in main.foes: f.queue_free()
	main.foes.clear()

func press(k: String, n := 3) -> void: Input.action_press(k); await wait(n); Input.action_release(k)
## Runs on while other things are pressed: [frame, key, how long]
func ride(n: int, way: String, keys: Array) -> void:
	Input.action_press(way)
	for i in n:
		for q in keys:
			if i == q[0]: Input.action_press(q[1])
			if i == q[0] + q[2]: Input.action_release(q[1])
		await wait(1)
	_free()

func opening() -> void:
	note("start"); await card("Three hundred years ago, she died.", 140)
	zoom = 2; await shot("First Vow", 700, 300); for_all(); frame_now(); Input.action_press("right"); await fade(0.0, 20); await wait(90); await fade(1.0); _free(); zoom = 1
	await card("He begged for her life.", 110)
	picture = true; await fade(0.0, 40); await wait(80); await fade(1.0, 24); picture = false
	await card("Something answered.", 105)
	await shot("Broken Bridge", 60, 260); Input.action_press("right"); await fade(0.0, 16); await wait(38); await press("jump", 24); await wait(3); await press("jump", 16); await wait(34); await fade(1.0, 10); _free()
	await card("Now one of them walks among the living...", 120)
	zoom = 2; await shot("Tree of Vows", 420, 380); for_all(); frame_now(); await fade(0.0, 12); await wait(40); await tap("swap"); await wait(80); await fade(1.0, 10); zoom = 1
	await card("...while the other walks among the dead.", 120)
	await shot("Fields of Want", 640, 560); await fade(0.0, 12); await wait(30); await tap("swap"); await wait(24); await hold(60, ["right"]); await fade(1.0, 10)
func moving() -> void:
	note("drop")
	await shot("Outer Wall", 90, 240); for_all(); Input.action_press("right"); await wait(6); dim = 0.0; await ride(120, "right", [[50, "jump", 20], [104, "dash", 3]]); dim = 1.0
	zoom = 2; await shot("Harvest Road", 560, 240); for_all(); frame_now(); Input.action_press("right"); await wait(8); dim = 0.0; await ride(80, "right", [[22, "dash", 3], [50, "jump", 14]]); dim = 1.0
	await shot("Barracks", 330, 260); var g := only("reaper", Vector2(440, 260), 60); await pogo(g); dim = 1.0
	zoom = 1; await shot("Iron Foundry", 170, 260); for_all(); dim = 0.0; await threads(); dim = 1.0
	zoom = 2; await shot("The Silent Nave", 420, 300, true); for_all(); frame_now(); Input.action_press("right"); await wait(6); dim = 0.0; await ride(110, "right", [[20, "jump", 14], [44, "dash", 3], [78, "jump", 30]]); dim = 1.0
	zoom = 1; await shot("Fields of Want", 900, 560, true); for_all(); Input.action_press("right"); await wait(6); dim = 0.0; await ride(100, "right", [[8, "jump", 16], [26, "dash", 3], [48, "swap", 3], [60, "heavy", 4]]); dim = 1.0
## Down onto his head and thrown back up, again and again.
func pogo(g: Foe) -> void:
	var h: Hero = main.hero; h.m.pos = g.pos + Vector2(-30, -118); h.m.grounded = false; h.m.vel = Vector2(40, -60); frame_now(); await wait(2); dim = 0.0
	for i in 105:
		await wait(1); var d := g.pos.x - h.m.pos.x; Input.action_release("right"); Input.action_release("left"); Input.action_release("light")
		if d > 5: Input.action_press("right")
		elif d < -5: Input.action_press("left")
		if not h.m.grounded: Input.action_press("down")
		if h.m.vel.y > 30 and h.m.pos.y > g.pos.y - 112 and h.act == "" and i % 2 == 0: Input.action_press("light")
	_free()
func threads() -> void:
	var rings: Array = [Vector2(330, 120), Vector2(470, 120)]; Input.action_press("right")
	for i in 120:
		await wait(1); var h: Hero = main.hero; Input.action_release("thread")
		if rings.size() and not h.m.reel:
			if h.m.pos.x > rings[0].x - 24: rings.pop_front()
			elif i > 8 and i % 3 == 0 and (h.m.pos + Vector2(0, -30)).distance_to(rings[0]) < 180: Input.action_press("thread")
	_free()
func duels() -> void:
	zoom = 2
	await duel("Barracks", Vector2(480, 260), "guard", 130)
	rolls = true; await duel("The Dry Canal", Vector2(560, 300), "hound", 105, -140, false, 14)
	await duel("The Silent Nave", Vector2(760, 300), "hushed", 125, -110, true, 16)
	await duel("Harvest Road", Vector2(790, 220), "reaper", 115, -110, false, 14)
	rolls = false; await duel("Reliquary", Vector2(470, 215), "unwed", 115, -150)
	await duel("Outer Wall", Vector2(1040, 240), "archer", 95, -150, true, 6)
	zoom = 1
func seals() -> void:
	note("horsemen"); await card("Four Horsemen. Four seals.", 105)
	zoom = 2; rolls = true; await boss("Plague Doctor", 230, 60, 160)
	rolls = false; await boss("Headless General", 230, 60, 190); zoom = 1
	await boss("The Empty Table", 200, 60, 180)
	await boss("Where Death Waits", 230, 120, 210, 380.0)
func ending() -> void:
	note("quiet"); await card("Break them all, and the curse breaks too.", 130)
	await shot("Where Two Stand", 850, 500); main.beloved.queue_free(); main.beloved = null; for_all(); main.view.both(Vector2(-999, -999), 0.0); await fade(0.0, 40); await wait(110); await fade(1.0, 30)
	await card("So the old words say.", 115)
	note("title"); await card("Valedorn", 270, "Until One Remains"); note("end")

func _ready() -> void:
	var a := OS.get_cmdline_user_args(); process_physics_priority = 100
	Game.save_path = "user://film_trailer.json"; seed(6); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.mode = "play"
	for r in Game.RELICS: Game.abilities[r] = true
	for p in main.songs.values(): p.queue_free()
	main.songs = {}; main.hud.visible = false; Game.max_hp = 9; Game.swaps = 2; Game.flags["said:reunion"] = true
	var l := CanvasLayer.new(); l.layer = 9; add_child(l); board = Node2D.new(); l.add_child(board); board.draw.connect(_paint)
	dim = 1.0; main.hero.act = ""; await wait(26)
	for part in (a if a.size() else ["opening", "moving", "duels", "seals", "ending"]): await call(part)
	dim = 1.0; zoom = 1; await wait(4); get_tree().quit()
