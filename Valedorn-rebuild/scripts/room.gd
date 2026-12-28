class_name Room
extends RefCounted
## One room: its tiles and the things placed in it. Rooms come from data/rooms.txt.

const T := 20
## Doors that lead across the map: where each opens, and where you stand when you come through.
const DOORS := {"Belfry": ["The Silent Nave", Vector2(110, 300)], "The Silent Nave": ["Belfry", Vector2(190, 260)],
	"Where Two Stand": ["Where Death Waits", Vector2(380, 280)], "What She Kept": ["Where Two Stand", Vector2(1780, 400)]}
const STAIRS := {"Where Death Waits": ["Where Two Stand", Vector2(150, 280)], "Where Two Stand": ["What She Kept", Vector2(140, 280)]}
## Where a door or a stair in this room leads, or nothing.
static func way(room: String, kind: String) -> Array: return (DOORS if kind == "door" else STAIRS).get(room, [])
## The cathedral opens once Pestilence, War and Famine have fallen.
static func unlocked() -> bool: return Game.flags.has("boss:doctor") and Game.flags.has("boss:general") and Game.flags.has("boss:famine")
var name := ""
var cell := Vector2i.ZERO      # position on the map, in screens
var span := Vector2i.ONE       # size, in screens
var theme := "chapel"
var bg := "nave"
var fog := 0.4
var rows: PackedStringArray = []
var things: Array = []
var cols := 0
var lines := 0
var anchors: Array[Vector2] = []   # iron rings the Red Thread can hold
var sealed := false            # boss doors
## In the Cradle the wall between the realms is gone, and they walk side by side.
func both() -> bool: return bg == "cradle"

func size() -> Vector2:
	return Vector2(cols * T, lines * T)

func at(cx: int, cy: int) -> String:
	return rows[clampi(cy, 0, lines - 1)][clampi(cx, 0, cols - 1)]

## The room above or below, so that ledges and floors on the border hold while you cross it.
func _beyond(cx: int, cy: int) -> Room:
	if (cy >= 0 and cy < lines) or cx < 0 or cx >= cols: return null
	return Game.by_cell.get(cell + Vector2i(cx / 32, floori(cy / 18.0)))

## Does this tile stop movement? `ghost` is a dash that passes through thorns.
## who: 0 for the living, 1 for the dead, -1 for everything else. Walls of light hold only one of them.
func solid(cx: int, cy: int, ghost := false, who := -1) -> bool:
	if cy >= 0 and cy < lines and cx > 0 and cx < cols - 1:      # plain air and plain stone, which is nearly always the answer
		var c: int = rows[cy].unicode_at(cx)
		if c == 46: return false
		if c == 35: return true
	var o := _beyond(cx, cy)
	if o: return o.solid(cx + (cell.x - o.cell.x) * 32, cy + (cell.y - o.cell.y) * 18, ghost, who)
	if sealed and (cx < 1 or cx >= cols - 1): return true
	match at(cx, cy):
		"#": return true
		"X": return not Game.flags.has("broken:" + name)
		"T": return not ghost
		"D": return not Game.flags.has("gate")
		"B": return not Game.flags.has("boss:general")
		"G": return not Game.flags.has("wick:" + name)
		"V": return who != 1        # gold: stops the living
		"U": return who != 0        # blue: stops the dead
	return false

## Gentle slopes, two tiles to a step: "ab" climbs to the right, "yz" falls to the right.
const RISE := {"a": [0.0, 10.0], "b": [10.0, 20.0], "y": [20.0, 10.0], "z": [10.0, 0.0]}
func slope(cx: int, cy: int) -> bool: return cx >= 0 and cx < cols and cy >= 0 and cy < lines and RISE.has(rows[cy][cx])
## The height of the ground at x within a slope tile, or INF where there is no slope.
func top(x: float, cy: int) -> float:
	var cx := floori(x / T)
	if not slope(cx, cy): return INF
	var h: Array = RISE[rows[cy][cx]]
	return (cy + 1) * T - lerpf(h[0], h[1], x / T - cx)
## Is this point inside the ground?
func deep(p: Vector2) -> bool:
	var cy := floori(p.y / T)
	return solid(floori(p.x / T), cy) or p.y >= top(p.x, cy)

## Ledges that can be landed on from above. Realm ledges hold only one of the lovers.
func ledge(cx: int, cy: int, elara: bool) -> bool:
	var o := _beyond(cx, cy)
	if o: return o.ledge(cx + (cell.x - o.cell.x) * 32, cy + (cell.y - o.cell.y) * 18, elara)
	if cy < 0 or cy >= lines: return false
	match at(cx, cy):
		"=": return true
		"c": return not elara
		"e": return elara
	return false

static func load_all() -> Array[Room]:
	var list: Array[Room] = []
	var r: Room
	for line in FileAccess.get_file_as_string("res://data/rooms.txt").split("\n"):
		line = line.strip_edges()
		if line == "" or line.begins_with("# "): continue
		if line.begins_with("@"):
			r = Room.new()
			var p := line.substr(1).split("|")
			r.name = p[0].strip_edges()
			var a := p[1].split(","); r.cell = Vector2i(int(a[0]), int(a[1]))
			a = p[2].split(","); r.span = Vector2i(int(a[0]), int(a[1]))
			r.theme = p[3].strip_edges(); r.bg = p[4].strip_edges(); r.fog = float(p[5])
			r.cols = r.span.x * 32; r.lines = r.span.y * 18
			list.append(r)
		elif line.begins_with("+"):
			var q := line.substr(2).split(" ", false, 3)
			r.things.append({kind = q[0], x = int(q[1]) * T + T / 2, y = int(q[2]) * T, note = q[3] if q.size() > 3 else ""})
			if q[0] == "anchor": r.anchors.append(Vector2(int(q[1]) * T + T / 2, int(q[2]) * T + T / 2))
		else:
			r.rows.append(line)
	return list
