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
	main.awaiting = ""; main.set_mode("play"); main.hero.m = Motor.new(); main.hero.m.pos = p; main.hero.m.elara = elara; main.hero.act = ""; main.hero.dead = false; main.hero.safe_time = 0
	main.hero.skin(); main.enter(Game.find(room)); Game.hp = Game.max_hp; await wait(3)

func _ready() -> void:
	Game.save_path = "user://test_play.json"
	if FileAccess.file_exists(Game.save_path): DirAccess.remove_absolute(Game.save_path)
	seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(25)
	print("Starting")
	check(main.mode == "title", "opens on the title"); await tap("jump"); await wait(5)
	check(main.mode == "tale", "a new game tells the prologue"); await wait(40); await tap("jump"); await wait(4); check(main.leaf == 1, "which turns page by page"); await tap("pause"); await wait(4)
	check(main.mode == "play" and main.room.name == "First Vow", "a new game begins in First Vow")
	var x: float = main.hero.m.pos.x; Input.action_press("right"); await wait(30); Input.action_release("right"); await wait(20)
	check(main.hero.m.pos.x > x + 50, "walks right")
	var y: float = main.hero.m.pos.y; Input.action_press("jump"); await wait(20); check(main.hero.m.pos.y < y - 60, "jumps"); Input.action_release("jump"); await wait(50); check(main.hero.m.grounded, "lands")
	await tap("swap"); check(not main.hero.m.elara, "cannot exchange before finding the ring")

	print("Walking between rooms")
	for q in main.foes: q.queue_free()
	main.foes.clear(); Input.action_press("right"); await wait(620); Input.action_release("right")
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

	print("Fighting styles")
	await put("Undercrypt", Vector2(300, 300)); var a1: Foe = main.foes[0]; a1.pos = Vector2(400, 300); a1.go("none", 99.0); main.hero.m.face = 1; hp0 = a1.hp; await tap("heavy"); await wait(45); check(a1.hp < hp0, "Caelen's heavy blow splits the floor and reaches further than his sword")
	await put("Undercrypt", Vector2(400, 300), true); a1 = main.foes[0]; a1.pos = Vector2(345, 300); a1.go("none", 99.0); main.hero.m.face = 1; hp0 = a1.hp; await tap("heavy"); await wait(45); check(a1.hp < hp0, "Elara's ring strikes behind her too")
	print("The Plague Doctor")
	for mv in ["whirl", "vials", "breath", "bones", "crows"]:
		await put("Plague Doctor", Vector2(250, 260)); var dd: Doctor = main.foes[0]; dd.pos = Vector2(400, 260); dd.fresh = false; dd.move = mv; dd.sweeps = 2; dd.beat = 0
		if mv == "whirl": dd._begin_whirl(0.5)
		else: dd.go({vials = "draw", breath = "inhale", bones = "raise", crows = "scatter"}[mv], 0.4)
		var hurt_by := false
		for i in 170:
			Game.hp = Game.max_hp; await wait(1); if main.hero.act == "hurt": hurt_by = true
		check(hurt_by, "his %s can hurt you" % mv)
	Game.abilities["mist"] = true; var won := false; var tries := 0
	while not won and tries < 6:
		tries += 1; won = await _duel()
	check(won, "can be beaten by parrying and striking (attempt %d, %d life left)" % [tries, Game.hp])
	await wait(80); check(not main.room.sealed, "the door opens again")
	main.hero.m.pos = Vector2(320, 260); await wait(4); await tap("use"); check(Game.has("breath"), "Second Breath is earned")
	print("The Crimson Citadel")
	await put("Barracks", Vector2(200, 260)); var g: Foe = main.foes[0]; g.pos = Vector2(245, 260); g.go("block", 9.0); g.face = -1; main.hero.m.face = 1; hp0 = g.hp
	await tap("light"); await wait(16); check(g.hp == hp0, "the Iron Guard's blade turns a light blow"); await wait(50); g.pos = Vector2(250, 260); g.go("block", 9.0); g.face = -1; main.hero.m.pos.x = 200; main.hero.m.face = 1; main.hero.act = ""; await tap("heavy"); await wait(40); check(g.hp < hp0, "a heavy blow breaks his stance")
	await wait(30); g.pos = Vector2(250, 260); main.hero.m.pos.x = 205; main.hero.act = ""; main.hero.safe_time = 0; main.hero.m.face = 1; g.face = -1; g.chain = 0; g._swing(0); await wait(28); await tap("parry"); await wait(12); check(g.state == "kneel", "his swing can be parried")
	await put("Red Keep", Vector2(700, 200)); var w: Foe = main.foes.filter(func(q): return q.kind == "widow")[0]; w.pos = Vector2(880, 180); w.attack = 0; w.go("windup", 0.1); await wait(14); check(main.bolts.size() == 3, "the Ash Widow throws three embers")
	await put("Cinder Well", Vector2(320, 595)); await tap("thread"); await wait(30); check(main.hero.m.pos.y > 560, "no thread before it is found"); Game.abilities["thread"] = true
	main.hero.m.pos = Vector2(320, 599); await wait(3); await tap("thread"); var top := 999.0
	for i in 40: await wait(1); top = minf(top, main.hero.m.pos.y)
	check(top < 560, "the Red Thread draws you up to a ring (rose %d)" % (599 - top))
	await put("Cinder Well", Vector2(200, 640)); main.hero.last_safe = Vector2(100, 620); await wait(30); check(Game.hp == Game.max_hp - 1, "molten iron burns")
	await put("Iron Foundry", Vector2(630, 260)); main.foes[0].pos.x = 760; main.foes[0].go("none", 99.0); var burnt := false
	for i in 190: await wait(1); if main.hero.act == "hurt": burnt = true
	check(burnt, "flame vents hurt")
	print("The Headless General")
	for mv in ["ready", "crouch", "brace", "offer", "call"]:
		await put("Headless General", Vector2(300, 260)); var gg: General = main.foes[0]; gg.pos = Vector2(430, 260); gg.fresh = false; gg.beat = 0; gg.face = -1; gg.move = {crouch = "leap"}.get(mv, mv); gg.go(mv, 0.4); var hurt_by := false
		for i in 200:
			Game.hp = Game.max_hp; await wait(1); if main.hero.act == "hurt": hurt_by = true
		check(hurt_by, "his %s can hurt you" % {ready = "blade", crouch = "leap", brace = "charge", offer = "burning head", call = "falling swords"}[mv])
	await put("Headless General", Vector2(300, 260)); var gen: General = main.foes[0]; gen.pos = Vector2(470, 260); gen.face = -1; gen.fresh = false; gen.go("offer", 0.1); main.hero.m.face = 1; hp0 = gen.hp
	for i in 90:
		await wait(1); var near_head := false
		for q in gen.loose: if q.k == "helm" and absf(q.p.x - main.hero.m.pos.x) < 78: near_head = true
		if near_head and main.hero.act == "": await tap("light")
	check(gen.hp < hp0, "his head can be struck back at him")
	won = false; tries = 0
	while not won and tries < 8: tries += 1; won = await _war()
	check(won, "he can be beaten (attempt %d, %d life left)" % [tries, Game.hp]); await wait(200)
	check(not main.room.sealed and Game.flags.has("boss:general") and not main.room.solid(17, 0), "the doors and the grate above open"); check(Game.max_flasks == 3, "a third flask is earned")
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
			var pool := false; var perch := false
			for q in d.foul:
				if q.k in ["pool"] and absf(q.p.x - h.m.pos.x) < 40: pool = true
				if q.k in ["cloud", "rib"] and absf(q.p.x - h.m.pos.x) < 52 and (q.k == "cloud" or (q.wait < 0.2 and q.t > 0.3)): threat = true
				if q.k in ["vial", "dive"] and absf(q.p.x - h.m.pos.x) < 60 and q.p.y > 170 : perch = true
			if d.parry_due(h): h.m.face = 1 if gap > 0 else -1; Input.action_press("parry")
			elif threat: Input.action_press("jump")
			elif perch: Input.action_press("light")
			elif pool: Input.action_press("jump"); Input.action_press("right" if gap > 0 else "left")
			elif Game.hp <= 2 and Game.flasks > 0 and d.state in ["kneel", "recover"]: Input.action_press("flask")
			elif absf(gap) > 48: Input.action_press("right" if gap > 0 else "left")
			elif d.state in ["kneel", "recover", "chase"]: h.m.face = 1 if gap > 0 else -1; Input.action_press("light")
		await wait(1)
	_free(); return false
