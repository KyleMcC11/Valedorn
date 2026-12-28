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

func fold(s: String, width: int, size: int) -> PackedStringArray:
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
		"vows": _vows(); return
		"tale": _tale(); return
		"fin": _fin(); return
	for n in main.numbers: text(str(n.n), n.p - main.cam_pos, 20 if n.big else 14, Color("ffd27a") if n.big else PAPER, true)
	if main.mode != "finish": _bars()
	if main.banner_time > 0 and main.mode == "play":
		var a := clampf(minf(main.banner_time, 1.0), 0, 1); text(main.room.name, Vector2(320, 74), 24, Color(PAPER, a), true); draw_rect(Rect2(270, 82, 100, 1), Color(GOLD, a))
	if main.toast_time > 0 and main.mode in ["play", "rest"]: text(main.toast, Vector2(320, 286), 14, Color(PAPER, clampf(main.toast_time, 0, 1)), true)
	if main.mode == "finish":
		var k: float = clampf(minf(main.mode_time * 6, (1.7 - main.hero.age) * 6), 0, 1); draw_rect(Rect2(0, 0, 640, 34 * k), Color.BLACK); draw_rect(Rect2(0, 360 - 34 * k, 640, 34 * k), Color.BLACK)
	if main.mode == "play" and main._open_foe() != null:
		var f: Foe = main._open_foe(); text("K   Finish", f.pos - main.cam_pos + Vector2(0, -66), 14, Color("e0483c"), true)
	elif main.mode == "play" and not main.near.is_empty():
		var th: Dictionary = main.near; var p: Vector2 = Vector2(th.x, th.y - 74) - main.cam_pos
		if th.kind == "hint": text(th.note, Vector2(320, 312), 14, PAPER, true)
		else: text({shrine = "E   Pray and save", relic = "E   Take", vessel = "E   Take", urn = "E   Remember", lever = "E   Pull", door = "E   Enter" if Room.unlocked() else "E   Approach", stair = {"Where Death Waits": "E   Step through the seal", "Where Two Stand": "E   Go down to her"}.get(main.room.name, "E   Stand before the cradle"), talk = "E   Speak"}[th.kind], p if th.kind != "shrine" else p - Vector2(0, 26), 14, GOLD, true)
	match main.mode:
		"relic":
			draw_rect(Rect2(0, 118, 640, 118), Color(0.03, 0.02, 0.05, 0.9)); draw_rect(Rect2(0, 118, 640, 1), GOLD); draw_rect(Rect2(0, 235, 640, 1), GOLD)
			main.icon(self, main.relic, Vector2(320, 142)); var r: Array = Game.RELICS[main.relic]
			text(r[0], Vector2(320, 186), 24, GOLD, true); text(r[1], Vector2(320, 214), 14, PAPER, true)
		"read":
			draw_rect(Rect2(110, 120, 420, 100), Color(0.03, 0.02, 0.05, 0.9)); draw_rect(Rect2(110, 120, 420, 100), GOLD, false, 1); var y := 158
			for l in fold(main.words, 360, 18): text(l, Vector2(320, y), 18, PAPER, true); y += 24
		"end":
			draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.86)); text("The cathedral does not open.", Vector2(320, 150), 24, GOLD, true)
			var held := PackedStringArray(); for q in [["doctor", "Pestilence"], ["general", "War"], ["famine", "Famine"]]: if not Game.flags.has("boss:" + q[0]): held.append(q[1])
			text(("Only Death still holds a seal." if held.is_empty() else "%s and Death still hold their seals." % ", ".join(held)), Vector2(320, 184), 14, PAPER, true); text("Space   Return", Vector2(320, 224), 14, DIM, true)
		"dead": text("One remains.", Vector2(320, 170), 34, Color(0.75, 0.16, 0.18, clampf(main.mode_time - 0.4, 0, 1)), true)
		"pause": _pause()
		"choose": _choose()
		"talk": _talk()

## A picture of what happened, and one line about it.
var held := {}        # pictures in use; one that nobody holds is gone before it is drawn
func _pic(n: String) -> Texture2D:
	if not held.has(n): held[n] = load("res://art/%s.png" % n)
	return held[n]

