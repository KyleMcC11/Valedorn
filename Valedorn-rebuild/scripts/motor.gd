class_name Motor
extends RefCounted
## Movement rules only: no drawing, no input device. The game and the tests both run this.

const HALF := 8.0
const TALL := 46.0
const GRAVITY := 1120.0
const JUMP := -432.0
const FALL_MAX := 490.0
const RUN := [154.0, 196.0]          # Caelen, Elara
const ACCEL := [1750.0, 2300.0]     # up to speed in a few steps, and stopped in as few
const HANG := 58.0                   # slower than this at the top of a jump, they hang for a moment
const COYOTE := 0.095
const BUFFER := 0.13
const LEAP := [-432.0, -454.0]      # she jumps a little higher
const GLIDE := 105.0                 # and falls slowly while Jump is held
const ROLL_TIME := 0.34
const ROLL_SPEED := 285.0
const CLING := 70.0                  # sliding down a wall with the Iron Grip
const DASH_TIME := 0.24
const DASH_SPEED := 400.0
const DASH_WAIT := 0.5
const THREAD := 190.0                # how far the Red Thread reaches
const REEL := 540.0
const CLIMB := 118.0

var pos := Vector2(200, 300)         # the point between the feet
var vel := Vector2.ZERO
var elara := false
var face := 1
var grounded := true
var coyote := 0.0
var buffer := 0.0
var air_jump := false
var air_dash := false
var dash := 0.0
var dash_wait := 0.0
var dash_dir := 1
var plunge := false
var stun := 0.0
var drop := 0.0
var reel := false                    # being drawn along the Red Thread
var ring := Vector2.ZERO
var ring_wait := 0.0
var events: Array[String] = []       # cleared each step: jump, land, dash, swap, break, spike

# intent, set before each step
var ax := 0
var jump_press := false
var jump_hold := false
var dash_press := false
var swap_press := false
var plunge_press := false
var thread_press := false
var down := false
var up := false
var climb := false                   # on a ladder
var gliding := false
var wall := 0                        # which side the Iron Grip holds: -1, 0, 1
var inside := INF                    # where a dash that is not yet clear of the thorns had got to
var kick := 0.0                      # just after leaping from a wall
var rooted := false                  # held in place by a heavy blow, a parry or a prayer
var striding := false                # a light blow struck without stopping

func copy() -> Motor:
	var m := Motor.new()
	for k in ["pos", "vel", "elara", "face", "grounded", "coyote", "buffer", "air_jump", "air_dash", "dash", "dash_wait", "dash_dir", "plunge", "stun", "drop", "reel", "ring", "ring_wait", "climb", "gliding", "wall", "kick"]:
		m.set(k, get(k))
	return m

## Is there a wall of light here that holds whoever is walking?
func _barred(r: Room) -> bool:
	for y in [pos.y - 2.0, pos.y - 23.0, pos.y - TALL + 1.0]:
		for x in [pos.x - HALF + 0.5, pos.x + HALF - 0.5]:
			if r.at(floori(x / Room.T), floori(y / Room.T)) == ("U" if elara else "V"): return true
	return false

func ghostly() -> bool:
	return dash > 0.0 and elara and Game.has("mist")

func hits(r: Room, p: Vector2) -> bool:
	var g := ghostly(); var who := int(elara)
	var y0 := floori((p.y - TALL) / Room.T); var y1 := floori((p.y - 0.01) / Room.T)
	var x0 := floori((p.x - HALF) / Room.T); var x1 := floori((p.x + HALF - 0.01) / Room.T)
	for cy in range(y0, y1 + 1):
		for cx in range(x0, x1 + 1):
			if r.solid(cx, cy, g, who): return true
	return false

## Is he standing inside the ground? A little depth is allowed on hills, where the feet reach into the step ahead.
func buried(r: Room, p: Vector2) -> bool:
	var cy := floori((p.y - 2.0) / Room.T)
	if r.solid(floori(p.x / Room.T), cy, ghostly(), int(elara)): return true
	for c in [cy, cy + 1]:
		var t := r.top(p.x, c)
		if t != INF and p.y > t + 1.0 and p.y - t < 60.0: return true
	return false

