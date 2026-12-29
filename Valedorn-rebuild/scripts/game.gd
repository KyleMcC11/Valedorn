extends Node
## Things that last between rooms: abilities, health, the save file, sound and settings.

const SAVE := "user://valedorn_v1.json"
const RELICS := {
	ring = ["The Second Ring", "{swap}   Exchange Caelen and Elara, even in mid-air"],
	plunge = ["Iron Plunge", "{heavy} in the air, as Caelen   Fall blade-first and break cracked stone"],
	mist = ["Mist Step", "{dash} in the air, as Elara   Dash through thorns"],
	thread = ["The Red Thread", "{thread}   Throw it to an iron ring and be drawn there"],
	grip = ["The Iron Grip", "Press against a wall, as Caelen   Hold on, and leap away with {jump}"],
	breath = ["Second Breath", "{jump} in the air   Jump once more"],
}
## Where the story leads next: what is still missing, the room it is in, and how to come there.
const ROAD := [
	["ring", "Burial Vault", "Go right, and drop into the gap in Broken Bridge"],
	["plunge", "Smithy", "Climb out, cross the bridge, and drop through the boards in West Walk"],
	["mist", "Floodgate", "Under the cracked floor of the Undercrypt"],
	["boss:doctor", "Plague Doctor", "Through the black thorns at the Tree of Vows"],
	["breath", "Plague Doctor", "Take what the Plague Doctor left behind"],
	["thread", "Siege Lift", "Climb the Tree of Vows, then west along the citadel wall"],
	["boss:general", "Headless General", "Beyond the Red Keep"],
	["grip", "Broken Mill", "Through the gate at the end of Floodgate, down the Harvest Road"],
	["boss:famine", "The Empty Table", "Across the Fields of Want"],
	["boss:death", "Where Death Waits", "Through the door in the Belfry, and down"],
	["boss:mother", "The Cradle", "Through the broken seal, where Death waited"]]
func road() -> Array:
	for q in ROAD: if not flags.has(q[0]) and not abilities.has(q[0]): return q
	return []
## The Two Vows, from v0.9.1: Caelen's four, then Elara's. The lower row needs the one above it and costs two.
const VOWS := [
	["kindling", "Kindling", "Each parry gives back far more of Elara's fire."],
	["oath", "Iron Oath", "Caelen's heavy blows cut deeper."],
	["cold", "Cold Fire", "Elara's bolts strike harder."],
	["mist", "Long Mist", "Elara can dodge again much sooner."],
	["mercy", "Mercy", "A parry also closes one wound."],
	["after", "Aftershock", "The Iron Plunge shakes the ground twice as far."],
	["starfall", "Starfall", "{star}, as Elara   Spend 55 fire on a blast that burns shots from the air."],
	["breath", "Last Breath", "Once between shrines, a killing blow leaves you with one life."]]
const EFFECTS := ["Stone depth", "Soft shadows", "Corner shade", "Glow", "Mist and light shafts", "Rim light", "Deep scenery", "Blood"]

var rooms: Array[Room] = []
var by_cell := {}
var abilities := {}
var flags := {}          # opened gates, broken floors, collected things, defeated bosses
var visited := {}
var vows := {}
var swaps := 0            # how many times they have changed places
var spared := false       # Last Breath has been spent since the last shrine
var hp := 6
var max_hp := 6
var flasks := 2
var max_flasks: int:
	get: return 3 if flags.has("boss:general") else 2
var mana := 100.0
var home := {room = "First Vow", x = 430.0, y = 300.0, elara = false}
var fx := [true, true, true, true, true, true, true, true]
var sounds := {}
var save_path := SAVE

func _ready() -> void:
	rooms = Room.load_all()
	for r in rooms:
		for i in r.span.x:
			for j in r.span.y: by_cell[r.cell + Vector2i(i, j)] = r
	for a in KEYS: InputMap.add_action(a, 0.4)
	for n in ["Music", "Effects"]: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, n)
	keys = KEYS.duplicate(); pads = PADS.duplicate(); read_settings(); bind(); hear()

# ---- hands: which key and which button does what, and what to call them on the screen