func _tale() -> void:
	var p: Array = main.tale[main.leaf]; var a := clampf(main.mode_time * 1.6, 0, 1); var pic: Texture2D = _pic("bg_%s_%s" % [p[0], "dead" if p[1] else "living"])
	draw_rect(Rect2(0, 0, 640, 360), Color.BLACK)
	var view := Vector2(320, 130); var room := pic.get_size() - view; var at: Vector2 = (room * p[2] + Vector2(main.mode_time * 3.0, 0)).clamp(Vector2.ZERO, room); draw_texture_rect_region(pic, Rect2(0, 18, 640, 260), Rect2(at.round(), view), Color(a, a, a))
	for i in 8: draw_rect(Rect2(0, 278 - (i + 1) * 7, 640, 7), Color(0.02, 0.01, 0.03, 0.62 - i * 0.075)); draw_rect(Rect2(0, 18 + i * 6, 640, 6), Color(0.02, 0.01, 0.03, 0.5 - i * 0.06))
	draw_rect(Rect2(0, 262, 640, 16), Color("08060a"))
	for i in 40: var h := 2 + (i * 37 % 11); draw_rect(Rect2(i * 16 + i * 7 % 9, 264 - h, 10, h), Color("08060a"))
	for f in p[3]:
		var w := 176.0; var h := 112.0; var foot := Vector2(80, 94); var sheet: Texture2D = _pic(f[0])
		if Foe.PARTED.has(f[0]): var d: Dictionary = Foe.PARTED[f[0]].data; w = d.w; h = d.h; foot = Vector2(d.foot[0], d.foot[1])
		elif f[0] == "vaelith": w = sheet.get_width(); h = sheet.get_height(); foot = Vector2(w / 2.0, h - 2); if fmod(main.clock, 3.0) < 1.5: foot.y += 1
		var cols := int(sheet.get_width() / w); var s := Vector2(-2 if f[3] else 2, 2); draw_set_transform(Vector2(f[2] * 2, 264), 0, s)
		draw_texture_rect_region(sheet, Rect2(-foot, Vector2(w, h)), Rect2(int(f[1]) % cols * w, int(f[1]) / cols * h, w, h), Color(f[4].r * a, f[4].g * a, f[4].b * a, a))
	draw_set_transform(Vector2.ZERO)
	draw_rect(Rect2(0, 277, 640, 1), Color(GOLD, 0.6 * a)); draw_rect(Rect2(0, 17, 640, 1), Color(GOLD, 0.6 * a)); var y := 304
	for l in fold(p[4], 540, 16): text(l, Vector2(320, y), 16, Color(PAPER, clampf(main.mode_time * 1.6 - 0.5, 0, 1)), true); y += 20
	text("Space     Esc skips", Vector2(556, 12), 12, Color(DIM, a))

