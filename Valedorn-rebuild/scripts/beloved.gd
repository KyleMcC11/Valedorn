class_name Beloved
extends Node2D
## The other one. In the Cradle the realms have run together and they can walk side by side: this one follows
## in the leader's own footsteps, answers every blow, and carries a circle of their own world around them.

const GAP := 40.0            # how much of the path lies between them
const WORLD := 86.0          # how wide the circle of the other realm is
var main: Node
var spr: Sprite2D
var mat: ShaderMaterial
var lamp: PointLight2D
var elara := true
var pos := Vector2.ZERO
var face := 1
var trail: Array = []        # {p, f, w, g, d}: place, picture, facing, on the ground, distance from the one before
var total := 0.0
var act := ""
var age := 0.0
var wait := 0.0
var done := false
var still := 0.0
var open := 0.0              # how far the circle has opened
var turning := 0.0           # while they change over, the old ring crosses the screen
var frame := 52
var glow := 0.0

func setup(m: Node) -> void:
	main = m; z_index = 4
	spr = Sprite2D.new(); spr.hframes = 8; spr.vframes = 13; add_child(spr)
	mat = ShaderMaterial.new(); mat.shader = load("res://shaders/figure.gdshader"); spr.material = mat
	lamp = PointLight2D.new(); lamp.texture = RoomView.glow_texture(); lamp.position = Vector2(0, -40); lamp.height = 40; lamp.texture_scale = 2.2; add_child(lamp)
	place(); skin()

func place() -> void:
	trail.clear(); total = 0.0; pos = main.hero.m.pos; face = main.hero.m.face; ground = true
	for way in [-face, face]:      # a step behind if there is floor, a step ahead if there is not
		var x: float = pos.x + way * 30.0; var cy: int = int(pos.y / 20.0)
		if main.room.solid(int(x / 20.0), cy) and not main.room.solid(int(x / 20.0), cy - 1) and not main.room.solid(int(x / 20.0), cy - 2): pos.x = x; return

func skin() -> void:
	elara = not main.hero.m.elara; spr.texture = RoomView.art("elara" if elara else "caelen"); var c := Color(0.45, 0.85, 1.0) if elara else Color(1.0, 0.75, 0.5)
	lamp.color = c; lamp.energy = 0.34 if elara else 0.26; mat.set_shader_parameter("rim_color", c); mat.set_shader_parameter("rim", 1.0 if Game.fx[5] else 0.0)

## The leader strikes; this one strikes too, if there is anyone to strike.
func answer() -> void: if wait <= 0 and act == "" and _foe() != null: act = "light"; age = 0.0; done = false; wait = 0.85

func _foe() -> Foe:
	var best: Foe = null; var far := 230.0 if elara else 96.0
	for f in main.foes:
		if is_instance_valid(f) and f.state != "dying" and f.pos.distance_to(pos) < far: best = f; far = f.pos.distance_to(pos)
	return best

func tick(dt: float) -> void:
	var h: Hero = main.hero; wait -= dt; age += dt; glow = maxf(0.0, glow - dt * 3.0)
	if elara == h.m.elara: skin(); turning = 0.62; open = 0.0; glow = 0.7
	# ---- the path the leader took
	var last: Vector2 = pos if trail.is_empty() else trail[-1].p; var gone := last.distance_to(h.m.pos)
	if gone > 110.0: place()
	elif gone > 0.5:
		var f: int = h.spr.frame
		if h.act != "" or h.rolling(): f = Hero.RUNS[int(elara)][int(h.run_phase) % 12] if h.m.grounded else 46
		trail.append({p = h.m.pos, f = f, w = h.m.face, g = h.m.grounded or h.m.climb, d = gone}); total += gone
	var moved := false; var air := 230.0 * dt
	while not trail.is_empty() and (total > GAP or (air > 0.0 and not _standing())):
		var n: Dictionary = trail.pop_front(); total -= n.d
		if total <= GAP: air -= n.d
		pos = n.p; frame = n.f; face = n.w; ground = n.g; moved = true
	still = 0.0 if moved else still + dt
	if not moved:
		frame = 52 + int(still * 7.5) % 12
		if absf(h.m.pos.x - pos.x) > 6: face = 1 if h.m.pos.x > pos.x else -1
	# ---- and the blow that answers
	var lunge := 0.0
	if act == "light":
		var u := clampf(age / 0.34, 0.0, 0.999); var foe := _foe()
		if foe and not done: face = 1 if foe.pos.x > pos.x else -1
		if not elara: lunge = sin(minf(1.0, u * 1.5) * PI * 0.5) * 30.0 * (1.0 - smoothstep(0.75, 1.0, u))
		frame = Hero.LIGHT[int(elara)][0][int(u * 8)]
		if not done and age > 0.12:
			done = true
			if elara:
				var at := pos + Vector2(face * 20, -34); Game.sfx("bolt", 1.2)
				var aim: Vector2 = (foe.body().get_center() - at).normalized() if foe else Vector2(face, 0); main.shoot(at, aim * 340.0, true)
			else: Game.sfx("slash", 0.9); main.strike(Rect2(pos.x + (0.0 if face > 0 else -84.0), pos.y - 58, 84, 60), 3, {}, false)
		if age > 0.34: act = ""
	if h.dead: frame = 15
	position = (pos + Vector2(face * lunge, 0)).round(); spr.frame = frame; spr.flip_h = face < 0; spr.offset = Vector2(8.0 * face, -38)
	mat.set_shader_parameter("rim_dir", Vector2(-1.0 if face > 0 else 1.0, -1)); mat.set_shader_parameter("flash", glow); mat.set_shader_parameter("flash_color", lamp.color)
	# ---- their own world, carried with them
	turning -= dt
	if turning <= 0.0: open = move_toward(open, 1.0, dt * 1.8); main.view.both(pos - Vector2(0, 28), (WORLD + 3.0 * sin(main.clock * 1.7)) * (1.0 - pow(1.0 - open, 3.0)))
	queue_redraw()

var ground := true
func _standing() -> bool: return ground

func _draw() -> void:
	if ground: draw_rect(Rect2(-15, -1, 30, 2), Color(0, 0, 0, 0.35))
	if act == "light" and not elara and age > 0.08 and age < 0.3: Foe.crescent(self, Vector2(face * 4, -30), 54, 30, (age - 0.08) / 0.22, face, false, [Color("f4efe0"), Color("c9343a"), Color("7d1a26")])
