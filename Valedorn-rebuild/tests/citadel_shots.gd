extends Node
## Pictures of the Crimson Citadel. godot --path . res://tests/citadel_shots.tscn -- <folder>
const SPOTS := [["Outer Wall", 1000, 240, false], ["Outer Wall", 420, 260, true], ["Watchfire", 400, 260, false], ["Barracks", 420, 260, false], ["Barracks", 1000, 260, true], ["Siege Lift", 500, 260, false], ["Siege Lift", 300, 980, false], ["Cinder Well", 320, 598, false], ["Cinder Well", 560, 260, true], ["Iron Foundry", 200, 260, false], ["Iron Foundry", 900, 240, false], ["Red Keep", 420, 240, false], ["Red Keep", 1100, 260, true], ["Headless General", 260, 260, false], ["Belfry", 340, 260, false], ["Old Steps", 320, 300, false]]
func _ready() -> void:
	var dir: String = OS.get_cmdline_user_args()[0]; Game.save_path = "user://shots.json"
	var main: Node = load("res://main.tscn").instantiate(); add_child(main); await get_tree().create_timer(0.3).timeout
	main.start(true); for a in Game.RELICS: Game.abilities[a] = true
	var i := 0
	for s in SPOTS:
		main.hero.m = Motor.new(); main.hero.m.pos = Vector2(s[1], s[2]); main.hero.m.elara = s[3]; main.hero.act = ""; main.hero.skin(); main.enter(Game.find(s[0])); main.toast_time = 0; Game.hp = 6; main.hero.safe_time = 9
		for k in 45: await get_tree().physics_frame
		main.banner_time = 0; main.cam_pos = main._cam_goal(); await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%02d.png" % [dir, i]); i += 1
	for r in Game.rooms:
		for a in r.span.x: for b in r.span.y: Game.visited["%d,%d" % [r.cell.x + a, r.cell.y + b]] = true
	main.set_mode("map"); for k in 5: await get_tree().physics_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/99.png" % dir); get_tree().quit()
