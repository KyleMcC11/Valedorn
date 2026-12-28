extends "res://tests/vigil.gd"
## Down the Long Fall, past the Named Dead, and the last Horseman. Add --write-movie.
func hold(n: int, keys: Array) -> void:
	for k in keys: Input.action_press(k)
	await wait(n)
	for k in keys: Input.action_release(k)
func at(room: String, x: float, y: float) -> void:
	await put(room, Vector2(x, y)); main.hero.safe_time = 99; main.cam_pos = main._cam_goal(); main.toast_time = 0; main.speech = []; await wait(16)
func _ready() -> void:
	Game.save_path = "user://film_death.json"; seed(7); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []
	for r in Game.RELICS: Game.abilities[r] = true
	for b in ["doctor", "general", "famine"]: Game.flags["boss:" + b] = true
	Game.swaps = 2; Game.max_hp = 8
	await at("The Long Fall", 60, 280); await hold(120, ["right"]); await wait(20)
	await at("The Long Fall", 200, 620); await tap("swap"); await wait(30); await hold(70, ["right"]); await wait(50)
	await at("The Long Fall", 230, 1100); await wait(20); await hold(95, ["right"]); await wait(20)
	await at("The Named Dead", 1600, 300); await hold(100, ["left"]); await wait(20)
	await at("The Named Dead", 900, 640); await tap("swap"); await wait(30); await hold(110, ["left"]); await wait(20)
	await at(HALL, 590, 280); main.hero.safe_time = 0; await wait(40); await hold(40, ["left"]); var d: Death = main.foes[0]; d.hp = 104
	for i in 60 * 45:
		if not is_instance_valid(d) or d.state == "dying": break
		await think(d, main.hero)
	_free(); await wait(330)
	for i in 12:
		if main.mode != "tale": break
		await wait(170); await tap("jump"); await wait(5)
	main.speech = []; await at(HALL, 330, 280); await wait(150); await tap("use"); await wait(130)
	get_tree().quit()
