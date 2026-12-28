extends "res://tests/play.gd"
## Someone leaning on every button at once, in every room, as both of them. Nothing may freeze them, bury them or throw them out of the world.
## Run: godot --headless --fixed-fps 60 res://tests/monkey.tscn -- 0 4   (share 0 of 4; then how many seconds in each room; then mortal, to let them die)
const KEYS := ["left", "right", "up", "down", "jump", "light", "heavy", "parry", "dash", "swap", "bolt", "thread", "use", "flask", "star"]
var bad := {}
var falls := 0
func note(what: String) -> void: bad[what] = int(bad.get(what, 0)) + 1
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var part := int(a[0]) if a.size() else 0; var of := int(a[1]) if a.size() > 1 else 1; var secs := int(a[2]) if a.size() > 2 else 40
	Game.save_path = "user://test_monkey%d.json" % part; main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.set_mode("play")
	for i in Game.rooms.size():
		if i % of != part: continue
		var r: Room = Game.rooms[i]; seed(i * 31 + (7 if not "mortal" in a else 1013)); Game.fresh(); for q in Game.RELICS: Game.abilities[q] = true
		Game.max_hp = 9; var at := Vector2(100, 100)
		for th in r.things: if th.kind in Foe.INFO or th.kind in ["shrine", "urn", "hint"]: at = Vector2(th.x, th.y); break
		await put(r.name, at); var held := {}; var last := Vector2.ZERO; var still := 0; var pushed := 0; var sunk := 0; var mode_for := 0; var mode_was := ""
		for n in secs * 60:
			if not "mortal" in a: Game.hp = Game.max_hp
			Game.mana = 100
			for k in held.keys():
				held[k] -= 1
				if held[k] <= 0: Input.action_release(k); held.erase(k)
			if randf() < 0.16:
				var k: String = KEYS[randi() % KEYS.size()] if randf() < 0.55 else ["left", "right", "right", "jump", "dash"][randi() % 5]
				if not held.has(k): Input.action_press(k); held[k] = randi_range(2, 70 if k in ["left", "right"] else 24)
			await wait(1); var h: Hero = main.hero; var p := h.m.pos; var room: Room = main.room
			if main.mode == "dead" and mode_was != "dead": falls += 1
			if main.mode == mode_was: mode_for += 1
			else: mode_for = 0; mode_was = main.mode
			if main.mode == "ending": break
			if mode_for > 900 and main.mode != "play": note("%s: stuck in mode %s" % [room.name, main.mode]); main.set_mode("play"); main.speech = []; mode_for = 0
			if main.mode != "play": continue
			if not is_finite(p.x) or p.x < -30 or p.x > room.size().x + 30 or p.y < -60 or p.y > room.size().y + 80: note("%s: out of the world at %s" % [room.name, p.round()]); await put(r.name, at); continue
			if h.m.dash > 0.5: note("%s: a dash too long" % room.name)
			if p.distance_to(last) > 0.5: last = p; still = 0; pushed = 0
			else:
				still += 1; if held.has("left") or held.has("right"): pushed += 1
				if still > 600 and pushed > 200:
					# he has not moved for ten seconds: is he free if asked plainly?
					for k in KEYS: Input.action_release(k)
					held = {}; var free := false
					for k in ["left", "right", "jump"]:
						Input.action_press(k); for z in 30: await wait(1); if h.m.pos.distance_to(p) > 6: free = true
						Input.action_release(k); await wait(6)
					if not free: note("%s: frozen at %s %s act=%s dash=%.2f stun=%.2f climb=%s reel=%s" % [room.name, p.round(), "Elara" if h.m.elara else "Caelen", h.act, h.m.dash, h.m.stun, h.m.climb, h.m.reel]); await put(r.name, at)
					still = 0; pushed = 0
			sunk = sunk + 1 if h.m.dash <= 0.0 and not h.m.reel and not h.m.climb and h.m.buried(room, p) else 0
			if sunk == 12: note("%s: inside the stone at %s" % [room.name, p.round()])
			for f in main.foes:
				if is_instance_valid(f) and n % 30 == 0 and (not is_finite(f.pos.x) or f.pos.x < -20 or f.pos.x > room.size().x + 20 or f.pos.y > room.size().y + 60): note("%s: %s out of the world" % [room.name, f.kind])
		for k in KEYS: Input.action_release(k)
	print("  they fell ", falls, " times")
	for k in bad: print("  FOUND ", bad[k], "x ", k)
	check(bad.is_empty(), "nothing gave way (%d kinds of trouble)" % bad.size()); print("MONKEY: ", "all passed" if fails == 0 else "FAILED"); get_tree().quit(fails)
