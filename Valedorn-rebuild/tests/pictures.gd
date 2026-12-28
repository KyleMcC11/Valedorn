extends "res://tests/play.gd"
## Which pictures each room uses, so that they can be sent for before it is entered (scripts/ahead.gd).
## Checks data/pictures.json, or writes it: godot --headless --fixed-fps 60 res://tests/pictures.tscn -- write
func _ready() -> void:
	Game.save_path = "user://test_pictures.json"; main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.set_mode("play")
	var out := {}
	for r in Game.rooms:
		Ahead.asked = {}
		for e in [false, true]:
			await put(r.name, Vector2(100, 100), e); main.hero.safe_time = 9.0; await wait(4)
		var a: Array = Ahead.asked.keys().filter(func(n): return not n in ["caelen", "elara"]); a.sort(); out[r.name] = a
	if "write" in OS.get_cmdline_user_args():
		var f := FileAccess.open("res://data/pictures.json", FileAccess.WRITE); f.store_string(JSON.stringify(out, "", true)); f.close(); print("written")
	else:
		for k in out: check(out[k].all(func(n): return n in Ahead.TABLE.data.get(k, [])), "%s: all %d listed" % [k, out[k].size()])
	print("PICTURES: ", "ALL GOOD" if fails == 0 else "%d BAD" % fails); get_tree().quit(fails)
