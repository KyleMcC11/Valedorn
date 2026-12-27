extends Node
## Saves pictures of every room. Run with a window: godot res://tests/shots.tscn -- <folder> [room]
var main: Node
func _ready() -> void:
	Game.save_path = "user://shots.json"
	var a := OS.get_cmdline_user_args(); var dir: String = a[0] if a.size() > 0 else "user://"
	main = load("res://main.tscn").instantiate(); add_child(main)
	await wait(20); snap(dir + "/title.png"); main.start(true)
	for s in ["ring", "plunge", "mist", "breath"]: Game.abilities[s] = true
	var spots := {"First Vow": [Vector2(500, 300), Vector2(980, 260)], "Old Steps": [Vector2(560, 300), Vector2(540, 660)], "Undercrypt": [Vector2(330, 300)], "Burial Vault": [Vector2(470, 300)], "Broken Bridge": [Vector2(560, 260)], "West Walk": [Vector2(520, 260)],
		"Smithy": [Vector2(470, 300)], "Tree of Vows": [Vector2(300, 620)], "Floodgate": [Vector2(420, 300)], "Sick Ward": [Vector2(480, 260)], "Plague Doctor": [Vector2(300, 260)], "Bell Tower": [Vector2(320, 660)], "Belfry": [Vector2(300, 260)], "Reliquary": [Vector2(300, 180)]}
	for n in spots:
		if a.size() > 1 and not a.slice(1).has(n): continue
		for i in spots[n].size():
			for e in [false, true]:
				if e and i > 0: continue
				main.hero.m.pos = spots[n][i]; main.hero.m.elara = e; main.hero.m.vel = Vector2.ZERO; main.hero.skin(); main.enter(Game.find(n)); main.hero.safe_time = -1; Game.hp = 6; main.banner_time = 0; main.toast_time = 0; main.darkness = 0
				await wait(26); snap("%s/%s%d_%s.png" % [dir, n.replace(" ", ""), i, "dead" if e else "living"])
	get_tree().quit()
## Drawing is off while the game plays on, which is much faster without a graphics card. Needs --fixed-fps 60.
func wait(n: int) -> void:
	RenderingServer.render_loop_enabled = false
	for i in n: await get_tree().physics_frame
	RenderingServer.render_loop_enabled = true
	for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
func snap(p: String) -> void: get_viewport().get_texture().get_image().save_png(p); print(p)
