extends Node
## Quick pictures of chosen places: godot --fixed-fps 60 res://tests/look.tscn -- <folder> "Room|x|y|e" ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); Game.save_path = "user://look.json"; var main: Node = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true)
	for k in Game.RELICS: Game.abilities[k] = true
	for i in range(1, a.size()):
		var q := a[i].split("|"); Game.flags["said:reunion"] = true
		if q[0] in ["Belfry", "The Silent Nave", "Where Two Stand", "What She Kept", "The Cradle"]: for b in ["doctor", "general", "famine"]: Game.flags["boss:" + b] = true
		main.hero.m = Motor.new(); main.hero.m.pos = Vector2(float(q[1]), float(q[2])); main.hero.m.elara = q.size() > 3; main.hero.act = ""; main.hero.skin(); main.enter(Game.find(q[0])); main.hero.safe_time = 9
		await wait(30); main.banner_time = 0; main.toast_time = 0; await get_tree().process_frame; await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/look%d.png" % [a[0], i])
	get_tree().quit()
## Nothing is drawn while the game runs on; needs --fixed-fps 60.
func wait(n: int) -> void:
	RenderingServer.render_loop_enabled = false
	for i in n: await get_tree().physics_frame
	RenderingServer.render_loop_enabled = true
	for i in 3: await get_tree().process_frame