## One life, and two of them. The fourth way is only open to those who kept every memory.
func _choose() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.84)); text("One life lies in the cradle. It was always one.", Vector2(320, 62), 20, GOLD, true); draw_rect(Rect2(220, 74, 200, 1), Color(GOLD, 0.6)); var y := 112; var i := 0
	for e in Story.ENDINGS:
		if i == 3 and not Game.remembers():
			var m := Game.memories(); text("There may be another way. The dead would know.   %d of %d memories kept" % [m.x, m.y], Vector2(320, y + 4), 13, DIM, true); break
		var on: bool = main.choice == i; text(e[0], Vector2(320, y), 20, PAPER if on else DIM, true); text(e[1], Vector2(320, y + 17), 13, Color(PAPER if on else DIM, 0.9 if on else 0.6), true)
		if on: var w := font.get_string_size(e[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x / 2; for s in [-1, 1]: draw_rect(Rect2(320 + s * (w + 14) - 2, y - 8, 5, 5), GOLD)
		if Game.flags.has("ending:%d" % (i + 1)): text("seen", Vector2(548, y), 12, DIM)
		y += 50; i += 1
	text("Space   Choose          Esc   Not yet", Vector2(320, 336), 13, DIM, true)

func _fin() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color.BLACK); var a := clampf(main.mode_time * 0.8, 0, 1); var e: Array = Story.ENDINGS[maxi(0, main.closing - 1)]
	text(e[0], Vector2(320, 150), 34, Color(GOLD, a), true); draw_rect(Rect2(250, 164, 140, 1), Color(GOLD, a)); text(e[2], Vector2(320, 190), 16, Color(PAPER, clampf(main.mode_time - 0.8, 0, 1)), true)
	text("Valedorn: Until One Remains", Vector2(320, 268), 14, Color(DIM, clampf(main.mode_time - 1.8, 0, 1)), true)
	if main.mode_time > 2.4: text("Space", Vector2(320, 300), 13, Color(DIM, 0.6 + 0.4 * sin(main.clock * 3)), true)

func _talk() -> void:
	if main.leaf >= main.speech.size(): return
	var s: Array = main.speech[main.leaf]; var tone := Color("9ad4e6") if s[0] == "Elara" else GOLD
	draw_rect(Rect2(90, 268, 460, 78), Color(0.03, 0.02, 0.05, 0.92)); draw_rect(Rect2(90, 268, 460, 78), Color(GOLD, 0.7), false, 1); draw_rect(Rect2(94, 272, 452, 70), Color(GOLD, 0.25), false, 1)
	text(s[0], Vector2(110, 290), 16, tone); var shown: String = s[1].substr(0, int(main.mode_time * 60)); var y := 309
	for l in fold(s[1], 420, 15):
		text(shown.substr(0, l.length()), Vector2(110, y), 15); shown = shown.substr(l.length() + 1); y += 17
	if fmod(main.clock, 0.8) < 0.5: draw_rect(Rect2(534, 332, 5, 5), GOLD)

const FRAME := preload("res://art/hud_frame.png")
const FLASK := preload("res://art/hud_flask.png")
var shown := 1.0      # the pale part of the bar that drains after a hit
func _bars() -> void:
	var h: Hero = main.hero; var o := Vector2(8, 6); draw_texture(FRAME, o)
	var full := float(Game.hp) / Game.max_hp; shown = maxf(full, shown - 0.006)
	draw_rect(Rect2(o + Vector2(42, 13), Vector2(115 * shown, 5)), Color("d9b48a")); draw_rect(Rect2(o + Vector2(42, 13), Vector2(115 * full, 5)), Color("a51f2b")); draw_rect(Rect2(o + Vector2(42, 13), Vector2(115 * full, 1)), Color("e2574c")); draw_rect(Rect2(o + Vector2(42, 17), Vector2(115 * full, 1)), Color("6f121c"))
	for i in range(1, Game.max_hp): draw_rect(Rect2(o + Vector2(42 + roundf(115.0 * i / Game.max_hp), 13), Vector2(1, 5)), Color(0.04, 0.02, 0.04, 0.6))
	draw_rect(Rect2(o + Vector2(42, 26), Vector2(roundf(85 * Game.mana / 100.0), 2)), Color("5fa9c4")); draw_rect(Rect2(o + Vector2(42, 26), Vector2(roundf(85 * Game.mana / 100.0), 1)), Color("a9dbe6"))
	for i in Game.max_flasks: draw_texture_rect_region(FLASK, Rect2(o + Vector2(52 + i * 13, 32), Vector2(11, 16)), Rect2(0 if i < Game.flasks else 11, 0, 11, 16))
	# the ring of whoever walks is lit
	for e in [false, true]:
		if e and not Game.has("ring"): continue
		var c := o + Vector2(28 if e else 20, 23); var tone := (Color("9ad4e6") if e else Color("e8c367")) if h.m.elara == e else Color("5c4a42")
		for i in 28: draw_rect(Rect2((c + Vector2.from_angle(i / 28.0 * TAU) * 7).round(), Vector2(2, 2)), tone)
	for f in main.foes:
		if f.boss and main.room.sealed:
			text(Foe.INFO[f.kind].name, Vector2(320, 318), 16, PAPER, true); draw_rect(Rect2(169, 325, 302, 8), Color(0.05, 0.03, 0.07)); draw_rect(Rect2(170, 326, 300.0 * f.hp / Foe.INFO[f.kind].hp, 6), Color("a3202c")); draw_rect(Rect2(170, 326, 300.0 * f.hp / Foe.INFO[f.kind].hp, 1), Color("dc5a52"))

func _title() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.45))
	text("Valedorn", Vector2(320, 130), 64, PAPER, true); draw_rect(Rect2(250, 144, 140, 1), GOLD); text("Until One Remains", Vector2(320, 168), 20, GOLD, true)
	if main.has_save:
		text("Continue", Vector2(320, 202), 20, PAPER if main.choice == 0 else DIM, true); text("New vow", Vector2(320, 224), 20, PAPER if main.choice == 1 else DIM, true)
	else: text("Press Space", Vector2(320, 208), 20, Color(PAPER, 0.6 + 0.4 * sin(main.clock * 3)), true)

const TONES := {chapel = Color("7d4a5c"), sanctuary = Color("6a6470"), roots = Color("66683f"), cathedral = Color("4f6488"), iron = Color("8a3a2c"), wheat = Color("9a7a34")}
func _map() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.94)); text("Valedorn", Vector2(320, 34), 24, GOLD, true)
	var o := Vector2(42, 50); var k := Vector2(48, 27); var seen := 0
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
	text(main.room.name, Vector2(320, 338), 16, PAPER, true); text("%d of %d rooms" % [seen, Game.rooms.size()], Vector2(320, 353), 12, DIM, true)
	var i := 0
	for a in Game.RELICS:
		if Game.has(a): var p := Vector2(470, 62 + i * 24); main.icon(self, a, p); text(Game.RELICS[a][0], p + Vector2(20, 5), 12); i += 1

