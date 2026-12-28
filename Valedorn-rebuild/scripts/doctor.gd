class_name Doctor
extends Foe
## The Plague Doctor. Everything he does comes from what he carries: the lantern on its chain, the vials,
## the breath behind the mask, the bone cane, and the crows under his cloak.

const LAMP := preload("res://art/lamp.png")
const CROW := preload("res://art/crow.png")
const RIBS := preload("res://art/ribs.png")
const VIAL := preload("res://art/vial.png")
const MIASMA := preload("res://art/miasma.png")
const FIRE := [Color("fff2c4"), Color("ffc24a"), Color("e8742a"), Color("8a2c1c")]
const FOUL := [Color("dbe88a"), Color("a3bf45"), Color("647d2a"), Color("37481f")]
var phase := 1
var last := ""
var move := ""                 # whirl, vials, breath, bones, crows
var beat := 0                  # which sweep of the lantern this is
var sweeps := 2
var lamp_at := Vector2.ZERO
var trail: Array = []
var foul: Array = []           # everything he leaves in the air or on the floor
var layer: Node2D
var gone := false
var land_x := 0.0
var fresh := true

func setup(k: String, p: Vector2, owner_main: Node) -> void:
	super(k, p, owner_main)
	layer = Node2D.new(); layer.top_level = true; layer.z_index = 7; layer.draw.connect(_draw_foul)
	var m := CanvasItemMaterial.new(); m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED; layer.material = m; add_child(layer)

func hand() -> Vector2:
	var q: Array = rig.points[spr.frame]; var f: Array = rig.foot
	return pos + Vector2((q[0] - f[0]) * -face, q[1] - f[1])

## True in the instant a parry would catch the lantern. Used by the tests.
func parry_due(h: Hero) -> bool: return state == "lash" and clock > 0 and length - clock < 0.12 and absf(h.m.pos.x - pos.x) < 125
func untouchable() -> bool: return gone

func body() -> Rect2: return Rect2(-9999, 0, 1, 1) if gone else super()

