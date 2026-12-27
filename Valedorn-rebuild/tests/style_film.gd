extends "res://tests/film.gd"
## A tour of the look. godot --write-movie out.avi --fixed-fps 30 res://tests/style_film.tscn -- <picture folder>
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); if a.size() > 0: dir = a[0]
	Game.save_path = "user://film.json"; seed(4); main = load("res://main.tscn").instantiate(); add_child(main); await wait(30); main.start(true); main.toast_time = 0
	for s in Game.RELICS: Game.abilities[s] = true
	await put("First Vow", Vector2(150, 300)); await keys([[150, ["right"]], [3, ["light"]], [15, []], [3, ["light"]]]); await wait(4); await snap("arc"); await keys([[12, []], [3, ["light"]], [36, []], [60, ["right"]]])
	await put("Broken Bridge", Vector2(480, 260)); main.near = {}; await keys([[34, ["right"]], [3, ["light"]], [15, []], [3, ["light"]], [30, []], [3, ["swap"]], [40, []], [3, ["light"]]]); await wait(4); await snap("arc2"); await keys([[14, []], [3, ["light"]], [15, []], [3, ["light"]], [40, []]])
	await put("Tree of Vows", Vector2(90, 620)); main.foes[1].visible = false; await keys([[60, ["right"]]])
	var f: Foe = main.foes[0]
	for i in 420:
		_free()
		if not is_instance_valid(f) or f.state == "dying": break
		if main.mode == "play" and main.hero.act in ["", "parry"]:
			var gap: float = f.pos.x - main.hero.m.pos.x; main.hero.m.face = 1 if gap > 0 else -1
			if f.helpless() and f.clock < 2.0: Input.action_press("heavy")
			elif f.state == "windup" and f.clock < 0.1: Input.action_press("parry")
			elif gap > 60: Input.action_press("right")
		await wait(1)
		if main.mode == "finish" and main.hero.age > 0.62 and main.hero.age < 0.65: await snap("finish")
	_free(); await wait(70)
	for r in [["Bell Tower", Vector2(90, 660), 90], ["Belfry", Vector2(90, 260), 130], ["Sick Ward", Vector2(500, 260), 60]]:
		await put(r[0], r[1]); for e in main.foes: e.visible = false; e.state = "none"
		main.banner_time = 1.6; Input.action_press("right"); await wait(r[2]); _free(); await wait(12)
	get_tree().quit()
