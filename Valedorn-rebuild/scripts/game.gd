extends Node
## Things that last between rooms: abilities, health, the save file, sound and settings.

const SAVE := "user://valedorn_v1.json"
const RELICS := {
	ring = ["The Second Ring", "Q   Exchange Caelen and Elara, even in mid-air"],
	plunge = ["Iron Plunge", "K in the air, as Caelen   Fall blade-first and break cracked stone"],
	mist = ["Mist Step", "Shift in the air, as Elara   Dash through thorns"],
	thread = ["The Red Thread", "I   Throw it to an iron ring and be drawn there"],
	grip = ["The Iron Grip", "Press against a wall, as Caelen   Hold on, and leap away with Space"],
	breath = ["Second Breath", "Space in the air   Jump once more"],
}
## The Two Vows, from v0.9.1: Caelen's four, then Elara's. The lower row needs the one above it and costs two.
const VOWS := [
	["kindling", "Kindling", "Each parry gives back far more of Elara's fire."],
	["oath", "Iron Oath", "Caelen's heavy blows cut deeper."],
	["cold", "Cold Fire", "Elara's bolts strike harder."],
	["mist", "Long Mist", "Elara can dodge again much sooner."],
	["mercy", "Mercy", "A parry also closes one wound."],
	["after", "Aftershock", "The Iron Plunge shakes the ground twice as far."],
	["starfall", "Starfall", "O, as Elara   Spend 55 fire on a blast that burns shots from the air."],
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
	var keys := {left = [KEY_A, KEY_LEFT], right = [KEY_D, KEY_RIGHT], up = [KEY_W, KEY_UP], down = [KEY_S, KEY_DOWN],
		jump = [KEY_SPACE], light = [KEY_J], heavy = [KEY_K], parry = [KEY_L], dash = [KEY_SHIFT], swap = [KEY_Q],
		use = [KEY_E], flask = [KEY_F], bolt = [KEY_U], thread = [KEY_I], star = [KEY_O], vows = [KEY_T], map = [KEY_M, KEY_TAB], pause = [KEY_ESCAPE]}
	var pad := {jump = JOY_BUTTON_A, light = JOY_BUTTON_X, heavy = JOY_BUTTON_Y, dash = JOY_BUTTON_B, parry = JOY_BUTTON_LEFT_SHOULDER,
		swap = JOY_BUTTON_RIGHT_SHOULDER, map = JOY_BUTTON_BACK, pause = JOY_BUTTON_START, use = JOY_BUTTON_DPAD_UP, flask = JOY_BUTTON_DPAD_DOWN,
		left = JOY_BUTTON_DPAD_LEFT, right = JOY_BUTTON_DPAD_RIGHT, bolt = JOY_BUTTON_RIGHT_STICK, thread = JOY_BUTTON_LEFT_STICK}
	for a in keys:
		InputMap.add_action(a, 0.4)
		for k in keys[a]:
			var e := InputEventKey.new(); e.physical_keycode = k; InputMap.action_add_event(a, e)
		if pad.has(a):
			var b := InputEventJoypadButton.new(); b.button_index = pad[a]; InputMap.action_add_event(a, b)
	for s in [["left", JOY_AXIS_LEFT_X, -1.0], ["right", JOY_AXIS_LEFT_X, 1.0], ["down", JOY_AXIS_LEFT_Y, 1.0]]:
		var m := InputEventJoypadMotion.new(); m.axis = s[1]; m.axis_value = s[2]; InputMap.action_add_event(s[0], m)

## Every memory the dead left behind, and how many of them have been kept.
func memories() -> Vector2i:
	var all := 0; var kept := 0
	for r in rooms:
		for th in r.things: if th.kind == "urn": all += 1; kept += int(flags.has("memory:" + r.name))
	return Vector2i(kept, all)
func remembers() -> bool: var m := memories(); return m.x >= m.y

func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F11:
		var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN; DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)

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
		var p := AudioStreamPlayer.new(); p.stream = load("res://sound/%s.wav" % n); p.max_polyphony = 4; p.volume_db = -4; add_child(p); sounds[n] = p
	sounds[n].pitch_scale = pitch * randf_range(0.96, 1.04); sounds[n].play()

func fresh() -> void:
	abilities = {}; flags = {}; visited = {}; vows = {}; swaps = 0; spared = false; hp = 6; max_hp = 6; flasks = 2; mana = 100.0
	home = {room = "First Vow", x = 430.0, y = 300.0, elara = false}

func write_save() -> void:
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify({abilities = abilities, flags = flags, visited = visited, vows = vows, swaps = swaps, max_hp = max_hp, home = home, fx = fx}))

func read_save() -> bool:
	if not FileAccess.file_exists(save_path): return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path))
	if typeof(d) != TYPE_DICTIONARY or not d.has("home") or find(str(d.home.get("room", ""))) == null: return false
	abilities = d.get("abilities", {}); flags = d.get("flags", {}); visited = d.get("visited", {}); vows = d.get("vows", {}); swaps = int(d.get("swaps", 0)); spared = false; max_hp = int(d.get("max_hp", 6)); home = d.home
	var saved: Array = d.get("fx", [])
	if saved.size() == fx.size(): fx = saved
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
