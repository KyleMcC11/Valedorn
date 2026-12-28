extends "res://tests/play.gd"
## How it feels: solid ground, solid bodies, honest hit boxes, and no press ever lost.
## Run: godot --headless --fixed-fps 60 res://tests/feel.tscn
func rest(f: Foe) -> void: f.go("none", 99.0)
func only(kind: String) -> Foe:
	var k: Foe = null
	for f in main.foes.duplicate():
		if k == null and f.kind == kind: k = f
		else: main.foes.erase(f); f.queue_free()
	return k

func _ready() -> void:
	Game.save_path = "user://test_feel.json"; seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.set_mode("play")
	for a in Game.RELICS: Game.abilities[a] = true
	Game.flags["said:reunion"] = true; var h: Hero = main.hero
	print("Solid ground")
	for q in [["Undercrypt", 480, 300], ["Fields of Want", 640, 560], ["First Vow", 700, 330], ["Old Steps", 330, 740], ["Where Two Stand", 850, 520]]:
		await put(q[0], Vector2(q[1], q[2])); h = main.hero; check(not h.m.buried(main.room, h.m.pos), "put in the ground of %s, he comes out" % q[0])
	var worst := 0; var frames := 0; var sunk := {}
	for r in Game.rooms:
		await put(r.name, Vector2(120, 100) if not r.things.any(func(t): return t.kind == "shrine") else Vector2(r.things.filter(func(t): return t.kind == "shrine")[0].x, r.things.filter(func(t): return t.kind == "shrine")[0].y)); seed(r.name.hash())
		for i in 14:
			h.safe_time = 99; Game.hp = 9
			if main.mode != "play": _free(); await tap("pause"); await tap("jump"); continue
			var k: String = ["left", "right"][randi() % 2]; Input.action_press(k)
			if randf() < 0.5: Input.action_press("jump")
			if randf() < 0.3: Input.action_press("dash")
			for j in 20:
				await wait(1); frames += 1
				if h.m.dash <= 0 and not h.m.climb and h.m.buried(main.room, h.m.pos): worst += 1; sunk["%s %s" % [main.room.name, h.m.pos.round()]] = 1
			for f in main.foes:
				if is_instance_valid(f) and not f.floats and main.room.solid(floori(f.pos.x / 20), floori((f.pos.y - 3) / 20)): sunk["%s in %s %s" % [f.kind, main.room.name, f.pos.round()]] = 1
			_free(); Input.action_release("dash")
	check(worst == 0 and sunk.is_empty(), "running and jumping through every room, nobody is ever in the ground (%d frames) %s" % [frames, sunk.keys().slice(0, 6)])

	print("Solid bodies")
	for q in [["Undercrypt", "pilgrim", 300], ["Barracks", "guard", 260], ["The Silent Nave", "hushed", 300], ["Fields of Want", "reaper", 0], ["Plague Doctor", "doctor", 260], ["Headless General", "general", 260], ["The Empty Table", "famine", 280], ["Where Death Waits", "death", 280], ["The Cradle", "mother", 280]]:
		await put(q[0], Vector2(120, 260)); h = main.hero; h.safe_time = 99; var f := only(q[1]); rest(f); main.room.sealed = false
		if f.boss: f.pos.x = 320
		h.m.pos = f.pos + Vector2(-90, 0); await wait(2); Input.action_press("right"); var least := 999.0
		for i in 60: await wait(1); rest(f); h.safe_time = 9; least = minf(least, f.pos.x - h.m.pos.x)
		_free(); check(least > f.core() + 12.0, "he cannot walk through the %s (nearest %d)" % [q[1], least])
	await put("Barracks", Vector2(200, 260)); h = main.hero; var g := only("guard"); g.pos = Vector2(260, 260); rest(g); h.m.face = 1; Input.action_press("right"); await wait(2); await tap("dash"); await wait(30); _free(); check(h.m.pos.x > g.pos.x + 20, "but he can roll past the guard")
	h.m.pos = g.pos + Vector2(3, 0); await wait(30); check(absf(h.m.pos.x - g.pos.x) >= 26, "and is eased out if he ends up inside him")
	await put("Barracks", Vector2(200, 260)); h = main.hero; g = only("guard"); g.pos = Vector2(330, 260); g.go("chase", 99.0); var close := 999.0
	for i in 150: await wait(1); h.safe_time = 9; g.clock = 9; close = minf(close, absf(g.pos.x - h.m.pos.x))
	check(close >= 26, "nor does the guard walk into him (nearest %d)" % close)

	print("Honest blows")
	for q in [["Undercrypt", "pilgrim", 300], ["The Empty Table", "famine", 280], ["Where Death Waits", "death", 280]]:
		await put(q[0], Vector2(120, q[2])); h = main.hero; h.safe_time = 99; var f := only(q[1]); f.pos = Vector2(320, q[2]); rest(f); var hp0 := f.hp; h.m.pos = Vector2(320 - f.body().size.x / 2 - 50, q[2]); h.m.face = 1; await tap("light"); await wait(20); check(f.hp < hp0, "a blade that reaches the %s wounds it" % q[1])
		rest(f); hp0 = f.hp; h.m.pos.x = 320 - f.body().size.x / 2 - 80; h.act = ""; await wait(2); await tap("light"); await wait(20); check(f.hp == hp0, "and one that falls short does not")

	print("Nothing is lost")
	await put("Undercrypt", Vector2(300, 300)); h = main.hero; only("pilgrim").pos.x = 700; h.m.face = 1; await tap("light"); Input.action_press("left"); await wait(8); await tap("light"); await wait(18); check(h.m.face == -1, "the second blow can turn round"); _free(); await wait(40)
	main.hold = 0.1; await tap("jump"); await wait(8); check(not h.m.grounded, "a jump pressed while a blow holds the picture still"); await wait(60)
	main.hold = 0.1; await tap("dash"); await wait(8); check(h.m.dash > 0, "and a roll"); await wait(60)
	await tap("light"); await wait(9); await tap("parry"); await wait(8); check(h.act == "parry", "a parry cuts a light blow short"); await wait(40)
	var f2: float = h.m.pos.y; await tap("jump"); await wait(3)
	while not h.m.grounded: await wait(1); if h.m.vel.y > 0 and h.m.pos.y > f2 - 14: Input.action_press("parry")
	await wait(4); Input.action_release("parry"); check(h.act == "parry", "a parry pressed just before landing")
	print("\nFEEL: ", "all passed" if fails == 0 else "%d FAILED" % fails); get_tree().quit(fails)
