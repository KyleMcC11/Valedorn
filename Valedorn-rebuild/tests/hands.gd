extends "res://tests/play.gd"
## Menus, keys, buttons, options, keeping and offerings. godot --headless --fixed-fps 60 res://tests/hands.tscn
func press(e: InputEvent) -> void:
	e.pressed = true; Input.parse_input_event(e); await wait(3); var u := e.duplicate(); u.pressed = false; Input.parse_input_event(u); await wait(3)
func button(n: int) -> void: var e := InputEventJoypadButton.new(); e.button_index = n as JoyButton; await press(e)
func keyed(k: int) -> void: var e := InputEventKey.new(); e.physical_keycode = k as Key; await press(e)
func stick(axis: int, v: float) -> void: var e := InputEventJoypadMotion.new(); e.axis = axis as JoyAxis; e.axis_value = v; Input.parse_input_event(e); await wait(1)
func _ready() -> void:
	Game.save_path = "user://hands.json"; Game.settings_path = "user://hands_settings.json"
	for f in [Game.save_path, Game.settings_path]: if FileAccess.file_exists(f): DirAccess.remove_absolute(f)
	Game.keys = Game.KEYS.duplicate(); Game.pads = Game.PADS.duplicate(); Game.bind()
	main = load("res://main.tscn").instantiate(); add_child(main); await wait(30)
	check(main.mode == "title" and not main.has_save, "a first start has nothing to continue")
	await button(JOY_BUTTON_A); check(main.mode == "tale" and Game.pad, "A on the controller begins"); await wait(30); await button(JOY_BUTTON_START); await wait(5); check(main.mode == "play", "Start skips the prologue")
	check(main.lesson != "" and "Stick" in Game.named(main.lesson), "the first lesson names the buttons"); await keyed(KEY_F9); check("D" in Game.named(main.lesson) and not Game.pad, "and the keys, once a key is touched")
	await stick(JOY_AXIS_LEFT_X, 1.0); await wait(40); await stick(JOY_AXIS_LEFT_X, 0.0); check(Game.flags.has("taught:move"), "walking with the stick is learnt")
	# every action has a key and a button, or a way through the menus
	for a in Game.KEYS: check(Game.keys.has(a) and (Game.pads.has(a) or a == "vows"), "%s has a key and a button" % a)
	# a ladder with the stick
	for r in Game.rooms:
		var found := false
		for x in r.cols:
			for y in range(3, r.lines - 1):
				if r.at(x, y) == "H" and r.at(x, y - 2) == "H" and r.at(x, y + 1) == "#" and not found:
					found = true; await put(r.name, Vector2(x * 20 + 10, (y + 1) * 20)); main.foes.map(func(f): f.queue_free()); main.foes.clear(); await wait(10); var y0: float = main.hero.m.pos.y
					await stick(JOY_AXIS_LEFT_Y, -1.0); await wait(40); await stick(JOY_AXIS_LEFT_Y, 0.0); check(main.hero.m.pos.y < y0 - 20, "the stick climbs the ladder in " + r.name)
		if found: break
	# menus
	await put("First Vow", Vector2(300, 300)); await button(JOY_BUTTON_START); check(main.mode == "pause", "Start rests")
	for i in 3: await button(JOY_BUTTON_DPAD_DOWN)
	await wait(10); await button(JOY_BUTTON_A); check(main.mode == "vows", "the Two Vows open from there"); await button(JOY_BUTTON_START); await wait(5)
	if main.mode == "play": await button(JOY_BUTTON_START)
	check(main.mode == "pause", "and lead back"); main.choice = 1; await wait(12); await keyed(KEY_SPACE); check(main.mode == "options", "options")
	for i in 8: await keyed(KEY_A)
	check(Game.music == 0 and AudioServer.is_bus_mute(AudioServer.get_bus_index("Music")), "music can be silenced"); main.choice = 3; await keyed(KEY_SPACE); check(not Game.shaking, "and the shaking stopped")
	await keyed(KEY_ESCAPE); check(main.mode == "pause", "back"); main.choice = 2; await wait(12); await keyed(KEY_SPACE); check(main.mode == "controls", "keys and buttons"); await wait(15)
	main.choice = Game.DOES.keys().find("light"); await keyed(KEY_SPACE); check(Game.waiting == "light", "asks for a key"); await keyed(KEY_K); check(Game.keys.light == KEY_K and Game.keys.heavy == KEY_J, "and two keys change places")
	await wait(15); main.choice = Game.DOES.keys().find("jump"); await keyed(KEY_SPACE); await button(JOY_BUTTON_B); check(Game.pads.jump == JOY_BUTTON_B and Game.pads.dash == JOY_BUTTON_A, "so do two buttons")
	Game.keys = {}; Game.pads = {}; Game.read_settings(); check(Game.keys.get("light") == KEY_K and Game.pads.get("jump") == JOY_BUTTON_B and Game.music == 0, "all of it is there next time")
	await wait(15); main.choice = Game.DOES.size(); await keyed(KEY_SPACE); check(Game.keys.light == KEY_J and Game.pads.jump == JOY_BUTTON_A, "and can be put back"); await keyed(KEY_ESCAPE); await keyed(KEY_ESCAPE); check(main.mode == "play", "and on")
	# keeping
	await put("Plague Doctor", Vector2(200, 260)); var d: Foe = main.foes[0]; d.hp = 1; d.hurt(5, 0, true); await wait(260)
	var had: int = Game.grief; check(had > 0, "a seal leaves grief (%d)" % had); Game.fresh(); check(Game.read_save() and Game.flags.has("boss:doctor"), "a broken seal is kept without praying"); check(Game.grief >= 0, "")
	# offerings
	Game.grief = 500; main.set_mode("offer"); await wait(20); await keyed(KEY_SPACE); check(Game.step_of("blade") == 1 and Game.grief == 440, "grief buys a keener edge")
	var total := 0; for i in 12: total += main._edge(3)
	check(total == 42, "which cuts a sixth deeper (%d for 36)" % total); await keyed(KEY_ESCAPE); check(main.mode == "play", "and one leaves")
	# leaving, coming back, beginning again
	await keyed(KEY_ESCAPE); main.choice = 4; await wait(12); await keyed(KEY_SPACE); check(main.mode == "title" and main.has_save, "leaving for the title"); await wait(20); main.choice = 1; await keyed(KEY_SPACE); check(main.mode == "anew", "a new vow asks first")
	await wait(15); await keyed(KEY_SPACE); check(main.mode == "title" and Game.flags.has("boss:doctor"), "and no keeps everything"); await wait(20); main.choice = 0; await keyed(KEY_SPACE); check(main.mode == "play" and Game.flags.has("boss:doctor"), "continue goes on")
	print("HANDS: ", "ALL GOOD" if fails == 0 else "%d BAD" % fails); get_tree().quit()