const KEYS := {left = KEY_A, right = KEY_D, up = KEY_W, down = KEY_S, jump = KEY_SPACE, light = KEY_J, heavy = KEY_K, parry = KEY_L, dash = KEY_SHIFT, swap = KEY_Q,
	use = KEY_E, flask = KEY_F, bolt = KEY_U, thread = KEY_I, star = KEY_O, vows = KEY_T, map = KEY_M, pause = KEY_ESCAPE}
## Buttons by number; from 100 on, a trigger. The stick always walks, climbs and looks down.
const PADS := {left = JOY_BUTTON_DPAD_LEFT, right = JOY_BUTTON_DPAD_RIGHT, up = JOY_BUTTON_DPAD_UP, down = JOY_BUTTON_DPAD_DOWN, jump = JOY_BUTTON_A, light = JOY_BUTTON_X, heavy = JOY_BUTTON_Y, parry = JOY_BUTTON_LEFT_SHOULDER,
	dash = JOY_BUTTON_B, swap = JOY_BUTTON_RIGHT_SHOULDER, use = JOY_BUTTON_DPAD_UP, flask = JOY_BUTTON_RIGHT_STICK, bolt = 100 + JOY_AXIS_TRIGGER_RIGHT, thread = 100 + JOY_AXIS_TRIGGER_LEFT, star = JOY_BUTTON_LEFT_STICK, map = JOY_BUTTON_BACK, pause = JOY_BUTTON_START}
const ALSO := {left = KEY_LEFT, right = KEY_RIGHT, up = KEY_UP, down = KEY_DOWN, map = KEY_TAB}      # these work whatever is chosen
const DOES := {left = "Left", right = "Right", up = "Up, climb", down = "Down, climb", jump = "Jump", light = "Strike", heavy = "Heavy strike", parry = "Parry (Caelen)", dash = "Roll / dash", swap = "Exchange", use = "Use, pray, speak", flask = "Flask", bolt = "Cold fire (Elara)", thread = "Red Thread", star = "Starfall (Elara)", vows = "The Two Vows", map = "Map"}
const BUTTONS := {JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_BACK: "Back", JOY_BUTTON_START: "Start", JOY_BUTTON_LEFT_SHOULDER: "LB", JOY_BUTTON_RIGHT_SHOULDER: "RB", JOY_BUTTON_LEFT_STICK: "L stick", JOY_BUTTON_RIGHT_STICK: "R stick",
	JOY_BUTTON_DPAD_UP: "Pad up", JOY_BUTTON_DPAD_DOWN: "Pad down", JOY_BUTTON_DPAD_LEFT: "Pad left", JOY_BUTTON_DPAD_RIGHT: "Pad right", 104: "LT", 105: "RT"}
var keys := {}
var pads := {}
var pad := false          # a controller was the last thing touched
var waiting := ""         # the action whose new key is being asked for
var music := 8
var effects := 8
var shaking := true
var settings_path := "user://settings.json"

func bind() -> void:
	for a in KEYS:
		InputMap.action_erase_events(a)
		for k in [keys.get(a, 0), ALSO.get(a, 0)]:
			if int(k) != 0: var e := InputEventKey.new(); e.physical_keycode = int(k); InputMap.action_add_event(a, e)
		if pads.has(a): InputMap.action_add_event(a, _button(int(pads[a])))
	for s in [["left", JOY_AXIS_LEFT_X, -1.0], ["right", JOY_AXIS_LEFT_X, 1.0], ["down", JOY_AXIS_LEFT_Y, 1.0], ["up", JOY_AXIS_LEFT_Y, -1.0]]:
		var m := InputEventJoypadMotion.new(); m.axis = s[1]; m.axis_value = s[2]; InputMap.action_add_event(s[0], m)

func _button(n: int) -> InputEvent:
	if n >= 100: var m := InputEventJoypadMotion.new(); m.axis = (n - 100) as JoyAxis; m.axis_value = 1.0; return m
	var b := InputEventJoypadButton.new(); b.button_index = n as JoyButton; return b

func label(a: String, on_pad: bool) -> String:
	if on_pad: return BUTTONS.get(int(pads[a]), "Button %d" % int(pads[a])) if pads.has(a) else ""
	return "Esc" if int(keys.get(a, 0)) == KEY_ESCAPE else OS.get_keycode_string(int(keys.get(a, 0)))
