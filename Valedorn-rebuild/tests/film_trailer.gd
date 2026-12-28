extends "res://tests/play.gd"
## The trailer, in one take: no menus on the picture, no music (it is laid under afterwards). Add --write-movie.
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
	if board: board.queue_redraw()
func hold(n: int, keys: Array) -> void:
	for k in keys: Input.action_press(k)
	await wait(n)
	for k in keys: Input.action_release(k)
func fade(to: float, n := 14) -> void:
	var from := dim
	for i in n: dim = lerpf(from, to, (i + 1) / float(n)); await wait(1)
func shot(room: String, x: float, y: float, elara := false) -> void:
	dim = 1.0; words_ = ""; picture = false; var from := Engine.get_frames_drawn(); await put(room, Vector2(x, y), elara); main.view.set_realm(elara, Vector2.ZERO, true); main.speech = []; main.mode = "play"; main.look = 34.0; main.cam_pos = main._cam_goal(); await wait(12); print("CUT %d %d" % [from + 1, Engine.get_frames_drawn() - 1])
func ground() -> void:         # nothing with wings: he cannot reach them, and it looks as if he misses
	for f in main.foes: if f.kind in ["sister", "widow"]: f.queue_free()
	main.foes = main.foes.filter(func(f): return not f.kind in ["sister", "widow"])
func duel(room: String, near: float, kind: String, n: int) -> void:
	await shot(room, near, 260); var b: Foe = null
	for f in main.foes: if f.kind == kind and (b == null or absf(f.home.x - near) < absf(b.home.x - near)): b = f
	ground(); main.hero.m.pos = b.pos + Vector2(-120, 0); main.hero.act = ""; main.hero.m.vel = Vector2.ZERO; main.cam_pos = main._cam_goal(); b.hp = mini(b.hp, 9); var was := Engine.get_frames_drawn(); await wait(4); print("CUT %d %d" % [was - 1, Engine.get_frames_drawn() - 1]); dim = 0.0; await brawl(n)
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
func brawl(n: int) -> void:
	for i in n:
		var h: Hero = main.hero; var f: Foe = null
		for q in main.foes: if is_instance_valid(q) and q.state != "dying" and absf(q.pos.y - h.m.pos.y) < 70 and (f == null or absf(q.pos.x - h.m.pos.x) < absf(f.pos.x - h.m.pos.x)): f = q
		if main.mode == "finish" or f == null: _free(); await wait(1); continue
		var held := false
		for k in ["light", "heavy", "parry"]: if Input.is_action_pressed(k): held = true
		if held: _free(); await wait(1); continue
		var gap := f.pos.x - h.m.pos.x; var way := 1 if gap > 0 else -1
		if h.act in ["", "light"] and f.has_method("parry_due") and f.parry_due(h): h.act = ""; h.m.face = way; Input.action_press("parry")
		elif f.helpless() and absf(gap) < 66 and h.act in ["", "parry"]: Input.action_press("heavy")
		elif absf(gap) > 52:
			if h.act == "": Input.action_release("left" if gap > 0 else "right"); Input.action_press("right" if gap > 0 else "left")
		elif h.act == "" or (h.act == "light" and not h.queued): _free(); h.m.face = way; Input.action_press("light")
		await wait(1)
	_free()
func boss(room: String, x: float, hp: int, n: int, at := 0.0) -> void:
	await shot(room, x, 260 if room in ["Plague Doctor", "Headless General"] else 280); var b: Foe = null
	for f in main.foes: if f.boss: b = f
	b.hp = hp; if at > 0.0: b.pos.x = at
	b.go("chase", 0.25); main.room.sealed = true; dim = 0.0; await brawl(n)

func for_all() -> void:
	for f in main.foes: f.queue_free()
	main.foes.clear()

func _ready() -> void:
	Game.save_path = "user://film_trailer.json"; seed(6); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.mode = "play"
	for r in Game.RELICS: Game.abilities[r] = true
	for p in main.songs.values(): p.queue_free()
	main.songs = {}; main.hud.visible = false; Game.max_hp = 9; Game.swaps = 2; Game.flags["said:reunion"] = true
	var l := CanvasLayer.new(); l.layer = 9; add_child(l); board = Node2D.new(); l.add_child(board); board.draw.connect(_paint)
	note("start"); await card("Three hundred years ago, she died.", 150)
	await shot("First Vow", 700, 300); Input.action_press("right"); await fade(0.0, 20); await wait(110); await fade(1.0); _free()
	await card("He begged for her life.", 120)
	picture = true; await fade(0.0, 40); await wait(100); await fade(1.0, 24); picture = false
	await card("Something answered.", 110)
	await shot("Broken Bridge", 60, 260); Input.action_press("right"); await fade(0.0, 16); await wait(105); await fade(1.0, 10); _free()
	await card("Now one of them walks among the living...", 130)
	await shot("Tree of Vows", 420, 380); await fade(0.0, 12); await wait(50); await tap("swap"); await wait(95); await fade(1.0, 10)
	await card("...while the other walks among the dead.", 130)
	await shot("Fields of Want", 640, 560); await fade(0.0, 12); await wait(36); await tap("swap"); await wait(30); await hold(60, ["right"]); await fade(1.0, 10)
	note("drop"); dim = 1.0
	await shot("Outer Wall", 60, 260); dim = 0.0; await hold(34, ["right"]); await hold(30, ["right", "jump"]); await hold(24, ["right"])
	await duel("Smithy", 450, "pilgrim", 110)
	await shot("Iron Foundry", 60, 260); dim = 0.0; await hold(26, ["right"]); await hold(34, ["right", "jump"]); await hold(22, ["right"])
	await duel("Barracks", 280, "guard", 130)
	await shot("The Long Fall", 200, 620, true); dim = 0.0; await hold(80, ["right"])
	await duel("The Silent Nave", 1260, "hushed", 150)
	await shot("Harvest Road", 300, 300); dim = 0.0; await tap("swap"); await wait(50); await hold(30, ["right"])
	note("horsemen"); await card("Four Horsemen. Four seals.", 110)
	await boss("Plague Doctor", 150, 40, 150)
	await boss("Headless General", 150, 60, 160)
	await boss("The Empty Table", 200, 60, 170)
	await boss("Where Death Waits", 230, 120, 200, 380.0)
	note("quiet"); await card("Break them all, and the curse breaks too.", 130)
	await shot("Where Two Stand", 850, 500); main.beloved.queue_free(); main.beloved = null; for_all(); main.view.both(Vector2(-999, -999), 0.0); await fade(0.0, 40); await wait(120); await fade(1.0, 30)
	await card("So the old words say.", 120)
	note("title"); await card("Valedorn", 270, "Until One Remains"); note("end"); get_tree().quit()
