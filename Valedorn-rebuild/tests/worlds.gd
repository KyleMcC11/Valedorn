extends "res://tests/play.gd"
## Three more enemies, things that are only in one of the two worlds, light that stops one of the two, and candles that
## have to burn together. Run: godot --headless --fixed-fps 60 res://tests/worlds.tscn
func only(kind: String) -> Foe:
	var k: Foe = null
	for f in main.foes.duplicate():
		if k == null and f.kind == kind: k = f
		else: main.foes.erase(f); f.queue_free()
	return k
func be(dead: bool) -> void: main.hero.m.elara = dead; main.hero.skin()

func _ready() -> void:
	Game.save_path = "user://test_worlds.json"; seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.set_mode("play")
	for a in Game.RELICS: Game.abilities[a] = true
	Game.flags["said:reunion"] = true; var h: Hero

	print("The Gallows Hound")
	await put("The Dry Canal", Vector2(380, 300)); h = main.hero; var f := only("hound"); f.world = -1; f.pos = Vector2(560, 300); f.go("chase", 0.1); var hurt := false; var leapt := false
	for i in 300: await wait(1); hurt = hurt or h.act == "hurt"; leapt = leapt or f.state == "strike"
	check(leapt and hurt, "runs in and leaps for the throat")
	await put("The Dry Canal", Vector2(480, 300)); h = main.hero; f = only("hound"); f.world = -1; f.pos = Vector2(570, 300); f.go("windup", 0.3); h.m.face = 1; Game.hp = Game.max_hp; var turned := false
	for i in 90:
		if f.parry_due(h) or (f.state == "strike" and f.pos.distance_to(h.m.pos) < 52): Input.action_press("parry")
		await wait(1); turned = turned or f.state == "kneel"
	_free(); check(turned and Game.hp == Game.max_hp, "can be turned out of the air")

	print("The Last Arbalest")
	await put("Barracks", Vector2(500, 260)); h = main.hero; f = only("archer"); f.pos = Vector2(760, 260); f.go("chase", 0.1); hurt = false; var shot := false
	for i in 240: await wait(1); hurt = hurt or h.act == "hurt"; shot = shot or main.bolts.any(func(b): return b.quarrel)
	check(shot and hurt, "takes aim and looses")
	await put("Barracks", Vector2(560, 260)); h = main.hero; f = only("archer"); f.pos = Vector2(760, 260); f.go("chase", 0.05); h.m.face = 1; var hp0: int = f.hp; turned = false
	for i in 240:
		if main.bolts.any(func(b): return not b.back and absf(b.p.x - h.m.pos.x) < 70): Input.action_press("light")
		else: Input.action_release("light")
		await wait(1); turned = turned or main.bolts.any(func(b): return b.back)
		if f.hp < hp0: break
	_free(); check(turned and f.hp < hp0 and f.state == "kneel", "a struck bolt goes home, and puts him on his knees")
	f.go("chase", 0.05); f.hp = 9; h.m.pos.x = f.pos.x - 34; var x0 := f.pos.x; var kicked := false
	for i in 60: h.safe_time = 9; await wait(1); kicked = kicked or (f.state == "strike" and f.kick)
	check(kicked, "kicks when you stand on his toes")

	print("The Unwed")
	await put("The Empty Nursery", Vector2(560, 280)); h = main.hero; f = only("unwed"); f.pos = Vector2(620, 160); f.world = 0; be(false); hurt = false; var crossed := false
	for i in 420: Game.hp = Game.max_hp; await wait(1); hurt = hurt or h.act == "hurt"; crossed = crossed or f.world == 1
	check(hurt, "dives at the one she shares a world with"); check(crossed, "and crosses over when she has"); check(f.pos.y < 300 and f.pos.x > 0 and f.pos.x < main.room.size().x, "and never leaves the room")

	print("Only in one world")
	await put("The Dry Canal", Vector2(500, 300)); h = main.hero; f = only("hound"); f.world = 1; f.go("none", 99); f.pos = Vector2(540, 300); be(false); hp0 = f.hp
	main.strike(Rect2(500, 240, 80, 60), 5, {}, true); check(f.hp == hp0 and f.absent(), "a living blade passes through the dead"); check(not f.helpless() and not f.firm(), "and so does a living body")
	be(true); main.strike(Rect2(500, 240, 80, 60), 5, {}, true); check(f.hp < hp0, "a dead one does not")
	f.world = 0; f.hp = 40; f.go("chase", 0.1); hurt = false
	for i in 240: await wait(1); hurt = hurt or h.act == "hurt"
	check(not hurt and Game.hp == Game.max_hp, "what is only among the living cannot touch her")

	print("Walls of light")
	for q in [["The Seed Vault", 860, 730, false, "gold stops the living"], ["The Seed Vault", 860, 730, true, "and lets the dead by"]]:
		await put(q[0], Vector2(q[1], 300)); only("none"); be(q[3]); h = main.hero; Input.action_press("left"); await wait(75); _free(); check((h.m.pos.x > 800) != q[3], q[4])
	await put("The Seed Vault", Vector2(740, 300)); only("none"); be(true); h = main.hero; Input.action_press("left"); await wait(60); _free(); check(h.m.pos.x > 690, "blue stops the dead")
	be(false); Input.action_press("left"); await wait(60); _free(); check(h.m.pos.x < 680, "and lets the living by")
	await put("The Seed Vault", Vector2(810, 300), true); only("none"); h = main.hero; await tap("swap"); await wait(4); check(h.m.elara, "nobody changes places inside a wall that would hold them")
	h.m.pos.x = 860; await wait(30); await tap("swap"); await wait(4); check(not h.m.elara, "but beside it, they do")

	print("Candles")
	Game.flags.erase("wick:The Seed Vault"); await put("The Seed Vault", Vector2(600, 300)); only("none"); var w: Array = main.room.things.filter(func(t): return t.kind == "wick"); var dead: Dictionary = w[0] if w[0].note.begins_with("dead") else w[1]; var living: Dictionary = w[1] if w[0] == dead else w[0]
	h = main.hero; be(false); h.m.pos = Vector2(dead.x + 24, 300); h.m.face = -1; await wait(3); await tap("light"); await wait(16); check(main.burning(dead) == 0.0, "his blade will not light her candle")
	be(true); await wait(20); h.m.face = -1; await tap("light"); await wait(16); check(main.burning(dead) > 0.5, "hers will"); check(main.room.solid(12, 12), "the gate stays shut for one flame")
	for i in 60 * 10: h.safe_time = 9; await wait(1)
	check(main.burning(dead) == 0.0, "which burns out"); main.light_wick(Rect2(dead.x - 9, 200, 18, 120), true); await wait(60); main.light_wick(Rect2(living.x - 9, 200, 18, 120), false); await wait(3)
	check(Game.flags.has("wick:The Seed Vault") and not main.room.solid(12, 12), "two together open the gate"); main.enter(Game.find("The Seed Vault")); await wait(3); check(main.burning(dead) == 1.0 and not main.room.solid(12, 12), "for good")

	print("The ferryman's coins")
	h.m.pos = Vector2(170, 300); be(false); await wait(10); var g0: int = Game.grief; await tap("use"); await wait(150); check(Game.grief == g0 + 45, "a coffer gives what it holds (%d)" % (Game.grief - g0)); await tap("use"); await wait(90); check(Game.grief == g0 + 45, "once")
	print("\nWORLDS: ", "ALL GOOD" if fails == 0 else "%d BAD" % fails); get_tree().quit(fails)
