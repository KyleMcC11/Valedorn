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
	if part == "explore" or part.is_valid_int(): _done(); return
	print("Ways back")
	for s in [["Burial Vault", 530, 300, ["ring"]], ["Smithy", 550, 300, ["ring", "plunge"]], ["Floodgate", 1170, 300, ["ring", "plunge", "mist"]],
			["Plague Doctor", 450, 260, ["ring", "plunge", "mist", "breath"]], ["Belfry", 400, 260, ["ring", "plunge", "mist", "breath"]], ["Broken Bridge", 540, 260, ["ring"]],
			["Siege Lift", 130, 980, ["ring", "plunge", "mist", "breath", "thread"]], ["Headless General", 450, 260, ["ring", "plunge", "mist", "breath", "thread"]],
			["Broken Mill", 90, 660, ["ring", "plunge", "mist", "breath", "thread", "grip"]], ["The Empty Table", 460, 300, ["ring", "plunge", "mist", "breath", "thread", "grip"]], ["The Silent Nave", 1780, 640, ["ring", "plunge", "mist", "breath", "thread", "grip"]], ["Where Death Waits", 200, 280, ["ring", "plunge", "mist", "breath", "thread", "grip"]], ["Where Two Stand", 1700, 400, ["ring", "plunge", "mist", "breath", "thread", "grip"]]]:
		Game.fresh()
		for a in s[3]: Game.abilities[a] = true
		if s[0] in ["Broken Mill", "The Empty Table"]: Game.flags["boss:general"] = true   # the gate to the fields is open by then
		if s[0] in ["Where Death Waits", "Where Two Stand"]: Game.flags["broken:The Named Dead"] = true   # the only way down was through its floor
		if s[0] in ["The Silent Nave", "Where Death Waits", "Where Two Stand"]: for b in ["doctor", "general", "famine"]: Game.flags["boss:" + b] = true
		var got := explore(Game.find(s[0]), Vector2(s[1], s[2]), "First Vow:shrine")
		check(got.seen.has("First Vow:shrine"), "from %s back to First Vow" % s[0])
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
	var again := true
	while again:
		again = false
		var before := Game.flags.size()
		var m := Motor.new(); m.pos = at; m.air_jump = true; m.air_dash = true
		var queue := [[m, room]]; var been := {_key(m, room): true}
		var moves := _moves()
		while not queue.is_empty():
			var q: Array = queue.pop_back()
			_touch(q[0], q[1], got)
			if Room.DOORS.has(q[1].name) and Room.unlocked():
				for th in q[1].things:
					if (th.kind == "door" or (th.kind == "stair" and q[1].name == "Where Death Waits")) and absf(th.x - q[0].pos.x) < 26 and absf(th.y - q[0].pos.y) < 30:
						var w: Motor = q[0].copy(); var to: Array = Room.DOORS[q[1].name]; w.pos = to[1]; var beyond: Room = Game.find(to[0]); got.rooms[beyond.name] = true
						if not been.has(_key(w, beyond)): been[_key(w, beyond)] = true; queue.append([w, beyond])
			if until != "" and got.seen.has(until): return got
			for mv in moves:
				for res in _play(q[0], q[1], mv, got):
					var k := _key(res[0], res[1])
					if not been.has(k): been[k] = true; queue.append(res)
		if Game.flags.size() > before: again = true
	return got

func _key(m: Motor, r: Room) -> String:
	return "%s %d %d %d" % [r.name, floori(m.pos.x / 20), roundi(m.pos.y / 20), int(m.elara)]

func _touch(m: Motor, r: Room, got: Dictionary) -> void:
	got.rooms[r.name] = true
	for t in r.things:
		if absf(t.x - m.pos.x) < 26 and absf(t.y - m.pos.y) < 30:
			got.seen["%s:%s" % [r.name, t.kind]] = true
			if t.kind == "relic": got.things[t.note] = true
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
			out.append([m.copy(), r])
			if mv[1] or f > 14: return out
	return out
