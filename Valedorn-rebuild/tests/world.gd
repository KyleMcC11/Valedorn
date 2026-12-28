extends Node
## Explores the whole map with the real movement code, one ability at a time, and checks
## that each gate holds, that everything can be reached, and that you can always get back.
## Run: godot --headless res://tests/world.tscn
const DT := 1.0 / 60.0
var fails := 0

func check(ok: bool, what: String) -> void:
	print(("  ok    " if ok else "  FAIL  ") + what)
	if not ok: fails += 1

func _ready() -> void:
	Game.save_path = "user://test_world.json"
	print("Doorways")
	for r in Game.rooms:
		if r.rows.size() != r.lines: check(false, "%s has %d rows, wants %d" % [r.name, r.rows.size(), r.lines])
		for y in r.rows.size():
			if r.rows[y].length() != r.cols: check(false, "%s line %d has %d letters" % [r.name, y, r.rows[y].length()])
		for y in r.lines:
			for e in [[0, -1], [r.cols - 1, r.cols]]: _edge(r, e[0], y, e[1], y)
		for x in r.cols:
			for e in [[0, -1], [r.lines - 1, r.lines]]: _edge(r, x, e[0], x, e[1])
	if fails == 0: check(true, "every opening lines up with the next room")

	var part := OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "all"   # "explore" or "back" runs half, a number one stage
	var stages := [
		["with nothing", [], ["ring"], ["plunge", "mist", "breath"]],
		["with the Second Ring", ["ring"], ["plunge"], ["mist", "breath"]],
		["with Iron Plunge", ["ring", "plunge"], ["mist", "gate"], ["breath"]],
		["with Mist Step", ["ring", "plunge", "mist"], ["breath"], ["thread"]],
		["with Second Breath", ["ring", "plunge", "mist", "breath"], ["thread"], ["general"]],
		["with the Red Thread", ["ring", "plunge", "mist", "breath", "thread"], ["general", "grip"], []],
		["with the Iron Grip", ["ring", "plunge", "mist", "breath", "thread", "grip"], ["famine"], []]]
	for s in (stages if part in ["all", "explore"] else (stages.slice(int(part), int(part) + 1) if part.is_valid_int() else [])):
		print("Exploring ", s[0])
		Game.fresh()
		for a in s[1]: Game.abilities[a] = true
		if s[0] == "with the Iron Grip": Game.flags["boss:doctor"] = true; Game.flags["boss:famine"] = true; Game.flags["boss:death"] = true   # with the General, they open the cathedral
		var got := explore(Game.find("First Vow"), Vector2(430, 300))
		for w in s[2]: check(got.things.has(w), "can reach " + w)
		for w in s[3]: check(not got.things.has(w), w + " is still out of reach")
		print("        rooms: ", ", ".join(got.rooms.keys()))
		if s[0] == "with the Iron Grip":
			check(got.rooms.size() == Game.rooms.size(), "all %d rooms can be entered" % Game.rooms.size())
			for r in Game.rooms:
				for t in r.things:
					if t.kind in ["vessel", "urn", "shrine", "lever", "relic", "door", "stair"]: check(got.seen.has("%s:%s" % [r.name, t.kind]), "%s in %s" % [t.kind, r.name])
	# nowhere to get stuck: from each relic, with what you hold there, the first shrine is reachable
	if part in ["all", "wicks"]:
		print("Candles")
		Game.fresh(); for a in Game.RELICS: Game.abilities[a] = true
		for r in Game.rooms:
			var w: Array = r.things.filter(func(t): return t.kind == "wick")
			if w.size() == 2:
				var best := INF
				for o in [[w[0], w[1]], [w[1], w[0]]]:
					var burns := float(o[0].note.get_slice(" ", 1)); var need := least(r, o[0], o[1]) / 60.0 + 0.8; best = minf(best, need / burns); print("        %s, %s first: %.1f s of the %.0f it burns" % [r.name, o[0].note.get_slice(" ", 0), need, burns])
				check(best < 0.7, "both candles in %s can burn at once, with time to spare" % r.name)
	if part == "all" or part.begins_with("side"):
		print("Out of the side rooms")
		for q in [["The Seed Vault", 100, 300], ["The Dry Canal", 1200, 300], ["Choir of the Unsung", 460, 660], ["Choir of the Unsung", 560, 160], ["The Last Bed", 560, 300], ["The Empty Nursery", 1200, 280], ["The Red Loom", 1220, 280]]:
			if part.length() == 5 and part.ends_with(str(1)) != (q[0] in ["Choir of the Unsung", "The Red Loom"]): continue      # side0 and side1: half each
			Game.fresh(); for a in Game.RELICS: Game.abilities[a] = true
			for b in ["doctor", "general", "famine", "death"]: Game.flags["boss:" + b] = true
			Game.flags["wick:" + q[0]] = true; Game.flags["broken:The Named Dead"] = true; check(explore(Game.find(q[0]), Vector2(q[1], q[2]), "any").seen.keys().any(func(k): return k.ends_with(":shrine")), "from %s at %d back to a shrine" % [q[0], q[1]])
	if part in ["explore", "wicks", "side"] or part.begins_with("side") or part.is_valid_int(): _done(); return
	var share := int(part.substr(4)) if part.length() == 5 and part.begins_with("back") else -1      # back0 to back3: a quarter of them each
	var turn := -1
	print("Ways back")
	for s in [["Burial Vault", 530, 300, ["ring"]], ["Smithy", 550, 300, ["ring", "plunge"]], ["Floodgate", 1170, 300, ["ring", "plunge", "mist"]],
			["Plague Doctor", 450, 260, ["ring", "plunge", "mist", "breath"]], ["Belfry", 400, 260, ["ring", "plunge", "mist", "breath"]], ["Broken Bridge", 540, 260, ["ring"]],
			["Siege Lift", 130, 980, ["ring", "plunge", "mist", "breath", "thread"]], ["Headless General", 450, 260, ["ring", "plunge", "mist", "breath", "thread"]],
			["Broken Mill", 90, 660, ["ring", "plunge", "mist", "breath", "thread", "grip"]], ["The Empty Table", 460, 300, ["ring", "plunge", "mist", "breath", "thread", "grip"]], ["The Silent Nave", 1780, 640, ["ring", "plunge", "mist", "breath", "thread", "grip"]], ["Where Death Waits", 200, 280, ["ring", "plunge", "mist", "breath", "thread", "grip"]], ["The Cradle", 200, 280, ["ring", "plunge", "mist", "breath", "thread", "grip"]]]:
		turn += 1
		if share >= 0 and turn % 4 != share: continue
		Game.fresh()
		for a in s[3]: Game.abilities[a] = true
		if s[0] in ["Broken Mill", "The Empty Table"]: Game.flags["boss:general"] = true   # the gate to the fields is open by then
		if s[0] in ["Where Death Waits", "The Cradle"]: Game.flags["broken:The Named Dead"] = true   # the only way down was through its floor
		if s[0] in ["The Silent Nave", "Where Death Waits", "The Cradle"]: for b in ["doctor", "general", "famine"]: Game.flags["boss:" + b] = true
		var got := explore(Game.find(s[0]), Vector2(s[1], s[2]), "First Vow:shrine")
		check(got.seen.has("First Vow:shrine"), "from %s back to First Vow" % s[0])
	if share > 0: _done(); return
	print("The vault shaft")
	Game.fresh(); Game.abilities["ring"] = true
	var shut := Game.find("Burial Vault"); var kept := shut.rows.duplicate()
	for y in range(11, 15): shut.rows[y] = "#" + shut.rows[y].substr(1)
	check(explore(shut, Vector2(530, 300)).rooms.has("West Walk"), "exchanging between ledges climbs out to the bridge"); shut.rows = kept
	_done()

