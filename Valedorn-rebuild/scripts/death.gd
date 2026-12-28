class_name Death
extends Foe
## The last Horseman, who does not want this fight. He hooks low with a long candle-snuffer, lets his feathers fall like spears,
## steps out of the world and back in behind you, and puts out the light: then only those who stand by a burning candle are spared.
## Below half he lifts his veil, and the flames choose: gold shelters the living, blue shelters the dead.

const REACH := 124.0
const SHELTER := 44.0
var phase := 1
var last := ""
var fresh := true
var quills: Array = []         # {x, wait, y, stuck}
var wicks: Array = []          # {x, dead, any}
var gloom := 0.0               # how dark the hall is
var layer: Node2D
var under: Node2D
var gone := 0.0                # how far out of the world he is
var floor_y := 0.0

func setup(k: String, p: Vector2, owner_main: Node) -> void:
	super(k, p, owner_main); floor_y = p.y; face = 1
	layer = Node2D.new(); layer.top_level = true; layer.z_index = 7; layer.draw.connect(_draw_loose); add_child(layer)
	under = Node2D.new(); under.top_level = true; under.z_index = 3; under.draw.connect(_draw_gloom); add_child(under)
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; layer.material = m; under.material = m
	lamp.color = Color(0.75, 0.88, 1.0); lamp.texture_scale = 2.6

func parry_due(h: Hero) -> bool: return state in ["hook", "back"] and length - clock < 0.09 and absf(h.m.pos.x - pos.x) < REACH
## Is this one sheltered when the light goes out?
func spared(h: Hero) -> bool:
	for w in wicks: if absf(h.m.pos.x - w.x) < SHELTER and (w.any or w.dead == h.m.elara): return true
	return false

var crowded := 0.0             # blows taken close together. He will not stand and be hacked at
func hurt(n: int, from: float, strong: bool) -> void:
	if gone >= 0.5: return
	super(n, from, strong); crowded += 1.0
	if crowded >= 4.0 and state in ["chase", "rest", "shed", "spread"]: crowded = 0.0; last = "leave"; go("leave", 0.45); Game.sfx("swap", 0.7)

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	gloom = move_toward(gloom, 1.0 if state == "hour" else 0.0, dt * (0.7 if state == "hour" else 2.2)); gone = move_toward(gone, 1.0 if state == "leave" else 0.0, dt * 4.0)
	crowded = maxf(0.0, crowded - dt * 0.7); _fall(dt, hero); layer.queue_redraw(); under.queue_redraw()
	if state == "dying":
		if clock <= 0: queue_free()
		return
	if hero.dead:
		if state != "idle": go("idle"); wicks.clear()
		return
	var d := hero.m.pos - pos; var far := absf(d.x); var quick := 1.0 if phase == 1 else 0.8
	if state in ["idle", "chase"] and far > 6: face = 1 if d.x > 0 else -1
	if push != 0: _move(push * dt, r)
	if phase == 1 and hp <= 92 and state in ["chase", "rest"]:
		phase = 2; go("unveil", 1.9); last = "hour"; Game.sfx("shrine", 0.5); main.say("He lifts his veil. Gold flames for the living. Blue flames for the dead.")
	match state:
		"idle": if main.room.sealed: go("chase", 1.1)
		"chase":
			if far > 92: _walk(face * INFO.death.speed * (1.25 if phase == 2 else 1.0) * dt, r)
			if clock <= 0: _choose(far, quick)
		# ---- the snuffer: a low hook, and the high return
		"hook_up": if clock <= 0: go("hook", 0.36); Game.sfx("heavy", 0.7)
		"hook", "back":
			var u := 1.0 - clock / length; var high := state == "back"
			if u < 0.6: _walk(face * (165.0 if not high else 60.0) * _burst(u / 0.6) * dt, r)
			if not hit_done and u > 0.16 and u < 0.62 and Rect2(pos.x + (-14.0 if face > 0 else 14.0 - REACH), pos.y - (44.0 if not high else 100.0), REACH, 44.0 if not high else 82.0).intersects(hero.body()):
				hit_done = true
				if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: main.parried(self); return
				elif hero.harm(pos.x): main.impact(4, 6)
			if clock <= 0:
				if not high and randf() < (0.5 if phase == 1 else 0.8): go("turn_up", 0.34 * quick); face = 1 if d.x > 0 else -1
				else: go("rest", 1.0 * quick)
		"turn_up": if clock <= 0: go("back", 0.36); Game.sfx("heavy", 0.85)
		# ---- feathers
		"spread":
			if clock <= 0:
				go("shed", 1.7 if phase == 1 else 2.2); Game.sfx("dash", 0.5)
				var step := 78.0; var from := fposmod(hero.m.pos.x, step)
				for v in (2 if phase == 1 else 3):
					for i in range(-1, 9): _quill(from + i * step + (step / 2.0 if v % 2 == 1 else 0.0), 0.55 + v * 0.62)
		"shed": if clock <= 0: go("rest", 0.7 * quick)
		# ---- the light goes out
		"raise":
			if clock <= 0:
				go("hour", 2.1 if phase == 1 else 2.3); Game.sfx("shrine", 0.4)
				var a := randf_range(80, 250); var b := randf_range(390, 560)
				if phase == 1: wicks = [{x = a, dead = false, any = true}, {x = b, dead = false, any = true}]
				else: var side := randf() < 0.5; wicks = [{x = a, dead = side, any = false}, {x = b, dead = not side, any = false}]
				if hp <= 45:         # near the end the feathers fall in the dark as well
					for i in range(-1, 9): _quill(fposmod(hero.m.pos.x, 78.0) + i * 78.0, 1.15)
		"hour":
			if clock <= 0:
				main.shake = 6; Game.sfx("break", 0.4)
				if not spared(hero) and hero.harm(pos.x): main.impact(5, 7)
				for w in wicks: main.burst(Vector2(w.x, floor_y - 34), Color(0.7, 1.6, 2.2) if w.dead else Color(2.2, 1.5, 0.6), 14)
				wicks.clear(); go("rest", 1.35 * quick)
		# ---- a step out of the world
		"leave":
			if clock <= 0:
				var side := signf(d.x) if far > 4 else 1.0; var x := hero.m.pos.x + side * 84.0
				if x < 60 or x > r.size().x - 60: x = hero.m.pos.x - side * 84.0
				pos.x = clampf(x, 50, r.size().x - 50); face = 1 if hero.m.pos.x > pos.x else -1; go("hook_up", 0.62 * quick); Game.sfx("swap", 0.5)
		"unveil": if clock <= 0: go("raise", 0.6)
		"rest": if clock <= 0: go("chase", 0.55 * quick)
		"kneel", "stagger", "hurt": if clock <= 0: go("chase", 0.3)