func tick(dt: float, r: Room, hero: Hero) -> void:
	t += dt; clock -= dt; flash -= dt; push = move_toward(push, 0, 500 * dt)
	_foul(dt, r, hero)
	if state == "dying":
		if clock <= 0: queue_free()
		return
	if hero.dead: gone = false; if state != "idle": go("idle"); return
	var d := hero.m.pos - pos; var far := absf(d.x)
	if state in ["idle", "chase"] and far > 4: face = 1 if d.x > 0 else -1
	if push != 0 and not gone: _walk(push * dt, r)
	if phase == 1 and hp <= 32 and state in ["chase", "recover"]:
		phase = 2; go("unfurl", 1.3); main.shake = 8; Game.sfx("break", 0.6); main.say("The cloak opens. Something inside it is still alive.")
		for i in 10: _crow(pos + Vector2(randf_range(-20, 20), randf_range(-80, -20)), Vector2(randf_range(-160, 160), randf_range(-190, -70)), 1.6, false)
	match state:
		"idle": if far < 300: go("chase", 0.7)
		"chase":
			if far > 74: _walk(face * INFO.doctor.speed * (1.25 if phase == 2 else 1.0) * dt, r)
			if clock <= 0: _choose(far, r)
		# ---- the lantern: circles overhead, then two or three sweeping lashes
		"whirl":
			_spin(dt)
			if clock <= 0: beat = 0; go("lash", 0.34); Game.sfx("heavy", 0.75)
		"lash":
			_sweep(hero, r, dt)
			if state == "lash" and clock <= 0:
				beat += 1
				if beat < sweeps: go("gather", 0.24 if phase == 2 else 0.32); face = 1 if hero.m.pos.x > pos.x else -1
				else: go("recover", 0.85 if phase == 1 else 0.6)
		"gather":
			lamp_at = lamp_at.lerp(_lamp_goal(0.0, beat), 1.0 - exp(-14.0 * dt)); _mark()
			if clock <= 0: go("lash", 0.32); Game.sfx("heavy", 0.75 + beat * 0.12)
		# ---- vials that shatter into pools
		"draw":
			if clock <= 0:
				go("toss", 0.42); Game.sfx("slash", 0.7); var n := 3 if phase == 1 else 5
				for i in n:
					var reach := clampf(far - 30, 40, 330) + (i - (n - 1) / 2.0) * 62.0; var up := -230.0 - i * 16; var fall := (-up + sqrt(up * up + 2 * 620.0 * 78.0)) / 620.0
					foul.append({k = "vial", p = pos + Vector2(face * 30, -78), v = Vector2(face * reach / fall, up), t = 4.0, a = randf() * 6})
		"toss": if clock <= 0: go("recover", 0.5)
		# ---- the breath
		"inhale": if clock <= 0: go("breathe", 1.0 if phase == 1 else 1.35); Game.sfx("dash", 0.5)
		"breathe":
			beat += 1
			if beat % 5 == 0: foul.append({k = "cloud", p = pos + Vector2(face * 46, -58 + randf_range(-5, 5)), v = Vector2(face * randf_range(115, 190), randf_range(50, 92)), t = 1.8, life = 1.8, r = 5.0, a = randf() * 9})
			if clock <= 0: go("recover", 0.75)
		# ---- the bone garden
		"raise":
			if clock <= 0:
				go("plant", 0.9); Game.sfx("break", 0.8); main.shake = 8; main.dust(pos + Vector2(face * 6, 0), 14)
				for i in range(1, 9):
					for s in ([1, -1] if phase == 2 else [face]): _rib(pos.x + s * (34 + i * 33), 0.16 + i * 0.085, r)
		"plant": if clock <= 0: go("recover", 0.45)
		# ---- the crows
		"scatter":
			if clock <= 0:
				gone = true; Game.sfx("dash", 0.7); var side: float = -hero.m.face if randf() < 0.75 else hero.m.face
				land_x = clampf(hero.m.pos.x + side * 86, 60, r.size().x - 60)
				if absf(land_x - hero.m.pos.x) < 56: land_x = clampf(hero.m.pos.x - side * 86, 60, r.size().x - 60)
				go("flock", 1.15 if phase == 1 else 1.7)
				for i in 16: _crow(pos + Vector2(randf_range(-22, 22), randf_range(-92, -8)), Vector2(randf_range(-120, 120), randf_range(-170, -40)), length, false, Vector2(land_x, pos.y - 44))
				if phase == 2:
					for i in 4: foul.append({k = "dive", p = Vector2(clampf(hero.m.pos.x + (i - 1.5) * 74 + randf_range(-16, 16), 40, r.size().x - 40), 52.0), v = Vector2.ZERO, t = 2.6, wait = 0.35 + i * 0.2, a = randf() * 5})
		"flock":
			if clock <= 0.12 and gone: gone = false; pos.x = land_x; face = 1 if hero.m.pos.x > pos.x else -1; main.burst(pos + Vector2(0, -44), Color("23202c"), 26)
			if clock <= 0: sweeps = 1 if phase == 1 else 2; _begin_whirl(0.42)
		"unfurl": if clock <= 0: move = "crows"; last = move; go("scatter", 0.4)
		"recover": if clock <= 0: go("chase", 0.7 if phase == 1 else 0.35)
		"kneel", "stagger", "hurt": if clock <= 0: go("chase", 0.3)
	var g := _ground(r)
	if pos.y < g: pos.y = minf(g, pos.y + 300 * dt)

func _choose(far: float, _r: Room) -> void:
	var bag := ["whirl", "whirl", "vials", "breath", "bones", "crows"]
	if far > 170: bag = ["vials", "vials", "bones", "crows"]
	elif far < 80: bag = ["whirl", "whirl", "breath", "crows"]
	if fresh: bag = ["whirl"]; fresh = false
	bag = bag.filter(func(b): return b != last)
	move = bag.pick_random() if not bag.is_empty() else "whirl"; last = move; beat = 0
	var quick := 1.0 if phase == 1 else 0.8
	match move:
		"whirl": sweeps = 2 if phase == 1 else 3; _begin_whirl(0.85 * quick)
		"vials": go("draw", 0.5 * quick)
		"breath": go("inhale", 0.65 * quick)
		"bones": go("raise", 0.75 * quick)
		"crows": go("scatter", 0.45)

func _begin_whirl(time: float) -> void: go("whirl", time); trail.clear(); lamp_at = pos + Vector2(face * 24, -70); Game.sfx("dash", 0.6)

func _spin(_dt: float) -> void:
	var u := 1.0 - clock / length; var a := u * u * 17.0; var w := lerpf(14, 46, u)
	lamp_at = pos + Vector2(face * 6 + cos(a) * w * 1.25, -104 + sin(a) * w * 0.42); _mark()

## Where the lantern is at moment u of a sweep. Odd sweeps come back the other way.
func _lamp_goal(u: float, n: int) -> Vector2:
	var a := lerpf(-2.7, 1.5, u) if n % 2 == 0 else lerpf(1.5, -2.3, u)
	var q := Vector2(30 + cos(a) * 86, minf(-9.0, -66 + sin(a) * 74)); return pos + Vector2(q.x * face, q.y)