func _done() -> void:
	print("\nWORLD: ", "all passed" if fails == 0 else "%d FAILED" % fails)
	get_tree().quit(fails)

func _edge(r: Room, x: int, y: int, ox: int, oy: int) -> void:
	if r.at(x, y) in ["#"]: return
	var gx := r.cell.x * 32 + ox; var gy := r.cell.y * 18 + oy
	var n: Room = Game.by_cell.get(Vector2i(floori(gx / 32.0), floori(gy / 18.0)))
	if n == null:
		if oy >= 0: check(false, "%s opens onto nothing at %d,%d" % [r.name, x, y])
	elif n.at(gx - n.cell.x * 32, gy - n.cell.y * 18) == "#" and oy == y:
		check(false, "%s %d,%d meets a wall in %s" % [r.name, x, y, n.name])

## Breadth-first search over standing places. Each place tries a set of runs, jumps, swaps and dashes.
func explore(room: Room, at: Vector2, until := "") -> Dictionary:
	var got := {things = {}, seen = {}, rooms = {}}
	var m := Motor.new(); m.pos = at; m.air_jump = true; m.air_dash = true
	var queue := [[m, room]]; var been := {_key(m, room): true}; var stood := {room.name: [queue[0]]}
	var moves := _moves(); var known := Game.flags.duplicate()
	while not queue.is_empty():
		var q: Array = queue.pop_front() if until == "any" else queue.pop_back()      # the nearest shrine: look close by first
		_touch(q[0], q[1], got)
		if Room.unlocked():
			for th in q[1].things:
				if th.kind in ["door", "stair"] and not Room.way(q[1].name, th.kind).is_empty() and absf(th.x - q[0].pos.x) < 26 and absf(th.y - q[0].pos.y) < 30:
					var w: Motor = q[0].copy(); var to: Array = Room.way(q[1].name, th.kind); w.pos = to[1]; var beyond: Room = Game.find(to[0]); got.rooms[beyond.name] = true; _reach(w, beyond, been, queue, stood)
		if until != "" and (got.seen.has(until) or (until == "any" and got.seen.keys().any(func(k): return k.ends_with(":shrine")))): return got
		for mv in moves:
			for res in _play(q[0], q[1], mv, got): _reach(res[0], res[1], been, queue, stood)
		if Game.flags.size() > known.size():      # something opened: try again from every place already stood on that it could matter to
			var near := {}
			for k in Game.flags:
				if not known.has(k): _nearby(k, near)
			known = Game.flags.duplicate()
			for k in near: queue.append_array(stood.get(k, []))
	return got