## Writes the names of the keys, or of the buttons, into a line: "{jump}" becomes "Space" or "A".
func named(s: String) -> String:
	if not "{" in s: return s
	s = s.replace("{walk}", "Stick" if pad else "%s  %s" % [label("left", false), label("right", false)])
	for a in KEYS: s = s.replace("{%s}" % a, label(a, pad) if label(a, pad) != "" else label(a, false))
	return s

func hear() -> void:
	for q in [["Music", music], ["Effects", effects]]: var i := AudioServer.get_bus_index(q[0]); AudioServer.set_bus_mute(i, q[1] == 0); AudioServer.set_bus_volume_db(i, linear_to_db(q[1] / 8.0) if q[1] > 0 else -80.0)

func _full() -> bool: return DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
func fullscreen(on: bool) -> void:
	if DisplayServer.get_name() != "headless": DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_WINDOWED)

func write_settings() -> void:
	if DisplayServer.get_name() == "headless" and settings_path == "user://settings.json": return
	var f := FileAccess.open(settings_path, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify({keys = keys, pads = pads, music = music, effects = effects, shaking = shaking, full = _full(), fx = fx}))
func read_settings() -> void:
	if not FileAccess.file_exists(settings_path): return
	var d = JSON.parse_string(FileAccess.get_file_as_string(settings_path))
	if typeof(d) != TYPE_DICTIONARY: return
	for a in KEYS:
		if d.get("keys", {}).has(a): keys[a] = int(d.keys[a])
		if d.get("pads", {}).has(a): pads[a] = int(d.pads[a])
	music = clampi(int(d.get("music", 8)), 0, 10); effects = clampi(int(d.get("effects", 8)), 0, 10); shaking = bool(d.get("shaking", true))
	if d.get("fx", []).size() == fx.size(): fx = d.fx
	if d.get("full", false): fullscreen(true)

## A new key for an action. If another action had it, the two change places.
func rebind(a: String, code: int, on_pad: bool) -> void:
	var all: Dictionary = pads if on_pad else keys; var old = all.get(a)
	for b in all:
		if b != a and int(all[b]) == code and not (on_pad and [a, b] in [["use", "up"], ["up", "use"]]):
			if old != null: all[b] = old
			else: return
	all[a] = code; bind(); write_settings()

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed: pad = false
	elif e is InputEventJoypadButton or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.5): pad = true
	if waiting != "":
		var code := -1
		if e is InputEventKey and e.pressed and not e.echo: code = e.physical_keycode if e.physical_keycode != 0 else e.keycode
		elif e is InputEventJoypadButton and e.pressed: code = e.button_index
		elif e is InputEventJoypadMotion and e.axis >= JOY_AXIS_TRIGGER_LEFT and e.axis_value > 0.6: code = 100 + e.axis
		if code < 0: return
		if not (e is InputEventKey and code == KEY_ESCAPE) and not (e is InputEventJoypadButton and code == JOY_BUTTON_START): rebind(waiting, code, not e is InputEventKey)
		waiting = ""; get_viewport().set_input_as_handled()
		for a in KEYS: Input.action_release(a)
		return
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F11: fullscreen(not _full()); write_settings()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and playing: write_save()
var playing := false      # a vow is under way, and worth keeping

## Every memory the dead left behind, and how many of them have been kept.
func memories() -> Vector2i:
	var all := 0; var kept := 0
	for r in rooms:
		for th in r.things: if th.kind == "urn": all += 1; kept += int(flags.has("memory:" + r.name))
	return Vector2i(kept, all)
func remembers() -> bool: var m := memories(); return m.x >= m.y

