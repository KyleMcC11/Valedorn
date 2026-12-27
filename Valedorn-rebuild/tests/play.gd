extends Node
## Plays the real game with simulated keys and checks combat, dying, saving and the boss.
## Run: godot --headless --fixed-fps 60 res://tests/play.tscn
var main: Node
var fails := 0

func check(ok: bool, what: String) -> void:
	print(("  ok    " if ok else "  FAIL  ") + what)
	if not ok: fails += 1
func wait(n: int) -> void:
	for i in n: await get_tree().physics_frame
func tap(a: String, n := 2) -> void:
	Input.action_press(a); await wait(n); Input.action_release(a); await wait(1)
func put(room: String, p: Vector2, elara := false) -> void:
	main.set_mode("play"); main.hero.m = Motor.new(); main.hero.m.pos = p; main.hero.m.elara = elara; main.hero.act = ""; main.hero.dead = false; main.hero.safe_time = 0
	main.hero.skin(); main.enter(Game.find(room)); Game.hp = Game.max_hp; await wait(3)

func _ready() -> void:
	Game.save_path = "user://test_play.json"
	if FileAccess.file_exists(Game.save_path): DirAccess.remove_absolute(Game.save_path)
	seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(25)
	print("Starting")
	check(main.mode == "title", "opens on the title"); await tap("jump"); await wait(5)
	check(main.mode == "play" and main.room.name == "First Vow", "a new game begins in First Vow")
	var x: float = main.hero.m.pos.x; Input.action_press("right"); await wait(30); Input.action_release("right"); await wait(20)
	check(main.hero.m.pos.x > x + 50, "walks right")
	var y: float = main.hero.m.pos.y; Input.action_press("jump"); await wait(20); check(main.hero.m.pos.y < y - 60, "jumps"); Input.action_release("jump"); await wait(50); check(main.hero.m.grounded, "lands")
	await tap("swap"); check(not main.hero.m.elara, "cannot exchange before finding the ring")

	print("Walking between rooms")
	Input.action_press("right"); await wait(620); Input.action_release("right")
	check(main.room.name in ["Broken Bridge", "Burial Vault"], "walks out of First Vow into the next room (%s)" % main.room.name)

	print("Abilities")
	await put("Burial Vault", Vector2(530, 300)); await tap("use"); check(Game.has("ring") and main.mode == "relic", "takes the Second Ring")
	await wait(40); await tap("jump"); await wait(3); await tap("swap"); check(main.hero.m.elara, "exchanges to Elara")
	await put("Undercrypt", Vector2(600, 300)); Game.abilities["plunge"] = true; main.foes[0].pos.x = 200
	Input.action_press("jump"); await wait(16); await tap("heavy"); await wait(50); Input.action_release("jump"); check(Game.flags.has("broken:Undercrypt"), "Iron Plunge breaks the cracked floor")
	await wait(60); check(main.room.name == "Floodgate", "falls through into Floodgate")

	print("Fighting")
	await put("Undercrypt", Vector2(380, 300)); var f: Foe = main.foes[0]; var hp0 := f.hp
	f.pos = Vector2(418, 300); main.hero.m.face = 1; await tap("light"); await wait(20); check(f.hp < hp0, "a strike wounds the pilgrim")
	await wait(30); f.pos = Vector2(420, 300); f.hp = 9; f.go("windup", 0.5); f.face = -1; await wait(24); await tap("parry"); await wait(14); check(f.state == "kneel", "a timed parry brings him to his knees"); check(Game.hp == Game.max_hp, "and costs no life")
	Game.hp -= 2; main.hero.m.face = 1; await tap("heavy"); await wait(4); check(main.mode == "finish", "the finishing blow begins"); await wait(140)
	check(main.mode == "play" and f not in main.foes and Game.hp == Game.max_hp - 1, "it kills him, gives back a life and returns control"); await wait(150); check(not is_instance_valid(f), "the body fades")
	await put("Undercrypt", Vector2(380, 300)); f = main.foes[0]; f.pos = Vector2(420, 300)
	for i in 14:
		if is_instance_valid(f) and f.state != "dying": main.hero.m.face = 1 if f.pos.x > main.hero.m.pos.x else -1; await tap("light"); await wait(24)
	check(not is_instance_valid(f) or f.state == "dying", "he can be killed")
	await put("Sick Ward", Vector2(140, 260), true); var s: Foe = main.foes[0]; s.pos = Vector2(260, 230); main.hero.m.face = 1; Game.mana = 100; hp0 = s.hp
	await tap("bolt"); await wait(30); check(s.hp < hp0 and Game.mana < 90, "Elara's cold fire costs mana and hits")

	await put("Sick Ward", Vector2(140, 260)); s = main.foes[0]; s.pos = Vector2(330, 250); s.go("none", 99.0); main.hero.m.face = 1
	main.shoot(Vector2(215, 232), Vector2(-165, 0), false); await wait(9); await tap("light"); await wait(50); check(s.state == "kneel", "her own fire, struck back, brings the Sister down")
	main.hero.m.pos.x = s.pos.x - 50; await wait(20); await tap("heavy"); await wait(4); check(main.mode == "finish", "and she can be finished"); await wait(150); check(main.foes.all(func(q): return q.kind != "sister" or q.pos.x > 600), "she is gone")
	print("Shrines, dying and saving")
	await put("West Walk", Vector2(460, 260), true); Game.hp = 2; await tap("use"); await wait(70)
	check(Game.hp == Game.max_hp, "a shrine heals"); check(FileAccess.file_exists(Game.save_path), "and writes a save")
	await put("Broken Bridge", Vector2(500, 260)); Game.hp = 1; main.hero.harm(400.0); await wait(190)
	check(main.room.name == "West Walk" and main.mode == "play" and Game.hp == Game.max_hp, "dying returns you to the last shrine"); check(Game.has("ring") and Game.has("plunge"), "abilities are kept")
	var kept := [Game.abilities.duplicate(), Game.flags.duplicate()]; Game.fresh(); check(not Game.has("ring"), "(cleared)"); Game.read_save()
	check(Game.has("ring") and Game.has("plunge") and Game.flags.has("broken:Undercrypt") and kept[0].size() == Game.abilities.size() and Game.home.room == "West Walk", "the save file restores everything")
	await put("Sick Ward", Vector2(340, 250)); main.hero.last_safe = Vector2(330, 260); main.hero.m.pos = Vector2(410, 250); await wait(40); check(Game.hp == Game.max_hp - 1, "spikes cost one life and set you back")

	print("Lighting switches")
	for i in 9: main.toggle(i)
	check(not Game.fx.has(false) , "single switches then the master switch turns all back on"); main.toggle(8); check(not Game.fx.has(true), "master switch turns everything off"); main.toggle(8)

	print("The Plague Doctor")
	Game.abilities["mist"] = true; var won := false; var tries := 0
	while not won and tries < 6:
		tries += 1; won = await _duel()
	check(won, "can be beaten by parrying and striking (attempt %d, %d life left)" % [tries, Game.hp])
	await wait(80); check(not main.room.sealed, "the door opens again")
	main.hero.m.pos = Vector2(320, 260); await wait(4); await tap("use"); check(Game.has("breath"), "Second Breath is earned")
	print("\nPLAY: ", "all passed" if fails == 0 else "%d FAILED" % fails); DirAccess.remove_absolute(Game.save_path); get_tree().quit(fails)

