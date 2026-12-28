extends "res://tests/cradle.gd"
## Vaelith from the nursery to the last goodbye. Add --write-movie.
func _ready() -> void:
	Game.save_path = "user://film_mother.json"; seed(8); main = load("res://main.tscn").instantiate(); add_child(main); await wait(10); main.start(true); main.tale = []; main.speech = []
	for r in Game.RELICS: Game.abilities[r] = true
	for b in ["doctor", "general", "famine", "death"]: Game.flags["boss:" + b] = true
	Game.flags["said:reunion"] = true; Game.max_hp = 10
	for r in Game.rooms: Game.flags["memory:" + r.name] = true
	await put("What She Kept", Vector2(140, 280)); main.toast_time = 0; Input.action_press("right"); await wait(330); _free(); await wait(30)
	await mourn(); await wait(330); await pages(150)
	main.hero.m.pos.x = 250; await wait(20); Input.action_press("right"); await wait(24); _free(); await wait(30); await tap("use"); await wait(80)
	for i in 3: await tap("down"); await wait(30)
	await wait(40); await tap("jump"); await pages(270); await wait(240); get_tree().quit()
func pages(n: int) -> void:
	for i in 12:
		if main.mode != "tale": return
		await wait(n); await tap("jump"); await wait(2)
