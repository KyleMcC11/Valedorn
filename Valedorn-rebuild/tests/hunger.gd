extends "res://tests/play.gd"
## Fights the reapers and Famine with simulated keys. Run: godot --headless --fixed-fps 60 res://tests/hunger.tscn
func _ready() -> void:
	Game.save_path = "user://test_hunger.json"; seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(25); main.start(true)
	for r in Game.RELICS: Game.abilities[r] = true
	var gate := Game.find("Floodgate"); check(gate.solid(63, 12), "the way to the fields is shut while the General stands"); Game.flags["boss:general"] = true; check(not gate.solid(63, 12), "and opens when he falls")
	await put("Floodgate", Vector2(1240, 300)); Input.action_press("right"); await wait(50); _free(); check(main.room.name == "Harvest Road", "the gate leads out onto Harvest Road")
	print("Starved Reaper")
	await put("Harvest Road", Vector2(540, 279)); var r: Foe = main.foes[0]; r.pos = Vector2(590, r.pos.y); r.go("chase", 0.1); var hurt := false
	for i in 200: await wait(1); hurt = hurt or main.hero.act == "hurt"
	check(hurt, "his scythe can hurt you")
	await put("Harvest Road", Vector2(540, 279)); r = main.foes[0]; r.pos = Vector2(585, r.pos.y); r.face = -1; r.go("windup", 0.52); main.hero.m.face = 1; var turned := false
	for i in 90:
		if r.parry_due(main.hero) and main.hero.act == "": Input.action_press("parry")
		await wait(1); turned = turned or r.state == "kneel"
	_free(); check(turned, "his scythe can be turned aside")
	for i in 400:
		if not is_instance_valid(r) or r.state == "dying": break
		Game.hp = Game.max_hp; main.hero.m.face = 1 if r.pos.x > main.hero.m.pos.x else -1
		if absf(r.pos.x - main.hero.m.pos.x) > 50: Input.action_press("right" if main.hero.m.face > 0 else "left"); await wait(3); _free()
		else: await tap("light"); await wait(8)
	check(not is_instance_valid(r) or r.state == "dying", "he can be cut down"); await wait(150)
	print("Famine, the Empty King")
	for mv in ["reap_up", "turn_up", "lift", "draw", "call"]:
		await put("The Empty Table", Vector2(330, 300)); var f: Famine = main.foes[0]; f.pos = Vector2(420, 300); f.face = -1; f.fresh = false; f.go(mv, 0.4); hurt = false
		for i in 330:
			Game.hp = Game.max_hp; await wait(1); hurt = hurt or main.hero.act == "hurt"
			if f.state in ["chase", "rest"]: f.clock = 9.0; f.hit_done = true
		check(hurt, "his %s can hurt you" % {reap_up = "reaping", turn_up = "backswing", lift = "black wheat", draw = "hunger", call = "locusts"}[mv])
	await put("The Empty Table", Vector2(330, 300)); await wait(90); check(main.room.sealed, "the hall closes behind you")
	Game.max_hp = 7; var won := false; var tries := 0
	while not won and tries < 10: tries += 1; won = await feast()
	check(won, "he can be beaten (attempt %d, %d life left)" % [tries, Game.hp]); await wait(260)
	check(Game.flags.has("boss:famine") and not main.room.sealed, "the third seal breaks and the hall opens"); check(Game.max_hp == 8, "your life grows"); check(main.mode == "tale", "his tale is told")
	print("\nHUNGER: ", "all passed" if fails == 0 else "%d FAILED" % fails); DirAccess.remove_absolute(Game.save_path); get_tree().quit(fails)

func feast(start := 92, limit := 120) -> bool:
	await put("The Empty Table", Vector2(110, 300)); Game.flasks = 3; var d: Famine = main.foes[0]; var h: Hero = main.hero; d.hp = start
	for i in 60 * limit:
		if not is_instance_valid(d) or d.state == "dying": _free(); return true
		if Game.hp <= 0: _free(); print("        he had %d left" % d.hp); await wait(170); return false
		if Input.is_action_pressed("light") or Input.is_action_pressed("parry") or Input.is_action_pressed("heavy") or Input.is_action_pressed("dash"): _free(); await wait(1); continue
		var gap := d.pos.x - h.m.pos.x; var open := d.state in ["kneel", "choke", "rest", "sow", "swarm", "lift", "call"]; var near := absf(gap) <= 54
		if near or h.act != "" or main.mode != "play" or not h.m.grounded: _free()
		Input.action_release("flask")
		if h.m.grounded: Input.action_release("jump")
		if main.mode == "finish": await wait(1); continue
		if d.helpless() and absf(gap) < 66 and h.act in ["", "parry"]: Input.action_press("heavy"); await wait(1); continue
		if h.act == "" or (h.act == "light" and not h.queued and open):
			var over := false; var cut := false; var run := 0; var way := 1 if gap > 0 else -1
			for q in d.loose:
				if q.k == "spear" and q.wait < 0.34 and q.t > 0.25 and absf(q.p.x - h.m.pos.x) < 24: run = 1 if h.m.pos.x > q.p.x else -1
				if q.k == "swarm" and q.wait <= 0 and absf(q.p.x - h.m.pos.x) < 74 and (q.p.x - h.m.pos.x) * q.way < 0: cut = q.p.y > 250 ; over = cut and absf(q.p.x - h.m.pos.x) < 36
				if cut and h.act == "": h.m.face = 1 if q.p.x > h.m.pos.x else -1; break
			if d.parry_due(h) and h.m.grounded: h.m.face = way; Input.action_press("parry")
			elif over: Input.action_press("jump")
			elif cut: Input.action_press("light")
			elif d.state in ["draw", "gape", "gorge"]: _free(); Input.action_press("left" if gap > 0 else "right")
			elif run != 0: _free(); Input.action_press("right" if run > 0 else "left")
			elif Game.hp <= 3 and Game.flasks > 0 and open and not near: Input.action_press("flask")
			elif d.state in ["reap_up", "turn_up", "reap", "back"]: _free()
			elif not near: Input.action_press("right" if gap > 0 else "left")
			else: h.m.face = way; Input.action_press("light")
		await wait(1)
	_free(); return false
