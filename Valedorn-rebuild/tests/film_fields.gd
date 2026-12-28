extends "res://tests/hunger.gd"
## Out of the crypt and along Harvest Road, then through every room, and a little of Famine. Add --write-movie.
func hold(n: int, keys: Array) -> void:
	for k in keys: Input.action_press(k)
	await wait(n)
	for k in keys: Input.action_release(k)
func settle() -> void: main.hero.safe_time = 99; main.cam_pos = main._cam_goal(); main.toast_time = 0
func _ready() -> void:
	Game.save_path = "user://film_fields.json"; seed(4); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []
	for r in Game.RELICS: Game.abilities[r] = true
	Game.flags["boss:general"] = true; Game.swaps = 2; await put("Floodgate", Vector2(1130, 300)); settle()
	await hold(170, ["right"])
	for i in 5: await tap("light"); await wait(9)
	await hold(30, ["right"]); await tap("swap"); await wait(70); await hold(20, ["right", "jump"]); await hold(75, ["right"]); await wait(50); await tap("swap"); await hold(95, ["right"]); await wait(80)
	for w in [["Broken Mill", 40, 300, "right", 60], ["Broken Mill", 380, 120, "right", 45], ["Broken Mill", 340, 660, "left", 70], ["Fields of Want", 60, 480, "right", 110], ["Fields of Want", 700, 560, "swap", 120], ["Fields of Want", 1040, 560, "right", 70], ["Fields of Want", 1400, 320, "right", 25], ["Fields of Want", 1640, 640, "right", 60], ["The Granary", 60, 300, "right", 45], ["The Granary", 330, 260, "swap", 110]]:
		await put(w[0], Vector2(w[1], w[2])); settle(); main.speech = []
		if w[3] == "swap": await wait(40); await tap("swap"); await wait(w[4] - 40); await tap("swap"); await wait(20)
		else: await hold(w[4], [w[3]]); await wait(20)
	main.speech = []; Game.max_hp = 8; seed(int(OS.get_cmdline_user_args()[0]) if OS.get_cmdline_user_args().size() else 4); await feast(92, 14)
	get_tree().quit()
