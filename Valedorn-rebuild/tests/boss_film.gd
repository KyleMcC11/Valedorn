extends "res://tests/film.gd"
## The Plague Doctor's moves one by one, the heroes' styles, then a fight. godot --write-movie out.avi --fixed-fps 30 res://tests/boss_film.tscn -- <picture folder>
func show(mv: String, at: float, boss: float, second: bool, frames: int, shots: Array, act := []) -> void:
	await put("Plague Doctor", Vector2(at, 260)); main.banner_time = 0; main.toast_time = 0
	var d: Doctor = main.foes[0]; d.pos = Vector2(boss, 260); d.fresh = false; d.move = mv; d.last = mv; d.phase = 2 if second else 1; d.sweeps = 3 if second else 2; d.beat = 0; main.hero.m.face = 1
	if mv == "whirl": d._begin_whirl(0.85)
	else: d.go({vials = "draw", breath = "inhale", bones = "raise", crows = "scatter", unfurl = "unfurl"}[mv], {vials = 0.5, breath = 0.65, bones = 0.75, crows = 0.45, unfurl = 1.1}[mv])
	for i in frames:
		main.toast_time = 0; Game.hp = Game.max_hp
		for a in act:
			if i == a[0]: Input.action_press(a[1])
			if i == a[0] + a[2]: Input.action_release(a[1])
		if i in shots: await snap("%s_%d" % [mv, i])
		await wait(1)
	_free(); Input.action_release("swap")
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); if a.size() > 0: dir = a[0]
	Game.save_path = "user://film.json"; seed(21); main = load("res://main.tscn").instantiate(); add_child(main); await wait(30); main.start(true); main.toast_time = 0
	for s in Game.RELICS: Game.abilities[s] = true
	await show("whirl", 290, 400, true, 170, [30, 58, 64])
	await show("vials", 200, 400, true, 190, [24, 52, 92, 120], [[60, "right", 12]])
	await show("breath", 180, 400, false, 170, [30, 76, 104], [[84, "jump", 20], [84, "left", 40]])
	await show("bones", 230, 420, true, 130, [36, 56, 78, 88], [[56, "jump", 22], [56, "right", 30]])
	await show("crows", 240, 420, true, 230, [40, 70, 110, 150])
	# the heroes
	await put("Undercrypt", Vector2(420, 300)); main.banner_time = 0; for f in main.foes: f.pos.x = 1200.0
	await keys([[3, ["heavy"]], [26, []]]); await snap("quake"); await wait(24); main.hero.m.elara = true; main.hero.skin(); main.exchanged(); await wait(30)
	await keys([[3, ["light"]], [5, []]]); await snap("lunge"); await keys([[4, []], [3, ["light"]], [12, []], [3, ["light"]], [34, []], [3, ["heavy"]], [22, []]]); await snap("ring"); await wait(34)
	# and a real fight
	await put("Plague Doctor", Vector2(110, 260)); main.foes[0].hp = 44; main.foes[0].pos.x = 330; await _duel(); await wait(120); get_tree().quit()
func put(room: String, p: Vector2, elara := false) -> void:
	await super(room, p, elara)
