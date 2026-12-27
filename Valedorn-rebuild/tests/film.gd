extends "res://tests/play.gd"
## Records a short tour. godot --write-movie out.avi --fixed-fps 60 res://tests/film.tscn -- <picture folder>
var dir := "user://"
func snap(n: String) -> void:
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/%s.png" % [dir, n])
func keys(list: Array) -> void:   # [[frames, [held actions]], ...]
	for k in list:
		for a in ["left", "right", "jump", "light", "heavy", "parry", "dash", "swap", "bolt", "down"]:
			if a in k[1]:
				if not Input.is_action_pressed(a): Input.action_press(a)
			else: Input.action_release(a)
		await wait(k[0])
	_free()
	for a in ["heavy", "dash", "swap", "bolt", "down"]: Input.action_release(a)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); if a.size() > 0: dir = a[0]
	Game.save_path = "user://film.json"; seed(8); main = load("res://main.tscn").instantiate(); add_child(main); await wait(50); main.start(true); main.toast_time = 0
	for s in ["ring", "plunge", "mist", "breath"]: Game.abilities[s] = true
	# lighting off, then on
	main.hero.m.pos = Vector2(520, 300); main.toggle(7); await wait(50); await snap("light_off"); main.toggle(7); await wait(40); await snap("light_on")
	await keys([[50, ["right"]], [3, ["right", "light"]], [16, ["right"]], [3, ["light"]], [16, []], [3, ["light"]], [30, []], [22, ["right", "jump"]], [3, ["right", "jump", "swap"]], [34, ["right"]], [3, ["dash", "right"]], [40, ["right"]]])
	await snap("realm")
	await put("Burial Vault", Vector2(300, 300)); main.cam_pos = main._cam_goal(); await wait(16)
	await keys([[26, ["jump"]], [26, []], [16, ["right", "jump"]], [3, ["right", "jump", "swap"]], [16, ["right"]], [24, []], [16, ["left", "jump"]], [3, ["left", "jump", "swap"]], [14, ["left"]], [24, []]])
	await snap("climb")
	await put("Undercrypt", Vector2(300, 300)); main.foes[0].pos = Vector2(430, 300); await wait(4)
	var f: Foe = main.foes[0]
	for i in 420:
		if not is_instance_valid(f) or f.state == "dying": break
		_free(); var gap: float = f.pos.x - main.hero.m.pos.x
		if main.hero.act == "":
			if f.state == "windup" and f.clock < 0.1: main.hero.m.face = 1 if gap > 0 else -1; Input.action_press("parry")
			elif f.state == "stagger" or f.state == "recover": Input.action_press("light" if absf(gap) < 50 else ("right" if gap > 0 else "left"))
			elif gap > 60 and i > 30: Input.action_press("right")
		await wait(1)
		if f.state == "stagger" and f.clock > 1.2 and f.clock < 1.22: await snap("parry")
	_free(); await wait(40)
	await keys([[60, ["right"]], [6, []]]); main.hero.m.pos.x = 600; await keys([[16, ["jump"]], [3, ["jump", "heavy"]], [100, []]]); await snap("floodgate")
	await put("Plague Doctor", Vector2(110, 260)); _shoot_boss(); main.foes[0].hp = 34; await _duel()
	await wait(70)
	for r in ["2,3", "3,3", "4,3", "5,3", "6,3", "6,4", "7,3", "7,2", "2,4", "3,4", "4,4", "1,3", "1,4", "2,5", "3,5", "8,3", "9,3"]: Game.visited[r] = true
	main.set_mode("map"); await wait(80); await snap("map"); main.set_mode("pause"); await wait(4); await snap("pause")
	get_tree().quit()
func _shoot_boss() -> void:
	await wait(120); await snap("boss1"); await wait(150); await snap("boss2"); await wait(200); await snap("boss3")