## Whatever put him in the ground, he comes out by the shortest way.
func _unearth(r: Room) -> void:
	if dash > 0.0 or reel or climb or not buried(r, pos): return
	for i in range(1, 100):
		for way: Vector2 in [Vector2.UP, Vector2.LEFT, Vector2.RIGHT, Vector2.DOWN]:
			var p := pos + way * i
			if buried(r, p) or hits(r, p - Vector2(0, 11)): continue
			if way == Vector2.UP:       # and stands on it
				var t := r.top(p.x, floori((p.y - 0.5) / Room.T)); var row := floori(p.y / Room.T)
				if t != INF: p.y = t
				elif r.solid(floori(p.x / Room.T), row, false, int(elara)): p.y = row * Room.T
				vel.y = 0.0
			elif way.y == 0.0 and hits(r, p): continue
			pos = p; return

## Moved by something other than his own legs.
func shove(dx: float, r: Room) -> void:
	var v := vel.x; _move_x(dx, r); vel.x = v
	if not grounded: return
	for cy in range(floori((pos.y - 3.0) / Room.T), floori((pos.y + 3.0) / Room.T) + 1):      # the feet keep to the hill
		var t := r.top(pos.x, cy)
		if t != INF and absf(t - pos.y) < 3.0: pos.y = t; return

