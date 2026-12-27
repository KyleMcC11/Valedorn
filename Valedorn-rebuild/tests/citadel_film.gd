extends Node
## Films the Crimson Citadel: its rooms, the Red Thread and the Headless General's attacks.
var main: Node
func wait(n: int) -> void: for i in n: await get_tree().physics_frame
func tap(a: String) -> void: Input.action_press(a); await wait(3); Input.action_release(a)
func put(room: String, p: Vector2, e := false) -> void:
	main.set_mode("play"); main.hero.m = Motor.new(); main.hero.m.pos = p; main.hero.m.elara = e; main.hero.act = ""; main.hero.safe_time = 0; main.hero.skin(); main.enter(Game.find(room)); Game.hp = Game.max_hp; main.darkness = 0.7; await wait(4); main.toast_time = 0; if room == "Headless General": main.banner_time = 0; main.room.sealed = true
func hold(a: String, n: int) -> void: Input.action_press(a); await wait(n); Input.action_release(a)
func _ready() -> void:
	Game.save_path = "user://film.json"; seed(9); main = load("res://main.tscn").instantiate(); add_child(main); await wait(8); main.start(true); for a in Game.RELICS: Game.abilities[a] = true
	await put("Outer Wall", Vector2(1180, 260)); main.foes[1].hp = 5; await hold("left", 40); await wait(10); await tap("heavy"); await wait(40)
	for i in 4: await tap("light"); await wait(18)
	await put("Watchfire", Vector2(560, 260)); await hold("left", 110)
	await put("Barracks", Vector2(330, 260)); main.hero.m.face = -1; var g: Foe = main.foes[0]; await wait(20); await tap("light"); await wait(26)
	for i in 160:
		await wait(1)
		if g.parry_due(main.hero): main.hero.m.face = signi(int(g.pos.x - main.hero.m.pos.x)); await tap("parry"); break
	await wait(16); await tap("heavy"); await wait(150)
	await put("Cinder Well", Vector2(290, 600)); main.foes.map(func(f): f.pos = Vector2(460, 200)); await wait(20)
	Input.action_press("jump"); await tap("thread"); await wait(26); Input.action_release("jump")
	for best in [Vector2(250, 390), Vector2(330, 310), Vector2(410, 230)]:
		var way := "right" if best.x > main.hero.m.pos.x else "left"
		Input.action_press(way); await wait(4); Input.action_press("jump"); await wait(9); await tap("thread"); Input.action_release(way); await wait(16); Input.action_release("jump"); await wait(2)
	Input.action_press("right"); Input.action_press("jump"); await wait(46); Input.action_release("right"); Input.action_release("jump"); await wait(30)
	await put("Iron Foundry", Vector2(190, 260)); await wait(10); Input.action_press("right"); Input.action_press("jump"); await wait(14); await tap("thread"); Input.action_release("jump")
	for i in 60:
		await wait(1)
		if not main.hero.m.reel and main.hero.m.reachable(main.room).x > 400: await tap("thread"); break
	while main.hero.m.reel: await wait(1)
	Input.action_press("jump"); await wait(18); Input.action_release("jump"); await wait(2); Input.action_press("jump"); await wait(28); Input.action_release("jump"); Input.action_release("right"); await wait(50)
	await put("Red Keep", Vector2(640, 200), true); await wait(30); await tap("bolt"); await wait(70)
	for mv in [["ready", 270, 380], ["crouch", 190, 470], ["brace", 200, 520], ["offer", 200, 470], ["call", 330, 480]]:
		await put("Headless General", Vector2(mv[1], 260)); var d: General = main.foes[0]; d.pos = Vector2(mv[2], 260); d.fresh = false; d.beat = 0; d.move = mv[0]; d.face = -1; main.hero.safe_time = 99; main.hero.blink = false; main.hero.m.face = 1; d.go(mv[0], 0.7)
		if mv[0] == "offer":
			for i in 110:
				await wait(1)
				if d.loose.any(func(q): return q.k == "helm" and not q.back and absf(q.p.x - main.hero.m.pos.x) < 80) and main.hero.act == "": await tap("light")
		elif mv[0] == "brace": await wait(62); Input.action_press("jump"); Input.action_press("right"); await wait(34); Input.action_release("jump"); Input.action_release("right"); await wait(60)
		else: await wait({ready = 125, crouch = 120, call = 110}[mv[0]])
	var w: Node = load("res://tests/war_bot.gd").new(); w.main = main; add_child(w)
	await w.fight(38); get_tree().quit()
