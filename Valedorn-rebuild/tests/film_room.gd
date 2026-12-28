extends "res://tests/play.gd"
## Records one climb of Old Steps, always the same way, so that two versions can be laid side by side.
## godot --write-movie out.avi --fixed-fps 60 res://tests/film_room.tscn
func hold(n: int, a: Array) -> void:
	_free(); Input.action_release("up")
	for k in a: Input.action_press(k)
	await wait(n)
func until(a: Array, ok: Callable, most := 300) -> void:
	await hold(1, a)
	for i in most:
		if ok.call(): break
		await wait(1)
	_free(); Input.action_release("up")
func _ready() -> void:
	Game.save_path = "user://film_room.json"; seed(3); main = load("res://main.tscn").instantiate(); add_child(main); await wait(20); main.start(true); main.toast_time = 0
	if "awaiting" in main: main.set("awaiting", "")
	if main.mode != "play": main.mode = "play"
	Game.abilities["ring"] = true
	await put("Old Steps", Vector2(560, 1020)); main.cam_pos = main._cam_goal(); await wait(30)
	var h = main.hero
	await until(["left"], func(): return h.m.pos.x < 394); await until(["up"], func(): return h.m.pos.y <= 660.5, 500); await wait(6)
	await until(["right"], func(): return main.foes.is_empty() or main.foes[0].pos.x - h.m.pos.x < 46, 90)
	for i in 5: await hold(3, ["light"]); await hold(17, [])
	await until(["left"] if h.m.pos.x > 430 else ["right"], func(): return absf(h.m.pos.x - 430) < 3); await until(["up"], func(): return h.m.pos.y <= 300.5, 500); await hold(30, [])
	await until(["left"], func(): return h.m.pos.x < 432, 60); await hold(16, ["left", "jump"]); await until(["left"], func(): return h.m.grounded, 80); await hold(24, [])
	await hold(3, ["swap"]); await hold(70, []); await hold(3, ["swap"]); await hold(50, [])
	get_tree().quit()