func _sweep(hero: Hero, r: Room, dt: float) -> void:
	_walk(face * 70 * dt, r)
	var u := 1.0 - clock / length
	for i in 3:
		lamp_at = _lamp_goal(clampf(smoothstep(0.0, 1.0, u) - (2 - i) * 0.03, 0, 1), beat); _mark()
		if not hit_done and hero.body().grow(9).has_point(lamp_at):
			hit_done = true
			if hero.parry_time > 0 and signf(pos.x - hero.m.pos.x) == hero.m.face: trail.clear(); main.parried(self); return
			elif hero.harm(pos.x): main.impact(4, 6); main.burst(lamp_at, Color(1.4, 0.8, 0.3), 14)

func _mark() -> void:
	trail.push_front([lamp_at, t])
	while trail.size() > 0 and t - trail[-1][1] > 0.17: trail.pop_back()

func _rib(x: float, wait: float, r: Room) -> void:
	if x > 34 and x < r.size().x - 34: foul.append({k = "rib", p = Vector2(x, pos.y), v = Vector2.ZERO, t = wait + 0.95, wait = wait + 0.24, a = randi() % 3, flip = randf() < 0.5})

func _crow(p: Vector2, v: Vector2, life: float, bites: bool, home_to = null) -> void: foul.append({k = "crow", p = p, v = v, t = life, life = life, a = randf() * 5, bites = bites, to = home_to})

## Moves whatever he has loosed, and hurts whoever it touches.
func _foul(dt: float, r: Room, hero: Hero) -> void:
	var who := hero.body()
	for f in foul:
		f.t -= dt; f.a += dt if f.k != "rib" else 0.0
		match f.k:
			"vial":
				f.v.y += 620 * dt; f.p += f.v * dt
				if randf() < 0.35: main.bits.append({p = f.p, v = Vector2(randf_range(-10, 10), 10), t = 0.35, g = 200.0, c = FOUL[1], s = 1})
				if hero.act in ["light", "heavy"] and main._swinging() and hero.reach().has_point(f.p): f.t = 0; main.burst(f.p, FOUL[1], 14); Game.sfx("parry", 1.5); continue
				var ground: bool = r.solid(floori(f.p.x / 20), floori(f.p.y / 20)) and f.p.y > 60
				if ground or who.has_point(f.p):
					f.t = 0; main.burst(f.p, FOUL[1], 16); Game.sfx("break", 1.9)
					foul.append({k = "pool", p = Vector2(clampf(f.p.x, 40, r.size().x - 40), _ground(r)), v = Vector2.ZERO, t = 3.4, a = randf() * 9})
			"pool": if f.t > 0.4 and hero.m.grounded and absf(hero.m.pos.x - f.p.x) < 27 and absf(hero.m.pos.y - f.p.y) < 8 and hero.harm(f.p.x): main.impact(2, 3)
			"cloud":
				f.v.x = move_toward(f.v.x, 0, 74 * dt); f.p += f.v * dt; f.r = minf(17.0, f.r + 17 * dt); var low := _ground(r) - 9.0
				if f.p.y > low: f.p.y = low; f.v.y = 0
				if f.t > 0.35 and Rect2(f.p.x - f.r * 0.8, f.p.y - f.r * 0.7, f.r * 1.6, f.r * 1.4).intersects(who) and hero.harm(f.p.x): main.impact(2, 3)
			"rib":
				var up: float = f.wait - (0.0 if f.t > 0 else 0.0); f.wait -= dt
				if up > 0 and f.wait <= 0: main.dust(f.p, 5); Game.sfx("hit", 0.8); main.shake = maxf(main.shake, 2.5)
				if f.wait <= 0 and f.t > 0.2 and Rect2(f.p.x - 9, f.p.y - 56, 18, 56).intersects(who) and hero.harm(f.p.x): main.impact(3, 5)
			"crow":
				if f.to != null and f.t < f.life * 0.66: f.v = f.v.lerp((f.to + Vector2(sin(f.a * 7) * 18, cos(f.a * 5) * 26) - f.p) * 5.0, 1.0 - exp(-5.0 * dt))
				else: f.v.y += sin(f.a * 9) * 90 * dt
				f.p += f.v.limit_length(430) * dt
			"dive":
				f.wait -= dt
				if f.wait <= 0:
					if f.v == Vector2.ZERO: f.v = (hero.m.pos + Vector2(0, -22) - f.p).normalized() * 370; Game.sfx("slash", 1.5)
					f.p += f.v * dt
					if main._swinging() and hero.reach().has_point(f.p): f.t = 0; main.burst(f.p, Color("3a3648"), 16); Game.sfx("hit", 1.4)
					elif Rect2(f.p - Vector2(8, 6), Vector2(16, 12)).intersects(who) and hero.harm(f.p.x - f.v.x): f.t = 0; main.impact(2, 3); main.burst(f.p, Color("3a3648"), 12)
					elif r.solid(floori(f.p.x / 20), floori(f.p.y / 20)) and f.p.y > 60: f.t = 0; main.burst(f.p, Color("3a3648"), 12)
	foul = foul.filter(func(f): return f.t > 0)
	layer.queue_redraw()

