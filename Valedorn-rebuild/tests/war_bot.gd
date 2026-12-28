extends Node
## Plays the General for the camera, with the same rules as the combat test.
var main: Node
func wait(n: int) -> void: for i in n: await get_tree().physics_frame
func put(room: String, p: Vector2) -> void:
	main.set_mode("play"); main.hero.m = Motor.new(); main.hero.m.pos = p; main.hero.act = ""; main.hero.safe_time = 0; main.hero.skin(); main.enter(Game.find(room)); Game.hp = Game.max_hp; await wait(3)
func fight(start_hp: int) -> void:
	await put("Headless General", Vector2(110, 260)); Game.flasks = 2; var d: General = main.foes[0]; var h: Hero = main.hero; d.hp = start_hp
	for i in 60 * 30:
		if not is_instance_valid(d) or d.state == "dying": _free(); await wait(170); return
		if Game.hp <= 0: _free(); await wait(170); return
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
	_free(); return
func _free() -> void:
	for a in ["left", "right", "jump", "light", "parry", "flask", "heavy"]: Input.action_release(a)