## A wall on the map, with a gap where the room is open.
func _wall(r: Room, p: Vector2, along: Vector2, edge: int, part: int, upright: bool, c: Color) -> void:
	var n := 18 if upright else 32
	for i in n:
		var ch := r.at(edge, part * 18 + i) if upright else r.at(part * 32 + i, edge)
		if ch == "#": draw_rect(Rect2(p + along * i / n, (Vector2(1, along.y / n + 0.5) if upright else Vector2(along.x / n + 0.5, 1))), c)

func _vows() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.93)); text("The Two Vows", Vector2(320, 34), 24, GOLD, true)
	var n: int = Game.points(); text("%d %s to give" % [n, "point" if n == 1 else "points"], Vector2(320, 54), 14, PAPER, true)
	var ice := Color("9ad4e6"); text("Caelen", Vector2(170, 84), 20, GOLD, true); text("Elara", Vector2(470, 84), 20, ice, true); draw_rect(Rect2(319, 74, 1, 176), Color(GOLD, 0.4))
	for i in 8:
		var c := Vector2([95, 245, 395, 545][i % 4], 132 + 84 * (i / 4)); var own: bool = Game.vow(Game.VOWS[i][0]); var open: bool = Game.vow_open(i); var tone := GOLD if i % 4 < 2 else ice
		if i < 4: draw_rect(Rect2(c.x, c.y + 24, 1, 36), tone if own else Color(tone, 0.25))
		for k in 13:   # a diamond with a stepped edge
			var w := 26 - absi(k - 6) * 4; var y := c.y - 13 + k * 2
			draw_rect(Rect2(c.x - w / 2.0 - 1, y, w + 2, 2), tone if own or main.choice == i else Color(tone, 0.35)); draw_rect(Rect2(c.x - w / 2.0 + 1, y, w - 2, 2), Color(tone.darkened(0.25), 1) if own else Color("15101a"))
		if main.choice == i:
			for s in [-1, 1]: draw_rect(Rect2(c.x + s * 24 - 2, c.y - 2, 4, 4), PAPER)
		text(Game.VOWS[i][1], c + Vector2(0, 26 if i > 3 else 27), 14, PAPER if own or main.choice == i else (DIM if open else Color("574e4c")), true)
	var v: Array = Game.VOWS[main.choice]; var has_it: bool = Game.vow(v[0]); draw_rect(Rect2(120, 262, 400, 1), Color(GOLD, 0.6)); text(v[2], Vector2(320, 286), 16, PAPER, true)
	var cost: int = Game.vow_cost(main.choice); var line := "Space   Swear it   ( %d )" % cost
	if has_it: line = "Space   Take it back"
	elif not Game.vow_open(main.choice): line = "First swear " + Game.VOWS[main.choice - 4][1]
	elif n < cost: line = "Needs %d. Find memories, or break a seal." % cost
	text(line, Vector2(320, 308), 14, GOLD, true); text("Arrows choose     T return     Pray at a shrine to keep them", Vector2(320, 342), 14, DIM, true)

func _pause() -> void:
	draw_rect(Rect2(0, 0, 640, 360), Color(0.03, 0.02, 0.05, 0.62)); text("Rest a moment", Vector2(150, 60), 24, GOLD)
	text("Lighting", Vector2(150, 92), 16, DIM)
	for i in Game.EFFECTS.size() + 1:
		var y := 114 + i * 20; var on: bool = main.choice == i
		text(Game.EFFECTS[i] if i < Game.EFFECTS.size() else "All of it", Vector2(150, y), 16, PAPER if on else DIM)
		if i < Game.EFFECTS.size(): text("On" if Game.fx[i] else "Off", Vector2(300, y), 16, GOLD if Game.fx[i] else DIM)
	var keys := [["A D", "Move"], ["Space", "Jump. Elara, hold to glide"], ["S + Space", "Drop through a ledge"], ["J", "Strike, three in a row"], ["K", "Heavy strike"], ["L", "Parry, Caelen"], ["Shift", "Roll, or dash as Elara"], ["U", "Cold fire, Elara"], ["Q", "Exchange"], ["I", "Red Thread"], ["E", "Use"], ["F", "Flask"], ["W S", "Climb a ladder"], ["T", "The Two Vows"], ["M", "Map"]]
	for i in keys.size(): text(keys[i][0], Vector2(390, 74 + i * 16), 14, GOLD); text(keys[i][1], Vector2(460, 74 + i * 16), 14)
	text("Up / Down choose     Space switch     F11 full screen     Esc return", Vector2(320, 338), 14, DIM, true)