func _reach(m: Motor, r: Room, been: Dictionary, queue: Array, stood: Dictionary) -> void:
	var k := _key(m, r)
	if been.has(k): return
	been[k] = true; queue.append([m, r])
	if not stood.has(r.name): stood[r.name] = []
	stood[r.name].append([m, r])

## The rooms a flag can change, and the rooms beside them.
func _nearby(flag: String, near: Dictionary) -> void:
	for r in Game.rooms:
		if flag.contains(":") and flag.get_slice(":", 0) in ["wick", "broken"]:
			if r.name != flag.get_slice(":", 1): continue
		elif not r.things.any(func(t): return t.kind in ["door", "stair"]) and not "".join(r.rows).contains("D") and not "".join(r.rows).contains("B") and not "".join(r.rows).contains("T") and not "".join(r.rows).contains("X"): continue
		near[r.name] = true
		var box := Rect2i(r.cell, Vector2i(r.cols / 32, r.lines / 18)).grow(1)
		for o in Game.rooms:
			if box.intersects(Rect2i(o.cell, Vector2i(o.cols / 32, o.lines / 18))): near[o.name] = true

## The fewest frames from one candle to the other, exchanging on the way. INF if it cannot be done.
func least(r: Room, a: Dictionary, b: Dictionary) -> float:
	var m := Motor.new(); m.pos = Vector2(a.x, a.y); m.elara = a.note.begins_with("dead"); m.air_jump = true; m.air_dash = true
	for f in 20: m.step(DT, r)
	var been := {}; var line := {0: [m]}; var at := 0; var moves := _moves(); var got := {things = {}, seen = {}, rooms = {}}
	while not line.is_empty() and at < 1500:
		for q in line.get(at, []):
			var k := _key(q, r)
			if been.has(k): continue
			been[k] = true
			if q.elara == b.note.begins_with("dead") and absf(q.pos.x - b.x) < 30 and absf(q.pos.y - b.y) < 30: return at
			for mv in moves:
				for res in _play(q, r, mv, got):
					if res[1] != r or been.has(_key(res[0], r)): continue
					var t: int = at + res[2] + 1
					if not line.has(t): line[t] = []
					line[t].append(res[0])
		line.erase(at); at += 1
	return INF

