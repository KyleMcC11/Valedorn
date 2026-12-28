extends "res://tests/film.gd"
## The Hollow Pilgrim in motion. godot --write-movie out.avi --fixed-fps 30 res://tests/finish_film.tscn -- <picture folder>
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); if a.size() > 0: dir = a[0]
	Game.save_path = "user://film.json"; seed(3); main = load("res://main.tscn").instantiate(); add_child(main); await wait(30); main.start(true); main.toast_time = 0
	for s in Game.RELICS: Game.abilities[s] = true
	await put("Undercrypt", Vector2(800, 300)); main.banner_time = 0; main.hero.m.face = 1
	var f: Foe = main.foes[0]; f.pos = Vector2(985, 280); main.foes[1].pos = Vector2(1230, 300); f.go("chase", 0.4)
	# let him walk in, trade a combo, parry, finish
	var stage := 0; var n := 0
	for i in 900:
		_free(); n += 1; var gap: float = absf(f.pos.x - main.hero.m.pos.x)
		if main.mode == "play" and main.hero.act in ["", "light"]:
			if stage == 0 and gap < 63 and f.state != "windup" and main.hero.act == "": Input.action_press("light"); stage = 1; n = 0
			elif stage == 1 and n in [16, 40]: Input.action_press("light")
			elif stage == 1 and n > 80: stage = 2
			elif stage == 2 and f.state == "windup": f.hp = 9; if f.clock < 0.1: Input.action_press("parry"); stage = 3; n = 0
		if stage == 3 and f.state == "kneel" and n == 34: await snap("kneel")
		if stage == 3 and n == 56: await tap("heavy"); stage = 4; n = 0
		if stage == 4 and n == 24: await snap("raise")
		if stage == 4 and n == 46: await snap("strike")
		if stage == 4 and n == 180: await snap("after"); break
		await wait(1)
		if stage == 1 and n == 12: await snap("hit")
		if stage == 2 and is_instance_valid(f) and f.state == "windup" and f.clock > 0.2 and f.clock < 0.22: await snap("windup")
	_free(); await wait(20); get_tree().quit()