func step(dt: float, r: Room) -> void:
	events.clear(); _unearth(r)
	coyote = COYOTE if grounded else coyote - dt
	buffer = BUFFER if jump_press else buffer - dt
	kick -= dt; dash_wait -= dt; drop -= dt; stun -= dt; ring_wait -= dt
	if swap_press and Game.has("ring") and dash <= 0.0:
		elara = not elara
		if _barred(r): elara = not elara; events.append("refused")      # nobody changes places inside a wall that would hold the other
		else: plunge = false; events.append("swap")
	if dash_press and elara and dash_wait <= 0.0 and stun <= 0.0 and (grounded or (Game.has("mist") and air_dash)):
		if not grounded: air_dash = false
		inside = INF; dash = DASH_TIME; dash_wait = DASH_TIME + (DASH_WAIT if not Game.vow("mist") else 0.22); dash_dir = ax if ax != 0 else face; face = dash_dir
		plunge = false; events.append("dash")
	if dash_press and not elara and grounded and dash_wait <= 0.0 and stun <= 0.0 and not rooted:   # Caelen rolls
		inside = INF; dash = ROLL_TIME; dash_wait = ROLL_TIME + 0.22; dash_dir = ax if ax != 0 else face; face = dash_dir; events.append("roll")
	if plunge_press and not elara and not grounded and Game.has("plunge") and not plunge:
		plunge = true; vel = Vector2(0, 60); events.append("plunge")
	if thread_press and Game.has("thread") and not reel and stun <= 0.0:
		var a := reachable(r)
		if a != Vector2.INF:
			ring = a; reel = true; dash = 0.0; plunge = false; grounded = false; face = face if absf(a.x - pos.x) < 6 else (1 if a.x > pos.x else -1); events.append("thread")
	if reel: climb = false; _pull(dt, r); return
	if _climb(dt, r): return
	var side := int(elara)
	if dash > 0.0:
		dash -= dt
		var spent := 1.0 - maxf(dash, 0.0) / (DASH_TIME if elara else ROLL_TIME)       # it bursts out and settles, over the same ground
		vel = Vector2(dash_dir * (DASH_SPEED if elara else ROLL_SPEED) * (1.3 - 0.6 * spent), 0 if elara else maxf(0.0, vel.y))
		if not elara and buffer > 0.0 and dash < ROLL_TIME * 0.5: dash = 0.0
		if not elara and not grounded and coyote <= 0.0: dash = 0.0   # rolled off an edge
		if dash <= 0.0:
			vel.x = dash_dir * RUN[side]
			# never end a dash inside thorns
			if hits(r, pos) and absf(pos.x - inside) > 0.01: dash = dt * 0.5; inside = pos.x      # but only while it still gets anywhere
	elif stun <= 0.0:
		if ax != 0 and not rooted and not striding: face = ax
		var want: float = 0.0 if rooted or plunge else ax * RUN[side]
		if striding and grounded: want *= 0.62
		var lean := _lean(r)
		if grounded and lean != 0 and want != 0.0: want *= 1.34 if signf(want) == lean else 0.9   # hills carry you down and hold you back
		var hurry := absf(vel.x) > absf(want) and signf(vel.x) == signf(want) and want != 0.0     # speed won on a hill is spent slowly
		var grip: float = ACCEL[side] * (0.16 if hurry and not striding else (0.45 if kick > 0.0 else (1.7 if want != 0.0 and signf(vel.x) == -signf(want) else 1.0)))
		vel.x = move_toward(vel.x, want, grip * dt)
	if dash <= 0.0:
		if buffer > 0.0 and stun <= 0.0 and not plunge and not rooted:
			if down and grounded and _on_ledge(r):
				drop = 0.2; buffer = 0; grounded = false; coyote = 0; pos.y += 2
			elif coyote > 0.0:
				vel.y = LEAP[side]; buffer = 0; coyote = 0; grounded = false; events.append("jump")
			elif wall != 0 and jump_press:
				vel = Vector2(-wall * 205.0, JUMP * 0.96); face = -wall; kick = 0.16; wall = 0; buffer = 0; events.append("kick")
			elif air_jump and jump_press and Game.has("breath"):
				vel.y = JUMP * 0.94; air_jump = false; buffer = 0; events.append("jump2")
		if vel.y < -140 and not jump_hold and stun <= 0.0: vel.y = move_toward(vel.y, -140, 2600 * dt)
		gliding = elara and jump_hold and vel.y > 0.0 and not grounded and coyote <= 0.0 and stun <= 0.0
		wall = _holds(r)
		if wall != 0: air_jump = true; face = -wall
		vel.y = minf(vel.y + (2400.0 if plunge else GRAVITY * (0.55 if jump_hold and absf(vel.y) < HANG and wall == 0 else (1.16 if vel.y > 0.0 else 1.0))) * dt, 620.0 if plunge else (CLING if wall != 0 and vel.y > 0.0 else (GLIDE if gliding else FALL_MAX)))
	else: gliding = false; wall = 0
	_move_x(vel.x * dt, r)
	_move_y(vel.y * dt, r)

## Which way the hill falls beneath their feet: 1 down to the right, -1 down to the left.
func _lean(r: Room) -> int:
	var c := r.at(floori(pos.x / Room.T), floori((pos.y - 0.5) / Room.T))
	return 1 if c in ["y", "z"] else (-1 if c in ["a", "b"] else 0)

## The Iron Grip: Caelen holds a wall he is pressed against, if there is stone at both hand and hip.
func _holds(r: Room) -> int:
	if elara or grounded or ax == 0 or plunge or stun > 0.0 or kick > 0.0 or vel.y < -60.0 or not Game.has("grip"): return 0
	var cx := floori((pos.x + ax * (HALF + 2.0)) / Room.T)
	return ax if r.solid(cx, floori((pos.y - 34) / Room.T), false, 0) and r.solid(cx, floori((pos.y - 12) / Room.T), false, 0) and r.at(cx, floori((pos.y - 34) / Room.T)) != "T" else 0

## On a slope the feet may reach into the step ahead, so the body is measured a little higher.
func _blocked(r: Room, p: Vector2) -> bool:
	for y in [pos.y, p.y]:
		for k in [0, 1]:
			var x: float = [pos.x, p.x][k]; var t := r.top(x, floori((y - 0.5) / Room.T))
			if t != INF and absf(t - y) < 12.5: return hits(r, p - Vector2(0, 11))
	return hits(r, p)

