extends "res://tests/film.gd"
## A slow look through the layers. godot --write-movie out.avi --fixed-fps 30 res://tests/depth_film.tscn -- <picture folder>
func glide(room: String, at: Vector2, a: Vector2, b: Vector2, n: int, elara := false, swap := false) -> void:
	await put(room, at, elara); main.near = {}; main.banner_time = 0; main.set_mode("view")
	for f in main.foes: f.visible = false
	for i in n:
		main.cam_pos = a.lerp(b, smoothstep(0.0, 1.0, i / float(n)))
		if swap and i == n / 2: main.hero.m.elara = not main.hero.m.elara; main.hero.skin(); main.exchanged()
		await wait(1)
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); if a.size() > 0: dir = a[0]
	Game.save_path = "user://film.json"; main = load("res://main.tscn").instantiate(); add_child(main); await wait(30); main.start(true); main.toast_time = 0; main.banner_time = 0
	for s in Game.RELICS: Game.abilities[s] = true
	# layers off, then on, standing still
	await put("Broken Bridge", Vector2(560, 260)); main.banner_time = 0; main.hero.m.pos.x = 500; main.toggle(6) if false else main.toggle(6); await wait(50); await snap("off"); main.toggle(6); await wait(10); await snap("on"); await wait(40)
	await glide("Broken Bridge", Vector2(560, 260), Vector2(0, 0), Vector2(640, 0), 330, false, true)
	await put("First Vow", Vector2(120, 300)); main.banner_time = 0; Input.action_press("right"); await wait(330); _free()
	await glide("Tree of Vows", Vector2(300, 620), Vector2(0, 360), Vector2(0, 60), 200)
	await put("Undercrypt", Vector2(420, 300)); main.banner_time = 0
	for f in main.foes: f.pos = Vector2(1200, 300)
	Input.action_press("right"); await wait(120); Input.action_press("swap"); await wait(3); Input.action_release("swap"); await wait(120); _free()
	get_tree().quit()
