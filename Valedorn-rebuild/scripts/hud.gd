extends Control
## Everything drawn on top: health, prompts, map, menus.

var main: Node
var font: FontFile
const PAPER := Color("e8dcc2")
const GOLD := Color("d9ad62")
const DIM := Color("8b8078")

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	font = load("res://fonts/CrimsonText-SemiBold.ttf").duplicate()
	font.antialiasing = TextServer.FONT_ANTIALIASING_NONE; font.hinting = TextServer.HINTING_NORMAL; font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED

func text(s: String, p: Vector2, size := 14, c := PAPER, mid := false) -> void:
	if mid: p.x -= font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x / 2
	p = p.round()
	for o in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]: draw_string(font, p + o, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(0.04, 0.02, 0.05, c.a))
	draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)

func wrap(s: String, width: int, size: int) -> PackedStringArray:
	var out := PackedStringArray(); var line := ""
	for w in s.split(" "):
		if font.get_string_size(line + " " + w, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x > width: out.append(line); line = w
		else: line = (line + " " + w).strip_edges()
	out.append(line)
	return out

func _draw() -> void:
	match main.mode:
		"title": _title(); return
		"map": _map(); return
	for n in main.numbers: text(str(n.n), n.p - main.cam_pos, 20 if n.big else 14, Color("ffd27a") if n.big else PAPER, true)
	_bars()
	if main.banner_time > 0 and main.mode == "play":
		var a := clampf(minf(main.banner_time, 1.0), 0, 1); text(main.room.name, Vector2(320, 74), 24, Color(PAPER, a), true); draw_rect(Rect2(270, 82, 100, 1), Color(GOLD, a))
	if main.toast_time > 0 and main.mode in ["play", "rest"]: text(main.toast, Vector2(320, 286), 14, Color(PAPER, clampf(main.toast_time, 0, 1)), true)
	if main.mode == "play" and not main.near.is_empty():
		var th: Dictionary = main.near; var p: Vector2 = Vector2(th.x, th.y - 74) - main.cam_pos
		if th.kind == "hint": text(th.note, Vector2(320, 312), 14, PAPER, true)
		else: text({shrine = "E   Pray and save", relic = "E   Take", vessel = "E   Take", urn = "E   Remember", lever = "E   Pull", door = "E   Approach"}[th.kind], p if th.kind != "shrine" else p - Vector2(0, 26), 14, GOLD, true)
	match main.mode:
		"relic":
			draw_rect(Rect2(0, 118, 640, 118), Color(0.03, 0.02, 0.05, 0.9)); draw_rect(Rect2(0, 118, 640, 1), GOLD); draw_rect(Rect2(0, 235, 640, 1), GOLD)
			main.icon(self, main.relic, Vector2(320, 142)); var r: Array = Game.RELICS[main.relic]
			text(r[0], Vector2(320, 186), 24, GOLD, true); text(r[1], Vector2(320, 214), 14, PAPER, true)
		"read":
			draw_rect(Rect2(110, 120, 420, 100), Color(0.03, 0.02, 0.05, 0.9)); draw_rect(Rect2(110, 120, 420, 100), GOLD, false, 1); var y := 158
			for l in wrap(main.words, 360, 18): text(l, Vector2(320, y), 18, PAPER, true); y += 24
		"end":
			draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.86)); text("The cathedral does not open.", Vector2(320, 150), 24, GOLD, true)
			text("War, Famine and Death still hold their seals. This is as far as the road goes for now.", Vector2(320, 184), 14, PAPER, true); text("Space   Return", Vector2(320, 224), 14, DIM, true)
		"dead": text("One remains.", Vector2(320, 170), 34, Color(0.75, 0.16, 0.18, clampf(main.mode_time - 0.4, 0, 1)), true)
		"pause": _pause()

func _bars() -> void:
	var h: Hero = main.hero; var c := Color("9ad4e6") if h.m.elara else GOLD
	draw_circle(Vector2(27, 27), 15, Color(0.05, 0.03, 0.07)); draw_arc(Vector2(27, 27), 15, 0, TAU, 24, c, 1)
	draw_arc(Vector2(23, 27), 6, 0, TAU, 16, GOLD if not h.m.elara else DIM, 2)
	if Game.has("ring"): draw_arc(Vector2(31, 27), 6, 0, TAU, 16, Color("9ad4e6") if h.m.elara else DIM, 2)
	for i in Game.max_hp:
		var r := Rect2(48 + i * 15, 16, 13, 9); draw_rect(r.grow(1), Color(0.05, 0.03, 0.07)); draw_rect(r, Color("a3202c") if i < Game.hp else Color("2a1c22"))
		if i < Game.hp: draw_rect(Rect2(r.position, Vector2(13, 2)), Color("dc5a52"))
	draw_rect(Rect2(47, 28, 92, 5), Color(0.05, 0.03, 0.07)); draw_rect(Rect2(48, 29, Game.mana * 0.9, 3), Color("4d8fb0"))
	for i in 2: draw_rect(Rect2(48 + i * 10, 37, 7, 9), Color(0.05, 0.03, 0.07)); draw_rect(Rect2(49 + i * 10, 38, 5, 7), Color("d8a24a") if i < Game.flasks else Color("2a2420"))
	text("Elara" if h.m.elara else "Caelen", Vector2(72, 47), 12, c)
	for f in main.foes:
		if f.kind == "doctor" and main.room.sealed:
			text(Foe.INFO.doctor.name, Vector2(320, 318), 16, PAPER, true); draw_rect(Rect2(169, 325, 302, 8), Color(0.05, 0.03, 0.07)); draw_rect(Rect2(170, 326, 300.0 * f.hp / 60.0, 6), Color("a3202c")); draw_rect(Rect2(170, 326, 300.0 * f.hp / 60.0, 1), Color("dc5a52"))