func hurt(n: int, from: float, strong: bool) -> void:
	if gone: return
	super(n, from, strong)
	if state == "dying": quiet()

## His things go out with him.
func quiet() -> void:
	trail.clear()
	for f in foul: main.burst(f.p, FOUL[2] if f.k in ["pool", "cloud", "vial"] else Color("4a4048"), 5)
	foul.clear()

func _process(dt: float) -> void:
	super(dt)
	spr.visible = not gone; if lamp: lamp.visible = not gone
	if state in ["whirl", "lash", "gather"] and lamp: lamp.position = lamp_at - position; lamp.energy = 0.9
	if not trail.is_empty() and not state in ["whirl", "lash", "gather"]: trail.clear()

func _pose_parts() -> void:
	var u := clampf(1.0 - clock / length, 0, 0.999); var a := "idle"; var i := int(t * 7) % 12
	match state:
		"chase":
			if absf(main.hero.m.pos.x - pos.x) > 74: a = "walk"; i = int(stride * 12) % 12
		"whirl", "gather": a = "whirl"; i = int(t * 13) % 6
		"lash": a = "lash"; i = mini(3, int(u * 5))
		"draw": a = "draw"; i = mini(3, int(u * 5))
		"toss": a = "toss"; i = mini(3, int(u * 6))
		"inhale": a = "inhale"; i = mini(4, int(u * 7))
		"breathe": a = "breathe"; i = int(t * 10) % 4
		"raise": a = "raise"; i = mini(4, int(u * 7))
		"plant": a = "plant"; i = mini(3, int((length - clock) / 0.05)) if u < 0.4 else 3
		"scatter": a = "scatter"; i = mini(3, int(u * 4))
		"flock": a = "scatter"; i = 1
		"unfurl": a = "unfurl"; i = int(t * 12) % 4
		"hurt": a = "hurt"; i = 0 if u < 0.5 else 1
		"kneel", "stagger": a = "kneel"; i = int(t * 7) % 8
		"impaled": a = "impaled"; i = mini(2, int((length - clock) / 0.09))
		"dying": a = "death"; i = mini(13, int((length - clock) / 0.075))
	spr.frame = int(rig.anims[a].start) + i
	var foot: Array = rig.foot; spr.offset = Vector2((rig.w / 2.0 - foot[0]) * -face, rig.h / 2.0 - foot[1])
	var warn := state in ["whirl", "draw", "inhale", "raise"] and clock < 0.22 and fmod(clock, 0.1) < 0.05
	mat.set_shader_parameter("flash", 0.85 if flash > 0.05 else (0.4 if warn else 0.0))
	mat.set_shader_parameter("flash_color", Color(1, 0.95, 0.9) if flash > 0.05 else Color(1, 0.55, 0.2))
	mat.set_shader_parameter("fade", clampf(1.0 - clock / 0.6, 0, 1) if state == "dying" else (u * 0.9 if state == "scatter" else 0.0))
	if lamp: lamp.position = Vector2(face * 36, -48); lamp.energy = 0.0 if state == "dying" else 0.4 + 0.05 * sin(t * 9)
	queue_redraw()

func _draw() -> void:
	if not gone: draw_rect(Rect2(-24, -1, 48, 2), Color(0, 0, 0, 0.35))

# ---- drawing, all in flat tones

func _disc(p: Vector2, rad: float, c: Color, squash := 1.0) -> void:
	var h := int(rad * squash)
	for y in range(-h, h + 1):
		var w := roundf(sqrt(maxf(0, 1.0 - pow(y / maxf(1.0, rad * squash), 2))) * rad); layer.draw_rect(Rect2(roundf(p.x) - w, roundf(p.y) + y, w * 2, 1), c)