## What the fallen leave behind, and what it can be given for at a shrine: name, what each step costs, what it does.
var grief := 0
var given := {}
const GIFTS := [["blade", "A Keener Edge", [60, 140, 260], "Every blow lands harder."], ["flask", "Deeper Flasks", [50, 120], "A flask closes one wound more."], ["heart", "A Stubborn Heart", [100, 220], "One more wound before the end."], ["fire", "Banked Fire", [40, 100], "Elara's fire comes back sooner."]]
const LEFT := {pilgrim = 6, sister = 8, widow = 12, guard = 14, reaper = 12, hushed = 14, hound = 9, archer = 14, unwed = 22, doctor = 60, general = 80, famine = 100, death = 140, mother = 0}
func step_of(id: String) -> int: return int(given.get(id, 0))
func price(i: int) -> int: var n := step_of(GIFTS[i][0]); return GIFTS[i][2][n] if n < GIFTS[i][2].size() else 0
func affords() -> bool:
	for i in GIFTS.size(): if price(i) > 0 and grief >= price(i): return true
	return false
func give(i: int) -> bool:
	var c := price(i)
	if c == 0 or grief < c: return false
	grief -= c; given[GIFTS[i][0]] = step_of(GIFTS[i][0]) + 1
	if GIFTS[i][0] == "heart": max_hp += 1; hp = max_hp
	write_save(); return true

func vow(a: String) -> bool: return vows.has(a)
func vow_cost(i: int) -> int: return 1 if i < 4 else 2
## One point to begin with, then one for every memory and two for every boss.
func points() -> int:
	var n := 1
	for f in flags: n += 1 if f.begins_with("memory:") else (2 if f.begins_with("boss:") else 0)
	for i in VOWS.size(): if vows.has(VOWS[i][0]): n -= vow_cost(i)
	return n
func vow_open(i: int) -> bool: return i < 4 or vows.has(VOWS[i - 4][0])
## Learn a vow, or give it back along with the one that rests on it.
func swear(i: int) -> bool:
	var id: String = VOWS[i][0]
	if vows.has(id):
		vows.erase(id); if i < 4: vows.erase(VOWS[i + 4][0])
		return true
	if not vow_open(i) or points() < vow_cost(i): return false
	vows[id] = true
	return true

func has(a: String) -> bool: return abilities.has(a)
func find(n: String) -> Room:
	for r in rooms:
		if r.name == n: return r
	return null

func sfx(n: String, pitch := 1.0) -> void:
	if DisplayServer.get_name() == "headless": return
	if not sounds.has(n):
		var p := AudioStreamPlayer.new(); p.stream = load("res://sound/%s.wav" % n); p.max_polyphony = 4; p.volume_db = -4; p.bus = "Effects"; add_child(p); sounds[n] = p
	sounds[n].pitch_scale = pitch * randf_range(0.96, 1.04); sounds[n].play()

func fresh() -> void:
	abilities = {}; flags = {}; visited = {}; vows = {}; swaps = 0; grief = 0; given = {}; spared = false; hp = 6; max_hp = 6; flasks = 2; mana = 100.0
	home = {room = "First Vow", x = 430.0, y = 300.0, elara = false}

func write_save() -> void:
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify({abilities = abilities, flags = flags, visited = visited, vows = vows, swaps = swaps, max_hp = max_hp, home = home, grief = grief, given = given}))

func read_save() -> bool:
	if not FileAccess.file_exists(save_path): return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path))
	if typeof(d) != TYPE_DICTIONARY or not d.has("home") or find(str(d.home.get("room", ""))) == null: return false
	abilities = d.get("abilities", {}); flags = d.get("flags", {}); visited = d.get("visited", {}); vows = d.get("vows", {}); swaps = int(d.get("swaps", 0)); spared = false; max_hp = int(d.get("max_hp", 6)); home = d.home
	grief = int(d.get("grief", 0)); given = d.get("given", {})
	hp = max_hp; flasks = max_flasks; mana = 100.0
	return true

## When the hero's body leaves a room, find the neighbour and re-express the position there.
func cross(m: Motor, r: Room) -> Room:
	var s := r.size()
	var mid := m.pos - Vector2(0, 23)
	if mid.x >= 0 and mid.y >= 0 and mid.x < s.x and mid.y < s.y: return r
	var c := r.cell + Vector2i(floori(mid.x / 640.0), floori(mid.y / 360.0))
	if not by_cell.has(c): return r
	var n: Room = by_cell[c]
	m.pos += Vector2(r.cell - n.cell) * Vector2(640, 360); m.ring += Vector2(r.cell - n.cell) * Vector2(640, 360)
	return n