## The nearest iron ring overhead, on the side they face, with nothing in the way.
func reachable(r: Room) -> Vector2:
	var best := Vector2.INF; var score := 1e9; var from := pos - Vector2(0, 30); var way := ax if ax != 0 else face
	for a in r.anchors:
		var to := a - from; var far := to.length()
		if far > THREAD or to.y > -14 or (a == ring and ring_wait > 0.0): continue
		var cost := far + to.y * 0.7 + (90.0 if to.x * way < -24 else 0.0)
		if cost >= score: continue
		var clear := true
		for i in range(1, int(far / 8)):
			var q := from + to * (i * 8.0 / far)
			if r.solid(floori(q.x / Room.T), floori(q.y / Room.T), false, int(elara)): clear = false; break
		if clear: best = a; score = cost
	return best

## Drawn to the ring, then thrown a little past it with the air jump and dash restored.
func _pull(dt: float, r: Room) -> void:
	var goal := ring + Vector2(0, 50); var to := goal - pos; var was := pos
	var stepv := to.limit_length(REEL * dt); vel = to.normalized() * REEL
	_move_x(stepv.x, r); _move_y(stepv.y, r); grounded = false
	if to.length() < 12 or pos.distance_to(was) < REEL * dt * 0.3 or stun > 0.0:
		reel = false; ring_wait = 0.55; air_jump = true; air_dash = true; coyote = 0.0
		if stun <= 0.0: vel = Vector2(ax * RUN[int(elara)], -300)
		events.append("fling")

func _rung(r: Room, y: float) -> bool:
	var cx := floori(pos.x / Room.T); var cy := floori(y / Room.T)
	return r.at(cx, cy) == "H" or (r.at(cx, cy) == "=" and cy < r.lines - 1 and r.at(cx, cy + 1) == "H")

## Ladders: Up takes hold, Down from the head of one climbs onto it, Jump lets go.
func _climb(dt: float, r: Room) -> bool:
	if not climb:
		if rooted or stun > 0.0 or dash > 0.0 or plunge or jump_press: return false
		if up and _rung(r, pos.y - 6) and vel.y > -200: pass
		elif down and grounded and _rung(r, pos.y + 24) and not _rung(r, pos.y - 6): pos.y += 8
		else: return false
		climb = true; grounded = false; coyote = 0.0
	if stun > 0.0 or dash > 0.0 or plunge: climb = false; return false
	air_jump = true; air_dash = true; vel = Vector2.ZERO
	if ax != 0: face = ax
	pos.x = move_toward(pos.x, (floorf(pos.x / Room.T) + 0.5) * Room.T, 120 * dt)
	if jump_press:
		climb = false; buffer = 0.0; vel = Vector2(ax * RUN[int(elara)], JUMP * (0.75 if not down else 0.0)); events.append("jump"); return false
	var dy := (int(down) - int(up)) * CLIMB * dt
	if dy == 0.0: return true
	var to := pos + Vector2(0, dy)
	if dy < 0.0 and not _rung(r, to.y - 2):       # over the top, onto the ledge there
		pos.y = roundf(pos.y / Room.T) * Room.T
		climb = false; grounded = true; return true
	if dy > 0.0 and (hits(r, to) or not _rung(r, to.y - 6)):
		climb = false; return false
	if dy < 0.0 and hits(r, to): return true
	pos = to
	return true

func _on_ledge(r: Room) -> bool:
	var cy := floori((pos.y + 1) / Room.T)
	for cx in range(floori((pos.x - HALF) / Room.T), floori((pos.x + HALF - 0.01) / Room.T) + 1):
		if r.solid(cx, cy, false, int(elara)): return false
	return true

