extends "res://tests/film_silence.gd"
## Through Death's broken seal and out into the Cradle: the two of them side by side. Add --write-movie.
func brawl(frames: int) -> void:
	for i in frames:
		var f := near_foe(); var h: Hero = main.hero; h.safe_time = 1.0
		if f == null or absf(f.pos.x - h.m.pos.x) > 260: break
		if main.mode == "finish": _free(); await wait(1); continue
		var gap := f.pos.x - h.m.pos.x
		if Input.is_action_pressed("light") or Input.is_action_pressed("heavy"): _free(); await wait(1); continue
		if absf(gap) > 50 and h.act == "": Input.action_release("left" if gap > 0 else "right"); Input.action_press("right" if gap > 0 else "left")
		elif h.act == "" and h.m.grounded:
			_free(); h.m.face = 1 if gap > 0 else -1; Input.action_press("heavy" if f.helpless() else "light")
		await wait(1)
	_free(); await wait(30)

func _ready() -> void:
	Game.save_path = "user://film_cradle.json"; seed(5); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []
	for r in Game.RELICS: Game.abilities[r] = true
	for b in ["doctor", "general", "famine", "death"]: Game.flags["boss:" + b] = true
	Game.swaps = 2; Game.max_hp = 9; Game.hp = 9
	await put("Where Death Waits", Vector2(250, 280)); main.toast_time = 0; main.speech = []; main.mode = "play"; await wait(30); await go_to(330); await wait(20); await tap("use"); await wait(90)
	for i in 14:
		if main.mode == "play": break
		await wait(120); await tap("use")
	await wait(30); await go_to(300); await hold(40, ["right", "jump"]); await wait(20); await go_to(500); await brawl(700)
	await tap("swap"); await wait(70); await go_to(700); await go_to(600); await wait(30); await tap("swap"); await wait(50)
	await put("Where Two Stand", Vector2(1040, 180)); main.cam_pos = main._cam_goal(); await wait(20); await brawl(500); await wait(20)
	await put("Where Two Stand", Vector2(620, 500)); main.cam_pos = main._cam_goal(); await wait(20); await brawl(400); await go_to(850); await wait(20)
	await put("Where Two Stand", Vector2(1460, 400)); main.cam_pos = main._cam_goal(); await tap("swap"); await wait(30); await brawl(700); await go_to(1800); await wait(90)
	get_tree().quit()
