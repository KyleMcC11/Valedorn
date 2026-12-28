extends "res://tests/play.gd"
## The Cradle of Sin: two at once, Vaelith, the choice and all four endings. godot --headless --fixed-fps 60 res://tests/cradle.tscn
const BED := "The Cradle"

func _ready() -> void:
	Game.save_path = "user://test_cradle.json"; seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(25); main.start(true)
	for r in Game.RELICS: Game.abilities[r] = true
	for b in ["doctor", "general", "famine", "death"]: Game.flags["boss:" + b] = true
	print("Side by side")
	await put("Where Two Stand", Vector2(600, 240)); check(main.beloved != null, "the other one is there"); check(main.mode == "talk", "they speak, the first time"); await through()
	check(main.beloved.elara != main.hero.m.elara, "and is the other one"); var n: int = Game.swaps; await tap("swap"); await wait(20); check(main.beloved.elara != main.hero.m.elara and Game.swaps == n, "they trade places and she gains nothing by it")
	await put("Where Two Stand", Vector2(860, 500)); Input.action_press("left"); await wait(60); _free(); await wait(20); check(main.beloved.pos.distance_to(main.hero.m.pos) < 60, "and follows")
	await put("Where Two Stand", Vector2(1690, 400)); var prey: Foe = null
	for f in main.foes:
		if f.kind == "hushed" and f.pos.y == 400: prey = f
		elif f.kind == "guard": f.pos.x = 1100      # a guard would turn the blow
	prey.pos.x = main.beloved.pos.x - 60 if main.beloved.pos.x < main.hero.m.pos.x else main.beloved.pos.x + 60; var h0 := prey.hp; main.beloved.wait = 0.0; main.beloved.answer(); await wait(30); check(prey.hp < h0, "and strikes when you strike")
	await put("Where Two Stand", Vector2(1830, 400)); await tap("use"); await wait(10); check(main.room.name == "What She Kept", "the stair leads down to her"); await put("What She Kept", Vector2(90, 280)); await wait(5); await tap("use"); await wait(10); check(main.room.name == "Where Two Stand", "and the door leads back")

	print("Vaelith")
	await put(BED, Vector2(30, 280)); await wait(40); check(not main.room.sealed and main.foes[0].state == "idle", "she waits until you come in")
	Input.action_press("right"); await wait(50); _free(); check(main.room.sealed and main.foes[0].state != "idle", "the room closes behind you")
	for mv in ["claw_up", "turn_up", "reach", "slam_up"]:
		await put(BED, Vector2(330, 280)); var f := waiting(Vector2(420, 280)); f.face = -1; f.go(mv, 0.4); f.since = -99; var hurt := false
		for i in 260:
			Game.hp = Game.max_hp; await wait(1); hurt = hurt or main.hero.act == "hurt"
			if f.state in ["chase", "rest"]: f.clock = 9.0; f.hit_done = true
		check(hurt, "her %s can hurt you" % {claw_up = "long arm", turn_up = "return swing", reach = "needles", slam_up = "grief"}[mv])
	await put(BED, Vector2(330, 280)); var m := waiting(Vector2(480, 280)); m.go("lull_up", 0.1); await wait(12); var b: Beloved = main.beloved; check(b.bound > 0, "she takes hold of the other one")
	m.go("rest", 60.0); var hp0 := m.hp; m.hurt(9, 0, false); check(hp0 - m.hp == 3, "and can hardly be hurt while she does"); var who: bool = main.hero.m.elara; await wait(40); await tap("swap"); await wait(10); check(main.hero.m.elara == who, "nor can they trade places")
	main.hero.m.pos.x = b.hang.x + (44 if b.hang.x < 320 else -44); main.hero.m.face = -1 if b.hang.x < 320 else 1; m.go("rest", 60.0)
	for i in 8:
		if b.bound <= 0: break
		await tap("light"); await wait(30)
	check(b.bound <= 0, "three cuts free them"); check(m.hp == hp0 - 3, "without feeding her")
	await put(BED, Vector2(330, 280)); m = waiting(Vector2(480, 280)); m.hp = 200; m.go("lull_up", 0.1); await wait(12); m.go("rest", 60.0); await wait(440); check(m.hp == 216 and Game.hp < Game.max_hp, "left too long, she feeds"); check(main.beloved.bound <= 0, "and lets go")
	Game.max_hp = 9; var won := false; var tries := 0
	while not won and tries < 10: tries += 1; won = await mourn()
	check(won, "she can be beaten (attempt %d, %d life left)" % [tries, Game.hp]); await wait(360)
	check(Game.flags.has("boss:mother") and not main.room.sealed, "the cradle stops"); check(main.mode == "tale", "her tale is told"); await through()

	print("The choice")
	for e in range(1, 5):
		if main.mode == "title": main.start(false); await wait(5)
		await put(BED, Vector2(330, 280)); await wait(10)
		if e == 4:
			check(not Game.remembers(), "the fourth way is shut at first")
			for r in Game.rooms:
				for th in r.things: if th.kind == "urn": Game.flags["memory:" + r.name] = true
			check(Game.remembers(), "and opens once every memory is kept")
		await tap("use"); await wait(4); check(main.mode == "choose", "the cradle asks"); await wait(50)
		if e == 1:
			for i in 3: await tap("down"); await wait(2)
			check(main.choice == 0, "there are three ways without the memories")
		for i in e - 1: await tap("down"); await wait(2)
		await tap("jump"); await wait(4); check(main.mode == "tale" and main.closing == e, "ending %d is told" % e); await through(); check(main.mode == "fin", "and named")
		await wait(150); await tap("jump"); await wait(5); check(main.mode == "title" and main.has_save and main.closing == 0, "then the title, with the journey kept")
	check(Game.read_save() and Game.flags.has("ending:4") and Game.flags.has("boss:mother"), "the endings are remembered")
	print("\nCRADLE: ", "all passed" if fails == 0 else "%d FAILED" % fails); DirAccess.remove_absolute(Game.save_path); get_tree().quit(fails)