func _choose(far: float, quick: float) -> void:
	var bag := ["hook", "quills", "hour", "leave"]
	if far < 120: bag = ["hook", "hook", "quills", "hour"]
	elif far > 220: bag = ["quills", "hour", "leave", "leave"]
	if fresh: bag = ["hook" if far < 140 else "leave"]; fresh = false
	bag = bag.filter(func(b): return b != last); last = bag.pick_random()
	match last:
		"hook": go("hook_up", 0.62 * quick)
		"quills": go("spread", 0.6 * quick)
		"hour": go("raise", 0.7 * quick)
		"leave": go("leave", 0.5); Game.sfx("swap", 0.7)

func _quill(x: float, wait: float) -> void: if x > 26 and x < main.room.size().x - 26: quills.append({x = x, wait = wait, y = -30.0, stuck = 0.0})

func _fall(dt: float, hero: Hero) -> void:
	for q in quills:
		if q.wait > 0: q.wait -= dt; continue
		if q.stuck > 0: q.stuck = q.stuck - dt if q.stuck > dt else -1.0
		elif q.y < floor_y:
			q.y += 980.0 * dt
			if Rect2(q.x - 6, q.y - 44, 12, 46).intersects(hero.body()) and hero.harm(q.x + 0.1): main.impact(2, 4)
			if q.y >= floor_y: q.y = floor_y; q.stuck = 0.6; main.dust(Vector2(q.x, floor_y), 2); if randf() < 0.3: Game.sfx("slash", 0.8)
	quills = quills.filter(func(q): return q.stuck >= 0.0)

func quiet() -> void: quills.clear(); wicks.clear(); gloom = 0.0; layer.queue_redraw(); under.queue_redraw()

