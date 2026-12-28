extends Node
## Pictures of the screens and of moving things: godot --fixed-fps 60 res://tests/look_ui.tscn -- <folder>
var main: Node
var dir := ""
func snap(i: int) -> void:
	for k in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/look%d.png" % [dir, i])
func frames(n: int) -> void:
	RenderingServer.render_loop_enabled = false   # nothing is drawn while the game runs on; needs --fixed-fps 60
	for k in n: await get_tree().physics_frame
	RenderingServer.render_loop_enabled = true
func go(r: String, p: Vector2, e := false) -> void:
	main.set_mode("play"); main.hero.m = Motor.new(); main.hero.m.pos = p; main.hero.m.elara = e; main.hero.act = ""; main.hero.skin(); main.enter(Game.find(r)); main.hero.safe_time = 9; main.toast_time = 0; await frames(12); main.banner_time = 0
func _ready() -> void:
	dir = OS.get_cmdline_user_args()[0]; Game.save_path = "user://look.json"; main = load("res://main.tscn").instantiate(); add_child(main); await frames(40); await snap(1)
	main.start(true); for k in Game.RELICS: Game.abilities[k] = true
	for i in 9: Game.flags["memory:%d" % i] = true
	for i in [0, 1, 2, 4, 6]: Game.swear(i)
	main.set_mode("vows"); main.choice = 6; await snap(2); main.set_mode("pause"); await snap(3)
	await go("Old Steps", Vector2(430, 660)); main.foes[0].pos.x = 560; Input.action_press("up"); await frames(50); await snap(4); Input.action_release("up")
	await go("Undercrypt", Vector2(900, 300), true); Game.mana = 100; main.starfall(main.hero.m.pos); main.hold = 0; await frames(7); await snap(5)
	await go("Barracks", Vector2(330, 260)); main.foes[0].pos.x = 400; main.hero.begin("light", 0.36); await frames(7); await snap(6)
	await go("Sick Ward", Vector2(700, 260)); await snap(7); await go("Tree of Vows", Vector2(300, 620)); await snap(8)
	get_tree().quit()