func through() -> void:
	for i in 60:
		if not main.mode in ["tale", "talk"]: return
		await wait(34); await tap("jump"); await wait(2)
func waiting(at: Vector2) -> Mother: var f: Mother = main.foes[0]; f.pos = at; f.fresh = false; main.room.sealed = true; return f

func mourn(limit := 170) -> bool:
	await put(BED, Vector2(110, 280)); Game.flasks = 3; Game.mana = 100; var d: Mother = main.foes[0]; var h: Hero = main.hero; var seized := 0; var was := false; var began: float = main.clock
	for i in 60 * limit:
		if not is_instance_valid(d) or d.state == "dying": _free(); print("        %.0f seconds, taken hold of %d times" % [main.clock - began, seized]); return true
		if Game.hp <= 0: _free(); print("        she had %d left" % d.hp); await wait(170); return false
		if d.holds() and not was: seized += 1
		was = d.holds(); await think(d, h)
	_free(); return false

func think(d: Mother, h: Hero) -> void:
	for k in ["light", "parry", "heavy", "dash", "swap"]:
		if Input.is_action_pressed(k): _free(); await wait(1); return
	Input.action_release("flask"); if h.m.vel.y > 0 or h.m.grounded: Input.action_release("jump")
	if main.mode != "play": _free(); await wait(1); return
	var held: bool = d.holds(); var goal: float = main.beloved.pos.x if held else d.pos.x; var gap := goal - h.m.pos.x; var way := 1 if gap > 0 else -1; var close := absf(gap) <= 54; var open := d.state in ["kneel", "rest", "slam", "rain", "reach", "lull", "lull_up"]
	if d.helpless() and absf(d.pos.x - h.m.pos.x) < 66 and h.act in ["", "parry"]: _free(); Input.action_press("heavy"); await wait(1); return
	var leap := false
	for g in d.griefs: if g.t >= 0 and absf(g.x - h.m.pos.x) < 62 and (h.m.pos.x - g.x) * g.way > 0: leap = true
	if leap and h.m.grounded and h.act in ["", "light"]: Input.action_press("jump"); await wait(1); return
	var run := 0
	for q in d.needles: if q.wait < 0.34 and q.stuck == 0.0 and absf(q.x - h.m.pos.x) < 20: run = 1 if h.m.pos.x > q.x else -1
	if close or h.act != "": for k in ["left", "right"]: Input.action_release(k)
	if h.act == "" or (h.act == "light" and not h.queued and (open or held)):
		if d.parry_due(h) and h.m.grounded: h.m.face = 1 if d.pos.x > h.m.pos.x else -1; Input.action_press("parry")
		elif run != 0: _free(); Input.action_press("right" if run > 0 else "left")
		elif Game.hp <= 3 and Game.flasks > 0 and open and not close: Input.action_press("flask")
		elif not held and d.state in ["claw_up", "turn_up", "claw", "back"]: _free()
		elif not close: Input.action_release("left" if gap > 0 else "right"); Input.action_press("right" if gap > 0 else "left")
		else: h.m.face = way; Input.action_press("light")
	await wait(1)