var swung := false      # the second blow leaves him somewhere else than the first
func _pose_parts() -> void:
	if state != "rest": swung = state == "back"
	var u := clampf(1.0 - clock / length, 0, 0.999); var bare := phase == 2; var a := "idle"; var i := -1
	match state:
		"hook_up", "leave": a = "hook_up"; i = _step(a, u)
		"hook": a = "hook"; i = _step(a, u * 1.35)
		"turn_up": a = "turn_up"; i = _step(a, u)
		"back": a = "back"; i = _step(a, u * 1.3)
		"spread": a = "spread"; i = _step(a, u)
		"shed": a = "shed"; i = _loop(a, 1.50)
		"raise": a = "raise"; i = _step(a, u)
		"hour": a = "hour"; i = _loop(a, 1.00)
		"unveil": a = "unveil"; i = _step(a, u * 1.5)
		"rest": a = "rest3" if swung else "rest"; i = _step(a, u * 1.4)
		"hurt", "stagger": a = "hurt"; i = _step(a, u)
		"kneel": a = "kneel"; i = _loop(a, 0.75)
		"impaled": a = "impaled"; i = _step(a, (length - clock) / 0.30)
		"dying": a = "death"; i = _step(a, (length - clock) / 1.53)
	if i < 0: var q := _stand(0.6, "glide"); a = q[0]; i = q[1]
	if bare: a = "set_2" if a == "set" else (a + "2" if rig.anims.has(a + "2") else a)
	_show(a, i); _light(state in ["hook_up", "spread", "raise", "turn_up"] and clock < 0.24 and fmod(clock, 0.1) < 0.05)
	if state == "dying": mat.set_shader_parameter("fade", clampf(1.0 - clock / 1.6, 0, 1))
	elif gone > 0: mat.set_shader_parameter("fade", gone)
	if not state in ["kneel", "impaled", "dying"]: spr.offset.y += roundf(sin(t * 2.0) * 2.5) - 3
	lamp.position = Vector2(face * 10, -96); lamp.energy = 0.0 if state == "dying" else (0.5 + 0.06 * sin(t * 5) + (0.3 if bare else 0.0)) * (1.0 - gone) * (1.0 - gloom * 0.5)

func _draw() -> void:
	draw_rect(Rect2(-24, -1, 48, 2), Color(0, 0, 0, 0.35 * (1.0 - gone))); var u := 1.0 - clock / length; var tones := [Color("fbfdff"), Color("a9bcd8"), Color("46567c")]
	if state == "hook": crescent(self, Vector2(face * 6, -32), 118, 34, u, face, false, tones)
	elif state == "back": crescent(self, Vector2(face * 4, -58), 114, 72, u, face, true, tones)

## The dark gathers everywhere except around the flames that shelter you.
func _draw_gloom() -> void:
	if gloom <= 0.02: return
	for i in 80:
		var x := i * 8.0; var near := 999.0
		for w in wicks: near = minf(near, absf(x + 4 - w.x))
		var a: float = gloom * 0.86 * clampf((near - SHELTER + 6.0) / 26.0, 0.0, 1.0); a = floorf(a * 6.0) / 6.0
		if a > 0: under.draw_rect(Rect2(x, 0, 8, 360), Color(0.012, 0.016, 0.04, a))

func _draw_loose() -> void:
	for w in wicks:
		var c: Array = RoomView.COLD if w.dead else RoomView.HOT; var y := floor_y
		for j in 23: var k := (j - 11) * 4.0; layer.draw_rect(Rect2(roundf(w.x + k), y - 2 - (1 if j % 2 else 0), 3, 1), Color(c[1], 0.9 if fmod(t + j * 0.05, 0.4) < 0.3 or clock > 0.6 else 0.3))
		layer.draw_rect(Rect2(roundf(w.x) - 3, y - 26, 6, 26), Color("cdbf9f")); layer.draw_rect(Rect2(roundf(w.x) - 3, y - 26, 2, 26), Color("f1e8cf")); layer.draw_rect(Rect2(roundf(w.x) - 5, y - 3, 10, 3), Color("8d7f66"))
		RoomView.tongues(layer, Vector2(w.x, y - 26), 7.0, t, c)
	for q in quills:
		if q.wait > 0:
			if q.wait < 0.5:
				var u: float = 1.0 - q.wait * 2.0; var w := roundf(4 + 8 * u); layer.draw_rect(Rect2(roundf(q.x) - w, floor_y - 3, w * 2, 3), Color(1.3, 1.6, 2.0, 0.5 + 0.5 * u)); layer.draw_rect(Rect2(roundf(q.x) - 1, 24, 2, floor_y - 24), Color(0.8, 0.92, 1.1, 0.10 + 0.30 * u))
			continue
		var x := roundf(q.x); var y := roundf(q.y)       # a long black feather with a frozen edge, shaft down
		if q.stuck == 0.0: layer.draw_rect(Rect2(x - 3, y - 130, 7, 74), Color(0.7, 0.85, 1.1, 0.22)); layer.draw_rect(Rect2(x, y - 170, 1, 116), Color(1.2, 1.4, 1.7, 0.5))
		for j in 13:
			var wd: float = [1, 2, 4, 5, 6, 7, 7, 7, 6, 5, 4, 3, 1][j]; layer.draw_rect(Rect2(x - wd - 1, y - 8 - j * 4, wd * 2 + 3, 4), Color(1.15, 1.4, 1.8)); layer.draw_rect(Rect2(x - wd, y - 8 - j * 4, wd * 2 + 1, 4), Color("151a2e") if j % 3 else Color("34406a"))
		layer.draw_rect(Rect2(x, y - 56, 1, 56), Color(1.3, 1.5, 1.8))
