extends "res://tests/film_room.gd"
## Walks through every painted room of the Weeping Parish. Add `-- 0 4` to film only the rooms from 0 up to 4.
const WALK := [["First Vow", 120, 300, "right", 150], ["First Vow", 700, 300, "right", 130], ["Old Steps", 330, 720, "swap", 120], ["Broken Bridge", 60, 260, "swap", 60], ["Broken Bridge", 500, 260, "right", 40], ["Burial Vault", 60, 300, "right", 150],
	["Undercrypt", 560, 300, "right", 150], ["Floodgate", 260, 300, "right", 150], ["Floodgate", 960, 300, "right", 80], ["West Walk", 60, 260, "right", 60], ["West Walk", 390, 260, "right", 70], ["Smithy", 180, 300, "right", 150],
	["Tree of Vows", 420, 380, "swap", 130], ["Tree of Vows", 60, 620, "right", 120], ["Sick Ward", 60, 260, "right", 130], ["Sick Ward", 890, 260, "right", 130], ["Plague Doctor", 60, 260, "right", 80], ["Bell Tower", 30, 260, "right", 40], ["Bell Tower", 460, 660, "left", 130], ["Belfry", 60, 260, "right", 110], ["Reliquary", 60, 180, "right", 150]]
var walk: Array = WALK
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); Game.save_path = "user://film_parish%s.json" % (a[0] if a.size() else ""); seed(3); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []; main.set_mode("play"); main.awaiting = ""
	for r in Game.RELICS: Game.abilities[r] = true
	for i in range(int(a[0]) if a.size() else 0, int(a[1]) if a.size() > 1 else walk.size()):
		var w: Array = walk[i]; await put(w[0], Vector2(w[1], w[2])); main.hero.safe_time = 99; main.cam_pos = main._cam_goal(); main.toast_time = 0
		if w[3] == "swap": await hold(40, []); await hold(3, ["swap"]); await hold(w[4] - 40, []); await hold(3, ["swap"]); await hold(20, [])
		else: await hold(w[4], [w[3]]); await hold(20, [])
	get_tree().quit()
