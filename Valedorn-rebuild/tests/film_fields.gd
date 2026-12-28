extends "res://tests/hunger.gd"
## Out of the crypt and along Harvest Road, then a little of Famine. Add --write-movie.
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
	main.speech = []; Game.max_hp = 8; await put("The Empty Table", Vector2(110, 300)); main.toast_time = 0; await feast(40, 15)
	get_tree().quit()
