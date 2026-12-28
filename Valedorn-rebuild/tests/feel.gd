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
	print("The way they move")
	for e in [false, true]:
		var nm := "Elara" if e else "Caelen"; await put("Undercrypt", Vector2(300, 300), e); h = main.hero
		for f in main.foes: f.queue_free()
		main.foes.clear(); h.safe_time = 0; Input.action_press("right"); var n := 0
		while absf(h.m.vel.x) < Motor.RUN[int(e)] * 0.98 and n < 60: await wait(1); n += 1
		check(n <= 7, "%s is at full speed in %d frames" % [nm, n]); await wait(50); var jumps := 0; var plain := 0; var last := 0.0; var last2 := 0.0; var was: float = h.position.x - main.cam.position.x; var was2: float = roundf(h.m.pos.x) - roundf(main.cam_pos.x); var seen := {}
		for i in 60:
			await wait(1); var now: float = h.position.x - main.cam.position.x; seen[h.step_at] = true
			var now2: float = roundf(h.m.pos.x) - roundf(main.cam_pos.x)
			if absf(now - was) > 0.5: jumps += int(signf(now - was) == -last); last = signf(now - was)
			if absf(now2 - was2) > 0.5: plain += int(signf(now2 - was2) == -last2); last2 = signf(now2 - was2)
			was = now; was2 = now2
		check(jumps == 0, "and does not tremble against the picture (%d times a second; rounding each alone would be %d)" % [jumps, plain]); check(seen.size() >= 14, "through %d different pictures" % seen.size())
		Input.action_release("right"); n = 0
		while absf(h.m.vel.x) > 1 and n < 60: await wait(1); n += 1
		check(n <= 7, "and stops in %d" % n); await wait(20)
	await put("Undercrypt", Vector2(480, 300)); h = main.hero; var foe := only("pilgrim"); rest(foe); foe.hp = 60; foe.pos = Vector2(520, 300); h.m.pos = Vector2(520, 215); h.m.vel = Vector2.ZERO; h.m.grounded = false; await wait(2)
	Input.action_press("down"); var bounced := 0; var low := 0.0
	for i in 100:
		if h.act == "" and not h.m.grounded: Input.action_press("light")
		else: Input.action_release("light")
		var v0: float = h.m.vel.y; await wait(1)
		if v0 > -100 and h.m.vel.y < -300: bounced += 1
	_free(); Input.action_release("down"); check(bounced >= 2 and foe.hp < 60, "a strike downward throws them back up, again and again (%d)" % bounced)
	await wait(60); foe.hp = 60; foe.pos = Vector2(520, 215); foe.floats = true; h.m.pos = Vector2(520, 300); await wait(3); Input.action_press("up"); await tap("light"); await wait(16); Input.action_release("up"); check(foe.hp < 60, "a strike upward reaches what is overhead")
	print("The way the others move")
	for q in ["pilgrim", "guard", "reaper", "hound", "archer", "sister"]:
		await put("Undercrypt", Vector2(300, 300)); h = main.hero; h.safe_time = 999
		for f in main.foes: f.queue_free()
		main.foes.clear(); var f: Foe = {guard = Guard, reaper = Reaper, hound = Hound, archer = Arbalest}.get(q, Foe).new(); f.setup(q, Vector2(700 if q != "archer" else 760, 300 if q != "sister" else 270), main); main.add_child(f); main.foes.append(f); f.go("chase", 99.0); await wait(1)
		var top := 0.0; var jolt := 0.0; var was: float = f.pos.x; var v0 := 0.0; var seen := {}; var ticks := 0; var full := 0; var speed: float = Foe.INFO[q].speed
		for i in 70:
			await wait(1); f.clock = 99.0
			if f.state != "chase": break
			var v: float = (f.pos.x - was) * 60.0; was = f.pos.x; jolt = maxf(jolt, absf(v - v0)); v0 = v; seen[f.cell] = true; ticks += 1
			if full == 0 and absf(v) > speed * 0.95: full = ticks
		check(full >= 6 and full <= 20 and jolt < speed * 0.2, "%s gathers speed (%d frames, never more than %d%% at once)" % [q, full, roundi(jolt / speed * 100)]); check(seen.size() >= 14, "through %d pictures" % seen.size())
		h.m.pos.x = f.pos.x + 90; var narrow := 9.0; var turned := 0
		for i in 20:
			await wait(1); f.clock = 99.0; narrow = minf(narrow, f.spr.scale.x)
			if turned == 0 and f.look_x >= 1.0: turned = i + 1
		check(narrow < 0.6 and turned >= 4 and turned <= 12, "and turns round in %d frames" % turned)
	print("A roll or a dash always ends")
	var tried := 0; var held := {}
	for r in Game.rooms:
		for x in range(20, int(r.size().x) - 20, 10):
			for row in range(2, r.lines):
				var y: float = row * 20.0; if not (r.solid(floori(x / 20.0), row, false, 0) or r.slope(floori(x / 20.0), row)) or r.solid(floori(x / 20.0), row - 1, false, 0): continue
				for way in [-1, 1]:
					for who in [false, true]:
						for up in ([0, 26] if who else [0]):
							var m := Motor.new(); m.elara = who; var t := r.top(x, row); m.pos = Vector2(x, (t if t != INF else y) - up); m.grounded = up == 0; m.face = way; m.ax = way
							if m.hits(r, m.pos - Vector2(0, 11)): continue
							tried += 1; m.air_dash = true; m.dash_press = true; m.step(1 / 60.0, r); m.dash_press = false
							for k in 40: m.step(1 / 60.0, r)
							if m.dash > 0.0: held["%s %s %d,%d %s" % [r.name, "Elara" if who else "Caelen", x, y, "left" if way < 0 else "right"]] = true
	check(tried > 5000 and held.is_empty(), "%d of them, in every room, both ways (%d never ended) %s" % [tried, held.size(), str(held.keys().slice(0, 6))])
	print("The next room is ready before the door")
	for q in ["Sick Ward", "Red Keep", "Fields of Want", "The Long Fall", "Where Two Stand"]:
		var r: Room = Game.find(q); await put(q, Vector2(100, 100)); var z := Time.get_ticks_msec()
		while Time.get_ticks_msec() - z < 4000 and (main.ahead.line.size() or Ahead._head != ""): await wait(1); OS.delay_msec(4)
		var missing := []
		for o in Ahead.neighbours(r): for n in Ahead.TABLE.data[o.name]: if not Ahead._tex.has(n): missing.append(n)
		check(missing.is_empty(), "around %s, in %d ms %s" % [q, Time.get_ticks_msec() - z, str(missing)])
	print("Nobody is left wondering where to go")
	Game.fresh(); Game.abilities["ring"] = true; await put("Tree of Vows", Vector2(230, 620)); await wait(10)
	check(main.near.get("kind", "") == "hint" and "twice" in main.near.note, "the tree says its branches are out of reach"); check(Game.road()[1] == "Smithy", "the map points under West Walk")
	await put("West Walk", Vector2(310, 260)); for f in main.foes: f.queue_free()
	main.foes.clear(); await wait(10); check("{down}" in main.near.get("note", ""), "the boards in West Walk say how to drop through")
	for n in 3:
		Input.action_press("down"); await wait(4); await tap("jump"); Input.action_release("down"); await wait(50)
	check(main.room.name == "Smithy", "and dropping through them leads to the Smithy: " + main.room.name)
	var steps := []
	Game.fresh()
	for q in Game.ROAD:
		steps.append(Game.road() == q and Game.find(q[1]) != null)
		if q[0].begins_with("boss:"): Game.flags[q[0]] = true
		else: Game.abilities[q[0]] = true
	check(steps.all(func(x): return x) and Game.road().is_empty(), "the road runs from the first room to the last, %d steps" % steps.size())
	print("\nFEEL: ", "all passed" if fails == 0 else "%d FAILED" % fails); get_tree().quit(fails)
