class_name Ahead
extends Node
## Makes the next rooms ready while this one is being played, so that a doorway never stops the game.
## Pictures come from disk on another thread, one at a time; corner shade, crops and shadow blocks are worked out on another.
## Which pictures a room uses is listed in data/pictures.json, written by tests/pictures.tscn.
const TABLE := preload("res://data/pictures.json")
static var _tex := {}          # every picture in hand
static var _shaders := {}
static var _jobs := {}         # what is being worked out: key -> [task, [answer]]
static var _loading: Array[String] = []        # files on their way from disk for the picture at the head of the line
static var _head := ""
static var asked := {}         # filled for tests/pictures.tscn
var line := {}                 # room: the pictures it still needs
var here: Room
var walker := Vector2.ZERO     # whoever is walking: the door nearest to them is seen to first
var before := ""

static func shader(n: String, unlit := false) -> Shader:
	var k := n + ("!" if unlit else "")
	if not _shaders.has(k):
		var s: Shader = load("res://shaders/%s.gdshader" % n)
		if unlit: s = s.duplicate(); s.code = s.code.replace("shader_type canvas_item;", "shader_type canvas_item;\nrender_mode unshaded;")
		_shaders[k] = s
	return _shaders[k]

static func files(n: String) -> Array[String]:
	var a: Array[String] = ["res://art/%s.png" % n]
	if not n.begins_with("bg_"): a.append("res://art/%s_n.png" % n)
	return a

## The picture, now. If it is on its way, waits only for the rest of it.
static func picture(n: String) -> Texture2D:
	asked[n] = true; return _fetch(n)
static func _fetch(n: String) -> Texture2D:
	if not _tex.has(n):
		var got := files(n).map(func(f): return ResourceLoader.load_threaded_get(f) if f in _loading else load(f))
		if _head == n: _head = ""; _loading.clear()
		if got.size() == 1: _tex[n] = got[0]
		else:
			var c := CanvasTexture.new(); c.diffuse_texture = got[0]; c.set_meta("n", got[1]); c.specular_color = Color(0.55, 0.5, 0.5); c.specular_shininess = 0.35
			c.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; _tex[n] = c
	_dress(_tex[n]); return _tex[n]
## Stone depth on or off.
static func _dress(c: Texture2D) -> void:
	if not c is CanvasTexture: return
	var want: Texture2D = c.get_meta("n") if Game.fx[0] else null
	if c.normal_texture != want: c.normal_texture = want
static func renew() -> void: for n in _tex: _dress(_tex[n])

## Work that touches nothing but its own answer can be begun early...
static func begin(key: String, work: Callable) -> void:
	if _jobs.has(key): return
	var box := [null]; _jobs[key] = [WorkerThreadPool.add_task(func(): box[0] = work.call()), box]
## ...and is there when it is asked for.
static func answer(key: String, work: Callable) -> Variant:
	begin(key, work); var j: Array = _jobs[key]
	if j[0] >= 0: WorkerThreadPool.wait_for_task_completion(j[0]); j[0] = -1
	return j[1][0]

static func neighbours(r: Room) -> Array[Room]:
	var out: Array[Room] = []
	for x in range(-1, r.span.x + 1):
		for y in range(-1, r.span.y + 1):
			var n: Room = Game.by_cell.get(r.cell + Vector2i(x, y))
			if n and n != r and not n in out and (x in range(r.span.x) or y in range(r.span.y)): out.append(n)
	for k in ["door", "stair"]:
		var w := Room.way(r.name, k)
		if w.size(): out.append(Game.find(w[0]))
	return out

## Called on entering a room: what lies around it is sent for, and what is far behind is let go.
func look(r: Room) -> void:
	here = r; var keep := {}; line.clear(); var around := neighbours(r)
	for n: String in TABLE.data.get(r.name, []) + TABLE.data.get(before, []): keep[n] = true
	for o in around:
		for n: String in TABLE.data.get(o.name, []):
			keep[n] = true
			if not _tex.has(n) and n != _head: line.get_or_add(o, []).append(n)
		RoomView.prepare(o)
	var known := {}
	for k in TABLE.data: for n in TABLE.data[k]: known[n] = true
	for n in _tex.keys(): if known.has(n) and not keep.has(n): _tex.erase(n)
	before = r.name

func _process(_dt: float) -> void:
	if _head != "":
		for f in _loading:
			if ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return
		_fetch(_head)
	_head = _next()
	if _head == "": return
	_loading = files(_head)
	for f in _loading: ResourceLoader.load_threaded_request(f)

func _next() -> String:
	var best: Room = null; var least := INF; var at := Vector2(here.cell) * Vector2(640, 360) + walker if here else Vector2.ZERO
	for o: Room in line:
		var r := Rect2(Vector2(o.cell) * Vector2(640, 360), o.size()); var d := at.distance_to(at.clamp(r.position, r.end))
		if d < least: least = d; best = o
	if best == null: return ""
	while line[best].size():
		var n: String = line[best].pop_front()
		if not _tex.has(n): return n
	line.erase(best); return _next()

func _exit_tree() -> void:
	for k in _jobs: if _jobs[k][0] >= 0: WorkerThreadPool.wait_for_task_completion(_jobs[k][0])
	_jobs.clear(); _tex.clear(); _shaders.clear()
	for f in _loading: ResourceLoader.load_threaded_get(f)
	_loading.clear(); _head = ""