func _draw_foul() -> void:
	for f in foul: if f.k == "pool":
		var k := clampf(f.t / 0.5, 0, 1) * clampf((3.4 - f.t) / 0.15, 0, 1); var w := 27.0 * k
		layer.draw_rect(Rect2(roundf(f.p.x - w), f.p.y - 2, w * 2, 3), FOUL[3]); layer.draw_rect(Rect2(roundf(f.p.x - w * 0.85), f.p.y - 3, w * 1.7, 2), FOUL[2]); layer.draw_rect(Rect2(roundf(f.p.x - w * 0.55), f.p.y - 3, w * 0.9, 1), FOUL[0])
		for i in 4:
			var b := fmod(f.a * 1.3 + i * 0.27, 1.0); _disc(f.p + Vector2(sin(i * 2.4 + f.a) * w * 0.7, -3 - b * 20), 2.6 * (1.0 - b), FOUL[1])
	for f in foul: if f.k == "rib":
		if f.wait > 0:
			if f.wait < 0.24: for i in 4: layer.draw_rect(Rect2(f.p.x - 9 + i * 5 + (int(t * 30) % 2), f.p.y - 2 - (i % 2) * 2, 3, 2), Color("d8c79a"))
		else:
			var h := 76.0 * minf(1.0, -f.wait / 0.07) * clampf(f.t / 0.22, 0, 1); layer.draw_set_transform(Vector2(f.p.x, f.p.y + 3), 0, Vector2(-1 if f.flip else 1, 1)); layer.draw_texture_rect_region(RIBS, Rect2(-20, -h, 40, h), Rect2(int(f.a) * 40, 0, 40, h)); layer.draw_set_transform(Vector2.ZERO)
	for tone in 4:
		for f in foul: if f.k == "cloud":
			var i := clampi(int((1.0 - f.t / f.life) * 8), 0, 7); var q := Vector2(roundf(f.p.x) - 32, roundf(f.p.y) - 27)
			layer.draw_texture_rect_region(MIASMA, Rect2(q, Vector2(64, 48)), Rect2(i * 64, tone * 48, 64, 48))
	# the lantern's fire: a solid ribbon that narrows behind it, then the chain, then the lamp
	if state in ["whirl", "lash", "gather"] and not gone:
		var strong := 1.0 if state == "lash" else 0.5
		for c in [3, 2, 1, 0]:
			for i in range(trail.size() - 1, 0, -1):
				var u: float = 1.0 - (t - trail[i][1]) / 0.17; var w: float = [4.0, 8.0, 12.0, 15.0][c] * u * strong
				if w < 1: continue
				var p0: Vector2 = trail[i][0]; var p1: Vector2 = trail[i - 1][0]; var n := maxi(1, int(p0.distance_to(p1) / 3.0))
				for j in n: var q := p0.lerp(p1, j / float(n)); layer.draw_rect(Rect2((q - Vector2(w, w) * 0.5 + Vector2(0, c)).round(), Vector2(ceilf(w), ceilf(w))), FIRE[c])
		var h := hand(); var n := int(h.distance_to(lamp_at) / 5.0)
		for i in n: layer.draw_rect(Rect2((h.lerp(lamp_at, i / float(n)) - Vector2(1, 1)).round(), Vector2(3, 2) if i % 2 == 0 else Vector2(2, 3)), Color("8a7a5c") if i % 2 == 0 else Color("4a4036"))
		var tilt := (lamp_at - h).angle() - PI / 2; layer.draw_set_transform(lamp_at.round(), snappedf(tilt, PI / 8)); layer.draw_texture(LAMP, Vector2(-9, -6)); layer.draw_set_transform(Vector2.ZERO)
	for f in foul:
		match f.k:
			"vial": layer.draw_set_transform(f.p.round(), snappedf(f.a * 11, PI / 4)); layer.draw_texture(VIAL, Vector2(-6, -9)); layer.draw_set_transform(Vector2.ZERO)
			"crow": _bird(f.p, f.v, f.a, minf(1.0, f.t * 6))
			"dive":
				if f.wait > 0: _bird(f.p + Vector2(0, sin(f.a * 6) * 3), Vector2(main.hero.m.pos.x - f.p.x, 0), f.a, 1.0)
				if f.wait > 0 and fmod(f.a, 0.16) < 0.08: layer.draw_rect(Rect2(f.p + Vector2(-1, -14), Vector2(3, 5)), Color("ff5a3a"))
				if f.wait <= 0: _bird(f.p, f.v, 0.2, 1.0)

func _bird(p: Vector2, v: Vector2, a: float, show: float) -> void:
	if show < 0.3: return
	layer.draw_set_transform(p.round(), 0, Vector2(-1 if v.x > 0 else 1, 1)); layer.draw_texture_rect_region(CROW, Rect2(-17, -16, 34, 30), Rect2([0, 1, 2, 3, 4][int(a * 13) % 5] * 34, 0, 34, 30)); layer.draw_set_transform(Vector2.ZERO)
