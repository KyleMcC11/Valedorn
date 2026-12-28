extends "res://tests/film_fields.gd"
## Through the Belfry door and down through the Silent Nave: Elara unheard, then Caelen heard. Add --write-movie.
func near_foe() -> Foe:
	var b: Foe = null
	for f in main.foes: if is_instance_valid(f) and f.state != "dying" and absf(f.pos.y - main.hero.m.pos.y) < 60 and (b == null or absf(f.pos.x - main.hero.m.pos.x) < absf(b.pos.x - main.hero.m.pos.x)): b = f
	return b
## Fights whoever is awake: jumps the wave, turns the sweep, and strikes.
func duel(frames: int) -> void:
	for i in frames:
		var f := near_foe(); var h: Hero = main.hero
		if f == null: break
		if main.mode == "finish": _free(); await wait(1); continue
		var gap := f.pos.x - h.m.pos.x; var soon := false
		for q in main.foes: if is_instance_valid(q) and q is Hushed: for w in q.waves: if (h.m.pos.x - w.x) * w.way > 0 and absf(w.x - h.m.pos.x) < 48: soon = true
		if h.m.grounded: Input.action_release("jump")
		if Input.is_action_pressed("light") or Input.is_action_pressed("parry") or Input.is_action_pressed("heavy"): _free(); await wait(1); continue
		if soon and h.m.grounded: Input.action_press("jump")
		elif f.helpless() and absf(gap) < 60 and h.act in ["", "parry"]: Input.action_press("heavy")
		elif f is Hushed and f.parry_due(h) and h.act == "": h.m.face = 1 if gap > 0 else -1; Input.action_press("parry")
		elif f.state == "windup": Input.action_release("left"); Input.action_release("right")
		elif absf(gap) > 50 and h.act == "": Input.action_release("left" if gap > 0 else "right"); Input.action_press("right" if gap > 0 else "left")
		elif h.act == "" and h.m.grounded: _free(); h.m.face = 1 if gap > 0 else -1; Input.action_press("light")
		await wait(1)
	_free(); await wait(30)
func go_to(x: float) -> void:
	var k := "right" if x > main.hero.m.pos.x else "left"; Input.action_press(k)
	for i in 200:
		if absf(x - main.hero.m.pos.x) < 14: break
		await wait(1)
	Input.action_release(k); await wait(14)
func _ready() -> void:
	Game.save_path = "user://film_silence.json"; seed(3); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []
	for r in Game.RELICS: Game.abilities[r] = true
	for b in ["doctor", "general", "famine"]: Game.flags["boss:" + b] = true
	Game.swaps = 2; Game.max_hp = 8; await put("Belfry", Vector2(330, 260)); main.toast_time = 0; main.hero.m.face = -1; await wait(20); await go_to(200); await wait(20); await tap("use"); main.hero.safe_time = 3
	await wait(80); await tap("swap"); await wait(50); await hold(190, ["right"])                   # she walks past him, and off the edge
	await wait(30); await tap("swap"); await wait(40)
	await put("The Silent Nave", Vector2(560, 300)); settle(); main.hero.m.elara = true; main.hero.skin(); main.view.set_realm(true, Vector2.ZERO, true); await wait(4); await hold(100, ["right", "jump"]); await wait(40)
	await put("The Silent Nave", Vector2(1110, 300)); main.cam_pos = main._cam_goal(); await wait(20); await hold(24, ["right"]); await duel(700)
	await put("The Silent Nave", Vector2(1420, 280)); main.cam_pos = main._cam_goal(); await hold(85, ["right"]); await wait(50)
	await put("The Silent Nave", Vector2(1110, 640)); main.cam_pos = main._cam_goal(); await hold(18, ["right"]); await duel(900)
	await put("The Silent Nave", Vector2(1590, 640)); settle(); await go_to(1782); await wait(50); await tap("use"); await wait(110)
	get_tree().quit()