func _duel() -> bool:
	await put("Plague Doctor", Vector2(110, 260)); Game.flasks = 2; var d: Foe = main.foes[0]; var h: Hero = main.hero
	for i in 60 * 90:
		if not is_instance_valid(d) or d.state == "dying": _free(); return true
		if Game.hp <= 0: _free(); await wait(170); return false
		if Input.is_action_pressed("light") or Input.is_action_pressed("parry") or Input.is_action_pressed("heavy"): _free(); await wait(1); continue
		var gap := d.pos.x - h.m.pos.x
		if absf(gap) <= 48 or h.act != "" or main.mode != "play": _free()
		Input.action_release("jump"); Input.action_release("flask")
		var threat := false
		for b in main.bolts: if not b.ours and absf(b.p.x - h.m.pos.x) < 60 and absf(b.p.y - h.m.pos.y + 20) < 50: threat = true
		if main.mode == "finish": await wait(1); continue
		if d.helpless() and absf(gap) < 66 and h.act in ["", "parry"]: Input.action_press("heavy"); await wait(1); continue
		if h.act == "" or (h.act == "light" and not h.queued and d.state in ["kneel", "recover"]):
			if d.state == "windup" and d.attack in [0, 2] and d.clock < 0.1: h.m.face = 1 if gap > 0 else -1; Input.action_press("parry")
			elif threat: Input.action_press("jump")
			elif Game.hp <= 2 and Game.flasks > 0 and d.state in ["kneel", "recover"]: Input.action_press("flask")
			elif absf(gap) > 48: Input.action_press("right" if gap > 0 else "left")
			elif d.state in ["kneel", "recover", "chase"]: h.m.face = 1 if gap > 0 else -1; Input.action_press("light")
		await wait(1)
	_free(); return false
func _free() -> void:
	for a in ["left", "right", "jump", "light", "parry", "flask", "heavy"]: Input.action_release(a)
