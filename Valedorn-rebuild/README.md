# Valedorn: Until One Remains
Rebuild 1, for Godot 4.8. Import `project.godot`, let the art import, press F5.

## Controls
A D move, Space jump (hold for height), S + Space drop through a ledge, J strike, K heavy strike,
L parry (Caelen), Shift dodge (Elara), U cold fire (Elara), Q exchange, E use, F flask, M map, Esc lighting and controls.
A gamepad is mapped but has not been tried on real hardware.

## Where things are
- `data/rooms.txt` the whole map, drawn in letters. Edit it and press F5.
- `scripts/motor.gd` how the heroes move. `hero.gd` attacks and poses. `foe.gd` enemies.
- `scripts/view.gd` and `shaders/` the look and the lighting.
- `scripts/depth.gd` the scenery planes for each backdrop: picture, speed, haze, brightness. `tools/make_layers.py` carves the pictures.
- `scripts/main.gd` rooms, camera, shrines. `hud.gd` screens. `game.gd` abilities and the save.
- `tools/` the Python scripts that made the pixel art, props and sounds from the v0.9.1 paintings.

## Enemies built from moving parts
`tools/rig_pilgrim.py` cuts a painting into parts and poses them. Change the numbers for a pose, run it, and the game picks up the new frames.
All the enemies are done this way (`rig_doctor.py`, `rig_sister.py`), and so are the heroes at rest (`rig_heroes.py`).
To finish them with K: parry the Pilgrim; strike the Sister's fire back at her; parry the Doctor once he is nearly spent.

## Borrowed
Hit sparks, parry flash and landing dust come from pixelfx (MIT, see `art/PIXELFX_LICENSE.txt`), by way of winkidney/pixelfx-godot.

## The look
Few flat tones, no grain: far things pale, the walk lit at its edges, the ground black. `sh tools/build_all.sh <v0.9.1 folder>` rebuilds every picture.
Colours for each place are in `tools/make_far.py`, `tools/make_ground.py` and `AIR` in `scripts/view.gd`.

## Tests
    godot --headless res://tests/world.tscn                  (several minutes) the map can be finished, gates hold
    godot --headless --fixed-fps 60 res://tests/play.tscn    combat, dying, saving, the boss

Font: Crimson Text, SIL Open Font License (see fonts/OFL.txt).