func _title() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.45))
	text("Valedorn", Vector2(320, 130), 64, PAPER, true); draw_rect(Rect2(250, 144, 140, 1), GOLD); text("Until One Remains", Vector2(320, 168), 20, GOLD, true)
	if main.has_save:
		text("Continue", Vector2(320, 236), 20, PAPER if main.choice == 0 else DIM, true); text("New vow", Vector2(320, 262), 20, PAPER if main.choice == 1 else DIM, true)
	else: text("Press Space", Vector2(320, 244), 20, Color(PAPER, 0.6 + 0.4 * sin(main.clock * 3)), true)

const TONES := {chapel = Color("7d4a5c"), sanctuary = Color("6a6470"), roots = Color("66683f"), cathedral = Color("4f6488")}
func _map() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.94)); text("Valedorn", Vector2(320, 34), 24, GOLD, true)
	var o := Vector2(42, 76); var k := Vector2(50, 38); var seen := 0
	for r in Game.rooms:
		var any := false
		for i in r.span.x:
			for j in r.span.y:
				if not Game.visited.has("%d,%d" % [r.cell.x + i, r.cell.y + j]): continue
				any = true; var q := Rect2(o + Vector2(r.cell + Vector2i(i, j)) * k, k)
				draw_rect(q, TONES[r.theme]); var line := Color("c9b596")
				if i == 0: _wall(r, q.position, Vector2(0, k.y), 0, j, true, line)
				if i == r.span.x - 1: _wall(r, q.position + Vector2(k.x - 1, 0), Vector2(0, k.y), r.cols - 1, j, true, line)
				if j == 0: _wall(r, q.position, Vector2(k.x, 0), 0, i, false, line)
				if j == r.span.y - 1: _wall(r, q.position + Vector2(0, k.y - 1), Vector2(k.x, 0), r.lines - 1, i, false, line)
		if any:
			seen += 1
			for th in r.things:
				if th.kind == "shrine" and Game.visited.has("%d,%d" % [r.cell.x + int(th.x / 640), r.cell.y + int(th.y / 360)]):
					var p := o + (Vector2(r.cell) + Vector2(th.x / 640.0, th.y / 360.0)) * k - Vector2(0, 14); draw_rect(Rect2(p + Vector2(-1, -4), Vector2(2, 9)), GOLD); draw_rect(Rect2(p + Vector2(-3, -2), Vector2(6, 2)), GOLD)
	var me: Vector2 = o + (Vector2(main.room.cell) + (main.hero.m.pos - Vector2(0, 23)) / Vector2(640, 360)) * k
	if fmod(main.clock, 0.6) < 0.4: draw_rect(Rect2(me.round() - Vector2(2, 2), Vector2(5, 5)), PAPER)
	text(main.room.name, Vector2(320, 322), 16, PAPER, true); text("%d of %d rooms" % [seen, Game.rooms.size()], Vector2(320, 342), 12, DIM, true)
	var y := 70
	for a in Game.RELICS:
		if Game.has(a): main.icon(self, a, Vector2(66, y)); text(Game.RELICS[a][0], Vector2(84, y + 5), 14); y += 27

## A wall on the map, with a gap where the room is open.
func _wall(r: Room, p: Vector2, along: Vector2, edge: int, part: int, upright: bool, c: Color) -> void:
	var n := 18 if upright else 32
	for i in n:
		var ch := r.at(edge, part * 18 + i) if upright else r.at(part * 32 + i, edge)
		if ch == "#": draw_rect(Rect2(p + along * i / n, (Vector2(1, along.y / n + 0.5) if upright else Vector2(along.x / n + 0.5, 1))), c)

func _pause() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.62)); text("Rest a moment", Vector2(150, 60), 24, GOLD)
	text("Lighting", Vector2(150, 92), 16, DIM)
	for i in Game.EFFECTS.size() + 1:
		var y := 114 + i * 20; var on: bool = main.choice == i
		text(Game.EFFECTS[i] if i < Game.EFFECTS.size() else "All of it", Vector2(150, y), 16, PAPER if on else DIM)
		if i < Game.EFFECTS.size(): text("On" if Game.fx[i] else "Off", Vector2(300, y), 16, GOLD if Game.fx[i] else DIM)
	var keys := [["A D", "Move"], ["Space", "Jump, hold for height"], ["S + Space", "Drop through a ledge"], ["J", "Strike, three in a row"], ["K", "Heavy strike"], ["L", "Parry, Caelen"], ["Shift", "Dodge, Elara"], ["U", "Cold fire, Elara"], ["Q", "Exchange"], ["E", "Use"], ["F", "Flask"], ["M", "Map"]]
	for i in keys.size(): text(keys[i][0], Vector2(390, 92 + i * 18), 14, GOLD); text(keys[i][1], Vector2(460, 92 + i * 18), 14)
	text("Up / Down choose     Space switch     Esc return", Vector2(320, 338), 14, DIM, true)