func _key(m: Motor, r: Room) -> String:
	return "%s %d %d %d" % [r.name, floori(m.pos.x / 20), roundi(m.pos.y / 20), int(m.elara)]

func _touch(m: Motor, r: Room, got: Dictionary) -> void:
	got.rooms[r.name] = true
	for t in r.things:
		if absf(t.x - m.pos.x) < 26 and absf(t.y - m.pos.y) < 30:
			got.seen["%s:%s" % [r.name, t.kind]] = true
			if t.kind == "relic": got.things[t.note] = true
			if t.kind == "wick" and t.note.begins_with("dead") == m.elara:
				got.seen["%s:wick:%d:%d" % [r.name, t.x, t.y]] = true
				if r.things.all(func(q): return q.kind != "wick" or got.seen.has("%s:wick:%d:%d" % [r.name, q.x, q.y])): Game.flags["wick:" + r.name] = true
			if t.kind == "doctor": got.things["breath"] = true
			if t.kind == "famine": got.things["famine"] = true
			if t.kind == "general": got.things["general"] = true; Game.flags["boss:general"] = true
			if t.kind == "lever": got.things["gate"] = true; Game.flags["gate"] = true

func _moves() -> Array:
	# [direction, jump, frame to swap, frame to jump again, frame to dash, plunge frame, drop]
	var l := []
	for d in [-1, 1]: l.append([d, false, -1, -1, -1, -1, false])
	l.append([0, false, -1, -1, -1, -1, true])
	for d in [-1, 0, 1]:
		for s in ([-1, 4, 22] if Game.has("ring") else [-1]):
			for j in ([-1, 24] if Game.has("breath") else [-1]):
				for h in ([-1, 20] if Game.has("mist") else [-1]): l.append([d, true, s, j, h, -1, false])
		if Game.has("breath") and Game.has("ring"): l.append([d, true, 40, 24, -1, -1, false])
		if Game.has("thread"):
			for w in [[2], [14], [14, 44], [14, 60]]:
				for j in [-1, 34, 52]: l.append([d, true, -1, j, -1, -1, false, w])
	if Game.has("ring"):
		l.append([0, false, 0, -1, -1, -1, false])
		for d in [-1, 1]: l.append([d, false, -1, -1, 2, -1, false])
	if Game.has("grip"):
		for d in [-1, 1]: l.append([d, true, -1, 26, -1, -1, false, [], true])
	if Game.has("plunge"): l.append([0, true, -1, -1, -1, 18, false])
	return l

func _play(m0: Motor, r0: Room, mv: Array, got: Dictionary) -> Array:
	var m := m0.copy(); var r := r0; var out := []
	var climbs := mv.size() > 8; var way: int = mv[0]
	for f in (420 if climbs else 170):
		m.ax = way; m.jump_press = (f == 0 and (mv[1] or mv[6])) or f == mv[3]; m.jump_hold = true
		m.down = mv[6] and f == 0; m.swap_press = f == mv[2]; m.dash_press = f == mv[4]; m.plunge_press = f == mv[5]; m.thread_press = mv.size() > 7 and f in mv[7]
		if climbs and m.wall != 0 and m.vel.y > -20: m.jump_press = true; way = -m.wall   # from wall to wall
		m.step(DT, r)
		if "spike" in m.events: return out
		var n: Room = Game.cross(m, r)
		if n != r: r = n; got.rooms[r.name] = true
		if m.pos.y > r.size().y + 60 or absf(m.pos.x - r.size().x / 2) > r.size().x: got.seen["fell out of " + r.name] = true; return out
		if m.grounded and f > 2 and m.dash <= 0:
			out.append([m.copy(), r, f])
			if mv[1] or f > 14: return out
	return out
