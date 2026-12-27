extends "res://tests/film.gd"
## The cast at rest and at work. godot --write-movie out.avi --fixed-fps 30 res://tests/cast_film.tscn -- <picture folder>
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); if a.size() > 0: dir = a[0]
	Game.save_path = "user://film.json"; seed(12); main = load("res://main.tscn").instantiate(); add_child(main); await wait(30); main.start(true); main.toast_time = 0
	for s in Game.RELICS: Game.abilities[s] = true
	# at rest
	await put("Belfry", Vector2(350, 260)); main.banner_time = 0; main.hero.still = 3.6; await wait(270); await snap("salute_end")
	Game.hp = 2; main.hero.still = 0; await wait(110); await snap("wounded")
	await put("Belfry", Vector2(350, 260), true); main.banner_time = 0; main.hero.still = 4.0; await wait(240)
	# turning and stopping
	await keys([[36, ["right"]], [30, ["left"]], [20, []], [30, ["right"]], [30, []]])
	# the Sister: her fire goes home
	await put("Sick Ward", Vector2(150, 260)); main.banner_time = 0; var s: Foe = main.foes[0]; s.pos = Vector2(335, 236); s.go("chase", 0.6); main.hero.m.face = 1
	for i in 420:
		_free()
		var due := false
		for b in main.bolts: if not b.ours and b.p.x - main.hero.m.pos.x < 86: due = true
		if due and main.hero.act == "": await tap("light")
		if is_instance_valid(s) and s.state == "kneel" and s.clock < 2.2:
			if absf(s.pos.x - main.hero.m.pos.x) > 60: Input.action_press("right")
			else: await tap("heavy"); break
		await wait(1)
	_free(); await wait(40); await snap("sister"); await wait(130)
	# the Doctor
	await put("Plague Doctor", Vector2(110, 260)); main.foes[0].hp = 30; main.foes[0].pos.x = 300; _boss_pics(); await _duel(); await wait(170); get_tree().quit()
func put(room: String, p: Vector2, elara := false) -> void:
	await super(room, p, elara)
	if room == "Plague Doctor" and main.foes.size() > 0: main.foes[0].hp = 30; main.foes[0].pos.x = 300
func _boss_pics() -> void:
	var seen := {}
	for i in 60 * 60:
		await wait(1)
		if main.foes.is_empty(): return
		var d: Foe = main.foes[0]; var k := "%s%d" % [d.state, d.attack]
		if d.state in ["windup", "strike"] and d.clock < d.length * 0.6 and not seen.has(k): seen[k] = 1; await snap("doc_" + k)
		if main.mode == "finish" and main.hero.age > 0.65 and not seen.has("f"): seen.f = 1; await snap("doc_finish")
