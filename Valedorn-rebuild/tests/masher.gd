extends "res://tests/play.gd"
## Someone who only walks up and swings, and never heals or dodges, against each boss in turn. They should get
## past the first more often than not, and past the last two hardly ever.
## Run: godot --headless --fixed-fps 60 res://tests/masher.tscn -- doctor   (or general, famine, death, mother; then how many tries)
const HALL := {doctor = ["Plague Doctor", 7, 0.4, 0.9], general = ["Headless General", 8, 0.1, 0.6], famine = ["The Empty Table", 10, 0.0, 0.4], death = ["Where Death Waits", 11, 0.0, 0.2], mother = ["The Cradle", 12, 0.0, 0.15]}
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var who: String = a[0] if a.size() else "doctor"; var tries := int(a[1]) if a.size() > 1 else 12
	Game.save_path = "user://test_masher.json"; main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.set_mode("play")
	var won := 0; var notes := []
	for i in tries:
		seed(100 + i * 7); Game.fresh(); for r in Game.RELICS: Game.abilities[r] = true
		for f in ["said:reunion", "taught:world"]: Game.flags[f] = true
		Game.max_hp = HALL[who][1]; await put(HALL[who][0], Vector2(110, {doctor = 260, general = 260, mother = 280}.get(who, 300))); Game.flasks = 0
		var h: Hero = main.hero; var d: Foe = main.foes.filter(func(f): return f.kind == who)[0]; var n := 0; var s := {}
		while n < 60 * 150:
			n += 1
			if not is_instance_valid(d) or d.state == "dying": s = {won = true}; break
			if Game.hp <= 0 or h.dead: s = {won = false}; break
			if main.mode == "talk" or main.speech.size() > 0: await tap("jump"); continue
			var gap := d.pos.x - h.m.pos.x; if OS.get_cmdline_user_args().size() > 2 and n % 60 == 0: print(n / 60, " ", who, " ", d.hp, " ", d.state, " ", d.pos.round(), "  hero ", Game.hp, " ", h.act, " ", h.m.pos.round(), " ", main.mode)
			Input.action_release("light"); Input.action_release("left"); Input.action_release("right")
			if absf(gap) > 50: Input.action_press("right" if gap > 0 else "left")
			elif n % 12 == 0: h.m.face = 1 if gap > 0 else -1; Input.action_press("light")
			await wait(1)
		_free(); won += int(s.get("won", false)); notes.append("%s %ds %dhp/%d" % ["won" if s.get("won", false) else "lost", n / 60, Game.hp, d.hp if is_instance_valid(d) else 0]); await wait(5)
	print("  ", ", ".join(notes)); var u := float(won) / tries
	check(u >= HALL[who][2] and u <= HALL[who][3], "swinging wildly beats %s %d times in %d" % [who, won, tries])
	print("MASHER ", who, ": ", "ALL GOOD" if fails == 0 else "%d BAD" % fails); get_tree().quit(fails)
