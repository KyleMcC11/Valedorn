extends "res://tests/play.gd"
## Fights Death with simulated keys. Run: godot --headless --fixed-fps 60 res://tests/vigil.tscn
const HALL := "Where Death Waits"

func _ready() -> void:
	Game.save_path = "user://test_vigil.json"; seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(25); main.start(true)
	for r in Game.RELICS: Game.abilities[r] = true
	for b in ["doctor", "general", "famine"]: Game.flags["boss:" + b] = true
	print("Death, the Last Shepherd")
	await put(HALL, Vector2(620, 280)); await wait(40); check(not main.room.sealed and main.foes[0].state == "idle", "he waits until you come in")
	Input.action_press("left"); await wait(60); _free(); check(main.room.sealed and main.foes[0].state != "idle", "the hall closes behind you")
	for mv in ["hook_up", "turn_up", "spread", "raise", "leave"]:
		await put(HALL, Vector2(330, 280)); var f := waiting(Vector2(420, 280)); f.face = -1; f.go(mv, 0.4); var hurt := false
		for i in 330:
			Game.hp = Game.max_hp; await wait(1); hurt = hurt or main.hero.act == "hurt"
			if f.state in ["chase", "rest"]: f.clock = 9.0; f.hit_done = true
		check(hurt, "his %s can hurt you" % {hook_up = "snuffer", turn_up = "return swing", spread = "falling feathers", raise = "darkness", leave = "step out of the world"}[mv])
	for want in [true, false]:
		await put(HALL, Vector2(330, 280)); var f := waiting(Vector2(560, 280)); f.phase = 2; f.go("hour", 0.6); main.hero.safe_time = 0
		f.wicks = [{x = 330.0, dead = want == main.hero.m.elara, any = false}]; var hurt := false
		for i in 80: await wait(1); hurt = hurt or main.hero.act == "hurt"; f.clock = minf(f.clock, 9.0)
		check(hurt != want, "a candle of %s realm %s" % ["your own" if want else "the other", "shelters you" if want else "does not"])
	await put(HALL, Vector2(330, 280)); var d := waiting(Vector2(400, 280)); d.face = -1; d.go("hook_up", 0.4); main.hero.m.face = 1; var turned := false
	for i in 70:
		if d.parry_due(main.hero) and main.hero.act == "": Input.action_press("parry")
		await wait(1); turned = turned or d.state == "kneel"
	_free(); check(turned, "his snuffer can be turned aside")
	Game.max_hp = 8; var won := false; var tries := 0
	while not won and tries < 10: tries += 1; won = await part_ways()
	check(won, "he can be beaten (attempt %d, %d life left)" % [tries, Game.hp]); await wait(330)
	check(Game.flags.has("boss:death") and not main.room.sealed, "the last seal breaks and the hall opens"); check(main.mode == "tale", "his tale is told")
	for i in 40:
		if main.mode != "tale": break
		await tap("jump"); await wait(20)
	main.speech = []; main.mode = "play"; main.hero.m.pos = Vector2(330, 280); await wait(20); await tap("use"); await wait(10); check(main.room.name == "Where Two Stand", "the broken seal leads down into the Cradle")
	print("\nVIGIL: ", "all passed" if fails == 0 else "%d FAILED" % fails); DirAccess.remove_absolute(Game.save_path); get_tree().quit(fails)

func waiting(at: Vector2) -> Death: var f: Death = main.foes[0]; f.pos = at; f.fresh = false; return f

func part_ways(start := 162, limit := 130) -> bool:
	await put(HALL, Vector2(560, 280)); Game.flasks = 3; var d: Death = main.foes[0]; var h: Hero = main.hero; d.hp = start
	for i in 60 * limit:
		if not is_instance_valid(d) or d.state == "dying": _free(); return true
		if Game.hp <= 0: _free(); print("        he had %d left" % d.hp); await wait(170); return false
		await think(d, h)
	_free(); return false

func think(d: Death, h: Hero) -> void:
	for k in ["light", "parry", "heavy", "dash", "swap"]:
		if Input.is_action_pressed(k): _free(); Input.action_release("swap"); await wait(1); return
	Input.action_release("flask"); Input.action_release("jump")
	var gap := d.pos.x - h.m.pos.x; var way := 1 if gap > 0 else -1; var close := absf(gap) <= 54; var open := d.state in ["kneel", "rest", "shed", "spread", "raise"]
	if main.mode == "finish": _free(); await wait(1); return
	if d.helpless() and absf(gap) < 66 and h.act in ["", "parry"]: _free(); Input.action_press("heavy"); await wait(1); return
	if d.state == "hour" and h.act == "":
		var to := 0.0
		for w in d.wicks: if to == 0.0 or absf(w.x - h.m.pos.x) < absf(to - h.m.pos.x): to = w.x
		_free(); var kind: Array = d.wicks.filter(func(w): return w.x == to)
		if absf(to - h.m.pos.x) > 20: Input.action_press("right" if to > h.m.pos.x else "left")
		elif not kind.is_empty() and not kind[0].any and kind[0].dead != h.m.elara: Input.action_press("swap")
		elif close: h.m.face = way; Input.action_press("light")
		await wait(1); return
	var run := 0
	for q in d.quills: if q.wait < 0.32 and q.stuck == 0.0 and absf(q.x - h.m.pos.x) < 20: run = 1 if h.m.pos.x > q.x else -1
	if close or h.act != "" or not h.m.grounded: _free()
	if h.act == "" or (h.act == "light" and not h.queued and open):
		if d.parry_due(h) and h.m.grounded: h.m.face = way; Input.action_press("parry")
		elif run != 0: _free(); Input.action_press("right" if run > 0 else "left")
		elif Game.hp <= 3 and Game.flasks > 0 and open and not close: Input.action_press("flask")
		elif d.state in ["hook_up", "turn_up", "hook", "back", "leave"]: _free()
		elif not close: Input.action_press("right" if gap > 0 else "left")
		else: h.m.face = way; Input.action_press("light")
	await wait(1)
