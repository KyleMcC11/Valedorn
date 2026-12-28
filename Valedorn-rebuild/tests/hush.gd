extends "res://tests/play.gd"
## The door in the Belfry, and the monks who listen beyond it. Run: godot --headless --fixed-fps 60 res://tests/hush.tscn
const NAVE := "The Silent Nave"
func alone(at: float) -> Hushed:   # one monk, everyone else sent away
	var h: Hushed = null
	for f in main.foes:
		if h == null: h = f
		else: f.queue_free()
	var one: Array[Foe] = [h]; main.foes = one; h.pos = Vector2(at, 640); h.home = h.pos; return h

func _ready() -> void:
	Game.save_path = "user://test_hush.json"; seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(25); main.start(true)
	for r in Game.RELICS: Game.abilities[r] = true
	print("The door")
	Game.flags["boss:doctor"] = true; Game.flags["boss:general"] = true; await put("Belfry", Vector2(190, 260)); await tap("use"); await wait(10)
	check(main.mode == "end" and main.room.name == "Belfry", "it stays shut while a seal is still held"); await wait(40); await tap("jump"); await wait(20)
	Game.flags["boss:famine"] = true; await put("Belfry", Vector2(190, 260)); await tap("use"); await wait(20); check(main.room.name == NAVE and main.mode == "play", "three seals broken, it leads into the Silent Nave")
	await wait(20); await tap("use"); await wait(20); check(main.room.name == "Belfry", "and back again")
	print("The Hushed")
	await put(NAVE, Vector2(1190, 640)); var h := alone(1300); main.hero.m.elara = true; main.hero.skin(); Input.action_press("right"); await wait(24); _free(); await wait(6)
	check(h.state == "pray" and h.pos.x - main.hero.m.pos.x < 90, "Elara can walk close without waking him (%d away)" % (h.pos.x - main.hero.m.pos.x))
	await tap("light"); await wait(10); check(h.state != "pray", "a blow wakes him")
	await put(NAVE, Vector2(1150, 640)); h = alone(1300); await wait(60); check(h.state == "pray", "he does not hear Caelen standing still")
	Input.action_press("right"); await wait(16); _free(); await wait(4); check(h.state != "pray", "he hears Caelen's boots")
	for jumps in [false, true]:
		await put(NAVE, Vector2(1200, 640)); h = alone(1290); h.face = -1; h.low = false; h.go("windup", 0.3); var hurt := false; Game.hp = Game.max_hp
		for i in 90:
			var soon := false
			for w in h.waves: if w.way < 0 and w.x - main.hero.m.pos.x < 46 and w.x > main.hero.m.pos.x: soon = true
			if jumps and soon and main.hero.m.grounded: Input.action_press("jump")
			await wait(1); hurt = hurt or main.hero.act == "hurt"
			if h.state == "chase": h.clock = 9.0
		_free(); check(hurt != jumps, "the wave from his bell %s" % ("can be jumped" if jumps else "can hurt you"))
	await put(NAVE, Vector2(1250, 640)); h = alone(1300); h.face = -1; h.low = true; h.go("windup", 0.4); main.hero.m.face = 1; var turned := false
	for i in 60:
		if h.parry_due(main.hero) and main.hero.act == "": Input.action_press("parry")
		await wait(1); turned = turned or h.state == "kneel"
	_free(); check(turned, "his sweep can be turned aside")
	for i in 400:
		if not is_instance_valid(h) or h.state == "dying": break
		Game.hp = Game.max_hp; main.hero.m.face = 1 if h.pos.x > main.hero.m.pos.x else -1
		if absf(h.pos.x - main.hero.m.pos.x) > 50: Input.action_press("right" if main.hero.m.face > 0 else "left"); await wait(3); _free()
		else: await tap("light"); await wait(8)
	check(not is_instance_valid(h) or h.state == "dying", "he can be cut down"); await wait(150)
	await put(NAVE, Vector2(1860, 640)); alone(700); Input.action_press("right"); await wait(50); _free(); check(main.room.name == "The Long Fall", "beyond the crypt the way goes down")
	print("\nHUSH: ", "all passed" if fails == 0 else "%d FAILED" % fails); DirAccess.remove_absolute(Game.save_path); get_tree().quit(fails)