func _move_x(dx: float, r: Room) -> void:
	if dx == 0.0: return
	var to := pos + Vector2(dx, 0)
	if not _blocked(r, to):
		pos = to
		if r.slope(floori(to.x / Room.T), floori((to.y + 1) / Room.T)) or r.slope(floori(to.x / Room.T), floori((to.y - 1) / Room.T)): return
		# walk down single steps instead of hopping off them
		if grounded and vel.y >= 0 and not _floor_at(r, pos.y) and _floor_at(r, pos.y + Room.T): pos.y += Room.T
		return
	if grounded and not hits(r, to - Vector2(0, Room.T)):
		pos = to - Vector2(0, Room.T)
		return
	var edge := (floorf((to.x + signf(dx) * HALF) / Room.T) + (0.0 if dx > 0 else 1.0)) * Room.T
	var stop := edge - signf(dx) * (HALF + 0.01)
	if (stop - pos.x) * dx >= 0.0: pos.x = stop
	vel.x = 0

func _floor_at(r: Room, y: float) -> bool:
	if absf(fposmod(y, Room.T)) > 0.01: return false
	var cy := roundi(y / Room.T)
	for cx in range(floori((pos.x - HALF) / Room.T), floori((pos.x + HALF - 0.01) / Room.T) + 1):
		if r.solid(cx, cy, false, int(elara)) or r.ledge(cx, cy, elara): return true
	return false

func _move_y(dy: float, r: Room) -> void:
	var was := grounded
	var x0 := floori((pos.x - HALF) / Room.T); var x1 := floori((pos.x + HALF - 0.01) / Room.T)
	grounded = false
	if dash > 0.0 and not was: return
	if dy >= 0.0:
		for cy in range(floori((pos.y - 12.5) / Room.T), floori((pos.y + dy + 12.5) / Room.T) + 1):
			var t := r.top(pos.x, cy)
			if t == INF: continue
			if t <= pos.y + dy + 0.01 and t >= pos.y - 12.5 or was and absf(t - pos.y) <= 12.5:
				pos.y = t; vel.y = 0; grounded = true; air_jump = true; air_dash = true
				if plunge: plunge = false; events.append("slam")
				elif not was: events.append("land")
				return
		if was:       # over the brow of a hill, where the slope meets the flat
			var cx := floori(pos.x / Room.T); var cy := floori((pos.y - 0.01) / Room.T); var y := cy * float(Room.T)
			if pos.y - y <= 12.5 and r.solid(cx, cy, false, int(elara)) and not r.solid(cx, cy - 1, false, int(elara)) and not hits(r, Vector2(pos.x, y)):
				pos.y = y; vel.y = 0; grounded = true; air_jump = true; air_dash = true; return
		var from := ceili(pos.y / Room.T - 0.001); var to := floori((pos.y + dy + 0.01) / Room.T)
		for cy in range(from, to + 1):
			for cx in range(x0, x1 + 1):
				if r.solid(cx, cy, ghostly(), int(elara)) or (drop <= 0.0 and r.ledge(cx, cy, elara)):
					if plunge and r.at(cx, cy) == "X":
						events.append("break"); Game.flags["broken:" + r.name] = true
						continue
					pos.y = cy * Room.T; vel.y = 0; grounded = true
					air_jump = true; air_dash = true
					if plunge: plunge = false; events.append("slam")
					elif not was: events.append("land")
					return
		pos.y += dy
	else:
		var head := pos.y - TALL
		var cy := floori((head + dy) / Room.T)
		for cx in range(x0, x1 + 1):
			if r.solid(cx, cy, false, int(elara)):
				for i in range(1, 7):       # a corner that only just catches the head lets them by
					for way in [-i, i]:
						var p := pos + Vector2(way, 0)
						if not hits(r, p) and not hits(r, p + Vector2(0, dy)): pos = p + Vector2(0, dy); return
				pos.y = (cy + 1) * Room.T + TALL; vel.y = 0
				return
		pos.y += dy
	if r.at(floori(pos.x / Room.T), floori((pos.y - 4) / Room.T)) in ["^", "m"]: events.append("spike")
