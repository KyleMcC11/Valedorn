extends "res://tests/film_trailer.gd"
## Plain gameplay with everything on the screen as it is played: one unbroken take per place. Add --write-movie, and after -- the takes wanted.
const TAKES := {vow = ["First Vow", 420, 300, false, 1300], keep = ["Barracks", 60, 260, false, 1300], fields = ["Fields of Want", 90, 470, false, 1500], silence = ["The Silent Nave", 200, 300, true, 1000]}
const FIGHTS := {doctor = ["Plague Doctor", 200, 260], death = ["Where Death Waits", 200, 280]}
func _process(_d: float) -> void:
	if main and main.hud: main.hud.visible = true
## Goes right, fights whoever stands in the way, jumps what cannot be walked.
func travel(n: int) -> void:
	var still := 0; var last := 0.0; var end := frames + n
	while frames < end:
		var h: Hero = main.hero; var foe: Foe = null
		for q in main.foes:
			if is_instance_valid(q) and not q.absent() and not q.state in ["dying", "gone", "pray"] and absf(q.pos.y - h.m.pos.y) < 60 and q.pos.x - h.m.pos.x > -70 and q.pos.x - h.m.pos.x < 150: foe = q
		if foe or main.mode == "finish": rolls = randf() < 0.4; await brawl(24); still = 0; continue
		Input.action_press("right"); await wait(1); still = still + 1 if absf(h.m.pos.x - last) < 0.4 else 0; last = h.m.pos.x
		var c := int(h.m.pos.x / 20); var gap := h.m.grounded
		for y in range(int(h.m.pos.y / 20) - 1, int(h.m.pos.y / 20) + 3): if main.room.solid(c + 2, y) or main.room.ledge(c + 2, y, h.m.elara) or main.room.slope(c + 2, y): gap = false
		if h.m.grounded and (still > 4 or gap): await press("jump", 24)
	_free()
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); process_physics_priority = 100
	Game.save_path = "user://film_play.json"; seed(11); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.mode = "play"
	for r in Game.RELICS: Game.abilities[r] = true
	Game.max_hp = 9; Game.swaps = 2; Game.flags["said:reunion"] = true
	for l in main.LESSONS: Game.flags["taught:" + l[0]] = true
	var l := CanvasLayer.new(); l.layer = 9; add_child(l); board = Node2D.new(); l.add_child(board); board.draw.connect(_paint); await wait(20)
	for t in a:
		if TAKES.has(t): var q: Array = TAKES[t]; await shot(q[0], q[1], q[2], q[3]); await fade(0.0); await travel(q[4]); await fade(1.0)
		else:
			var q: Array = FIGHTS[t]; await shot(q[0], q[1], q[2]); var b: Foe = null
			for f in main.foes: if f.boss: b = f
			b.hp = mini(b.hp, 90); b.go("chase", 0.6); main.room.sealed = true; dim = 0.0
			while is_instance_valid(b) and b.state != "dying" and frames < 5000: rolls = randf() < 0.5; await brawl(30)
			await wait(150); await fade(1.0)
	get_tree().quit()
