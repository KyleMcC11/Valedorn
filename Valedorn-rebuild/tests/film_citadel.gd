extends "res://tests/film_parish.gd"
## The same walk through the Crimson Citadel.
func _init() -> void:
	walk = [["Outer Wall", 60, 260, "right", 110], ["Outer Wall", 800, 200, "right", 130], ["Watchfire", 40, 260, "right", 60], ["Watchfire", 360, 260, "swap", 100], ["Barracks", 60, 260, "right", 150], ["Barracks", 800, 260, "right", 120],
		["Siege Lift", 440, 260, "left", 60], ["Siege Lift", 60, 520, "right", 90], ["Siege Lift", 330, 980, "right", 90], ["Cinder Well", 180, 410, "swap", 110], ["Cinder Well", 290, 600, "right", 30], ["Iron Foundry", 60, 260, "right", 75], ["Iron Foundry", 570, 260, "right", 60], ["Iron Foundry", 1060, 260, "swap", 100],
		["Red Keep", 60, 260, "right", 130], ["Red Keep", 500, 200, "swap", 130], ["Red Keep", 820, 200, "right", 120], ["Headless General", 60, 260, "right", 110]]