func _war() -> bool:
	await put("Headless General", Vector2(110, 260)); Game.flasks = 2; var d: General = main.foes[0]; var h: Hero = main.hero
	for i in 60 * 120:
		if not is_instance_valid(d) or d.state == "dying": _free(); return true
		if Game.hp <= 0: _free(); await wait(170); return false
		if Input.is_action_pressed("light") or Input.is_action_pressed("parry") or Input.is_action_pressed("heavy"): _free(); await wait(1); continue
		var gap := d.pos.x - h.m.pos.x; var open := d.state in ["kneel", "recover", "daze", "slam", "rain"]
		if absf(gap) <= 52 or h.act != "" or main.mode != "play" or not h.m.grounded: _free()
		Input.action_release("flask")
		if h.m.grounded: Input.action_release("jump")
		if main.mode == "finish": await wait(1); continue
		if d.helpless() and absf(gap) < 66 and h.act in ["", "parry"]: Input.action_press("heavy"); await wait(1); continue
		if h.act == "" or (h.act == "light" and not h.queued and open):
			var leap := false; var hit_back := false; var run := 0
			for q in d.loose:
				if q.k == "wave" and absf(q.p.x - h.m.pos.x) < 62 and (q.p.x - h.m.pos.x) * q.v.x < 0: leap = true
				if q.k == "helm" and not q.back and absf(q.p.x - h.m.pos.x) < 84: hit_back = true
				if q.k == "sword" and q.p.y < 60 and absf(q.p.x - h.m.pos.x) < 20: run = 1 if h.m.pos.x > q.p.x else -1
			if d.state == "charge" and absf(gap) < 125: leap = true
			if d.state == "leap" and absf(d.aim_x - h.m.pos.x) < 60 and d.clock > 0.15: run = 1 if h.m.pos.x >= d.aim_x else -1
			if d.parry_due(h) and h.m.grounded: h.m.face = 1 if gap > 0 else -1; Input.action_press("parry")
			elif leap: Input.action_press("jump")
			elif hit_back: Input.action_press("light")
			elif run != 0: Input.action_press("right" if run > 0 else "left")
			elif Game.hp <= 2 and Game.flasks > 0 and open: Input.action_press("flask")
			elif d.state in ["charge", "brace", "leap", "crouch"]: pass
			elif absf(gap) > 52: Input.action_press("right" if gap > 0 else "left")
			elif open or d.state == "chase": h.m.face = 1 if gap > 0 else -1; Input.action_press("light")
		await wait(1)
	_free(); return false
func _free() -> void:
	for a in ["left", "right", "jump", "light", "parry", "flask", "heavy"]: Input.action_release(a)
