extends "res://tests/play.gd"
## A new player's first minutes, with nothing but the keys: New vow, the ring, out of the vault, over the bridge, down to the Smithy.
## Nothing is placed, healed or given. Every leap follows what the screen says.
var told := {}
func _physics_process(_d: float) -> void: if main and main.lesson_id == "guide": told[main.lesson] = true
func rest() -> void:
	for k in ["left", "right", "jump", "swap", "down", "light", "use"]: Input.action_release(k)
## Walks to x, striking whoever is in the way.
func go(x: float, most := 900) -> void:
	var room: String = main.room.name
	for i in most:
		var h: Hero = main.hero; var d: float = x - h.m.pos.x
		if absf(d) < 5 or main.room.name != room: break
		var way := "right" if d > 0 else "left"; var foe: Foe = null
		for f in main.foes: if is_instance_valid(f) and not f.absent() and f.state != "dying" and (f.pos.x - h.m.pos.x) * signf(d) > -10 and absf(f.pos.x - h.m.pos.x) < 62 and absf(f.pos.y - h.m.pos.y) < 50: foe = f
		if main.mode == "finish": rest()
		elif foe: rest(); await tap("light"); await wait(6)
		else: Input.action_release("left" if d > 0 else "right"); Input.action_press(way)
		await wait(1)
	rest(); await wait(12)
## Leaps towards the ledge that lies from a to b, changing places on the way if asked.
func hop(a: float, b: float, change: bool) -> bool:
	var h: Hero = main.hero; var room: String = main.room.name; var y := h.m.pos.y; var way := "right" if a > h.m.pos.x else "left"
	Input.action_press("jump")
	for i in 110:
		var x := h.m.pos.x; Input.action_release("left"); Input.action_release("right")
		if x < a + 16 or x > b - 16: Input.action_press("right" if x < a + 16 else "left")
		if i == 14 and change: Input.action_press("swap")
		if i == 17: Input.action_release("swap")
		if i == 30: Input.action_release("jump")
		await wait(1)
		if i > 18 and h.m.grounded: break
	rest(); await wait(14); return h.m.pos.y < y - 10 or main.room.name != room or absf(h.m.pos.y - y) < 25
func _ready() -> void:
	Game.save_path = "user://test_opening.json"
	if FileAccess.file_exists(Game.save_path): DirAccess.remove_absolute(Game.save_path)
	seed(3); main = load("res://main.tscn").instantiate(); add_child(main); await wait(25); await tap("jump"); await wait(45); await tap("pause"); await wait(10)
	check(main.room.name == "First Vow" and main.mode == "play", "a new vow begins in First Vow"); var t0: float = main.clock
	await go(1400, 2400); await wait(10); check(main.room.name == "Broken Bridge", "right leads to Broken Bridge")
	await go(300); await wait(50); await go(345); await wait(70); print("        ", main.room.name, main.hero.m.pos.round()); check(main.room.name == "Burial Vault", "the gap leads to the Burial Vault")
	await go(530); await tap("use"); await wait(150); await tap("jump"); await wait(20); check(Game.has("ring"), "the ring is on the pedestal"); check(main.mode == "play", "and play goes on")
	await go(330); await hop(240, 320, false); check(absf(main.hero.m.pos.y - 240) < 2, "up to the first gold ledge")
	await go(306); await hop(360, 440, true); check(absf(main.hero.m.pos.y - 180) < 2 and main.hero.m.elara, "change in the air, onto blue")
	await go(374); await hop(240, 320, true); check(absf(main.hero.m.pos.y - 120) < 2 and not main.hero.m.elara, "and back, onto gold")
	await go(306); await hop(360, 440, true); check(absf(main.hero.m.pos.y - 60) < 2, "blue again")
	await go(374); await hop(240, 320, true); print("        now in %s at %s" % [main.room.name, main.hero.m.pos.round()])
	await go(306); await hop(360, 440, true); check(main.room.name == "Broken Bridge" and absf(main.hero.m.pos.y - 300) < 2, "out of the vault: %s" % main.hero.m.pos.round())
	await go(374); await hop(280, 360, false); check(absf(main.hero.m.pos.y - 260) < 2, "up to the next blue ledge")
	await go(352); await hop(462, 540, false); check(main.hero.m.pos.x > 460 and absf(main.hero.m.pos.y - 260) < 2, "onto the bridge, on the right side")
	await go(628); await hop(680, 760, not main.hero.m.elara); check(main.hero.m.elara and absf(main.hero.m.pos.y - 240) < 2, "onto blue, over the spikes")
	await go(752); await hop(800, 880, true); check(absf(main.hero.m.pos.y - 240) < 2, "gold"); await go(872); await hop(920, 1000, true); check(absf(main.hero.m.pos.y - 240) < 2, "blue")
	await go(992); await hop(1020, 1080, true); await go(1072); await hop(1104, 1180, false); check(main.hero.m.pos.x > 1095 and absf(main.hero.m.pos.y - 260) < 2, "across: %s" % main.hero.m.pos.round())
	await go(1400, 900); await wait(20); check(main.room.name == "West Walk", "right leads to West Walk"); await go(310)
	for n in 4:
		if main.room.name != "West Walk": break
		Input.action_press("down"); await wait(4); await tap("jump"); Input.action_release("down"); await wait(50)
	check(main.room.name == "Smithy", "down through the boards to the Smithy"); print("        %.0f seconds, %d of %d life" % [main.clock - t0, Game.hp, Game.max_hp])
	check(told.size() >= 6, "told on the way: " + " | ".join(told.keys()))
	print("OPENING: ", "all passed" if fails == 0 else "%d failed" % fails); get_tree().quit(fails)
