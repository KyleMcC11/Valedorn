extends Node
## Pictures of the ending screens: godot --fixed-fps 60 res://tests/look_tales.tscn -- <folder> id ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); Game.save_path = "user://look.json"; var main: Node = load("res://main.tscn").instantiate(); add_child(main)
	for i in 10: await get_tree().physics_frame
	main.start(true); var n := 0
	for id in a.slice(1):
		var pages: int = Story.TALES[id].size() if Story.TALES.has(id) else 1
		for p in pages:
			if Story.TALES.has(id): main.tell(id); main.leaf = p
			elif id == "chooseall":
				for r in Game.rooms: Game.flags["memory:" + r.name] = true
				main.set_mode("choose"); main.choice = 3
			else: main.closing = 4; main.set_mode(id)
			main.mode_time = 2.6
			for i in 4: await get_tree().process_frame
			await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/t%02d.png" % [a[0], n]); n += 1
	get_tree().quit()
