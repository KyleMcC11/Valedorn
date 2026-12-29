# Valedorn: Until One Remains
Rebuild 3, for Godot 4.8. Import `project.godot`, let the art import, press F5.

## Controls
A D move, Space jump (hold for height), S + Space drop through a ledge, J strike (with W upward, with S in the air downward, which throws you back up off whatever you hit), K heavy strike,
L parry (Caelen), Shift dodge (Elara), U cold fire (Elara), Q exchange, I Red Thread, E use, F flask, W S climb ladders,
T the Two Vows, O Starfall (Elara, once sworn), M map, Esc pause and options.
Every key can be changed under Options, Controls. A gamepad does everything too (its buttons are listed there), but it has not been tried on real hardware.

## The Two Vows
Eight skills, four for each lover. You start with one point; every memory gives one and every boss two. The upper row costs one, the lower row two.
They can be taken back at any time. Pray at a shrine to keep them. The list is `VOWS` in `scripts/game.gd`.
When one of them dies, the other wakes at the last shrine (once the Second Ring is found).

## Keeping, grief and offerings
The game keeps itself whenever you change room, take something or beat a boss. Whatever you fell leaves grief, which buys offerings at a shrine (`GIFTS` in `scripts/game.gd`). Coffers hold more.

## Things that are only in one of the two worlds
- Write `living` or `dead` after an enemy in `rooms.txt` and only that one of the two can touch it, or be touched by it.
- `V` is a wall of gold light that stops the living, `U` a blue one that stops the dead.
- `+ wick x y dead 9` is a candle only Elara can light, and it burns nine seconds. When every candle in a room burns at once, its `G` gate opens for good.

## Where things are
- `data/rooms.txt` the whole map, drawn in letters. Edit it and press F5.
- `scripts/motor.gd` how the heroes move. `hero.gd` attacks and poses. `foe.gd` enemies.
- `scripts/doctor.gd` the Plague Doctor: each attack is a named state, and `_choose` decides which comes next.
- `scripts/general.gd` the Headless General, built the same way. `guard.gd` the Iron Guard.
- `scripts/view.gd` and `shaders/` the look and the lighting.
- `scripts/depth.gd` the scenery planes for each backdrop: picture, speed, haze, brightness. `tools/make_layers.py` carves the pictures.
- `scripts/main.gd` rooms, camera, shrines. `hud.gd` screens. `game.gd` abilities and the save.
- `tools/` the Python scripts that made the pixel art, props and sounds from the v0.9.1 paintings.
- `tools/make_vistas.py` the arcade, aqueduct, ruins, crypt hall, stone shelves, ladders, coffins. `tools/make_music.py` the four pieces of music.

`tools/make_rooms.py` writes `rooms.txt` from scratch, so use one or the other. `tools/make_citadel.py` and `rig_citadel.py` draw the Crimson Citadel.

## Enemies built from moving parts
`tools/rig_pilgrim.py` cuts a painting into parts and poses them. Change the numbers for a pose, run it, and the game picks up the new frames.
The Veiled Sister and the Plague Doctor are done this way too (`rig_sister.py`, `rig_doctor.py`).
The trailer: `bash tools/film_trailer.sh <godot> <folder>` films `tests/film_trailer.gd`, then `python3 tools/mix_trailer.py <folder>` lays the music under it.

`tools/garrison.py` draws the Iron Guard and the Headless General on the same body as the heroes. `tools/atlas.py` packs every movement tightly and fills in the pictures between two poses.
In `scripts/foe.gd`, `carry()` gives enemies weight (they gather speed, coast to a stop, turn over a few frames), `_stand()` picks standing, setting off or walking, and `STRIDE` ties the legs to the ground covered.
To finish them with K: parry the Pilgrim; strike the Sister's fire back at her; parry the Doctor or the General once he is nearly spent; parry the Iron Guard.
The Iron Guard blocks light blows from the front. Strike the General's head back at him to daze him.

`tools/heroes.py` draws Caelen and Elara: poses joined by curves, with cape, coat and hair as simulated cloth. `Hero.pose()` chooses which movement is showing.
`tools/smith.py` and `tools/smith_more.py` draw the later ones from nothing: the Hushed, Death, Vaelith, the Gallows Hound (`scripts/hound.gd`), the Last Arbalest (`scripts/arbalest.gd`) and the Unwed (`scripts/unwed.gd`), who crosses between the worlds after every flight.
Turn the Hound aside in the air. Strike the Arbalest's bolt and it goes home.

## Borrowed
Hit sparks, parry flash and landing dust come from pixelfx (MIT, see `art/PIXELFX_LICENSE.txt`), by way of winkidney/pixelfx-godot.

## The look
Few flat tones, no grain: far things pale, the walk lit at its edges, the ground black. `sh tools/build_all.sh <v0.9.1 folder>` rebuilds every picture.
Colours for each place are in `tools/make_far.py`, `tools/make_ground.py` and `AIR` in `scripts/view.gd`.

## Painted rooms
All fourteen rooms of the Weeping Parish and all eight of the Crimson Citadel are painted whole instead of built from repeated stone.

- `tools/paintkit.py` is the shared kit: stone, windows, arches, roots, and the palettes for each part of the parish.
- `tools/paint_parish.py` holds each room's own composition; `tools/paint_old_steps.py` paints Old Steps, the first one, and the city outside. `tools/paint_citadel.py` does the same for the Crimson Citadel. To repaint one room: `python3 paint_parish.py smithy`. Then run `python3 tools/check_ledges.py` from the project folder: it lists any ledge that is painted away from where you stand.
- Each room has `art/room_<name>_back`, `_front` and `_near`. `data/painted/<name>.json` lists what moves in it: light, crows, ropes, cloth, drips, embers, gears, smoke, molten iron.
- `scripts/painted.gd` puts them together. The tiles in `rooms.txt` still decide where you can stand, so repaint a room after changing its tiles.

`scripts/story.gd` holds the words of the prologue, the tales after each boss and the people you can talk to, from `STORY.md`.

The Starving Kingdom opens through a gate at the right end of Floodgate once the Headless General falls. All seven of its rooms are painted, the Seed Vault and the Dry Canal off the road among them, by `tools/paint_fields.py`.

The Cathedral of Silence opens through the door in the Belfry once Pestilence, War and Famine have fallen. It has six rooms (`tools/paint_silence.py`): the Silent Nave, the Long Fall, the Named Dead and Where Death Waits on the way, and off it the Choir of the Unsung and the Last Bed. Its enemy is the Hushed (`scripts/hushed.gd`), who kneel until they hear a noise. Caelen's steps and any blow can be heard; Elara's steps cannot. Death (`scripts/death.gd`) is the last Horseman; when he puts out the light, stand by a burning candle, and once his veil is lifted it has to be a candle of your own realm (gold for Caelen, blue for Elara). The broken seal behind him is where the road ends for now.

The Cradle of Sin lies under the broken seal in Where Death Waits. It has five rooms (`tools/paint_cradle.py`): Where Two Stand, What She Kept and The Cradle, and off the way the Empty Nursery and the Red Loom. Here both lovers are out at once (`scripts/beloved.gd`): the one you do not lead follows, strikes when you strike, and carries a circle of their own realm. Trading places in the Cradle does not feed Vaelith.

Vaelith (`scripts/mother.gd`, drawn by `tools/smith.py`) is the last fight. When she falls, stand before the cradle to choose how it ends. The endings are in `scripts/story.gd` (`ENDINGS`, and `end1` to `end4` in `TALES`). The fourth opens only when every urn in the game has been read.

## Tests
    godot --headless res://tests/world.tscn                  (long) the map can be finished, gates hold, candles can burn together. Run it in parts, side by side: `-- 0` to `-- 6`, `-- back0` to `-- back3`, `-- wicks`, `-- side0`, `-- side1`
    godot --headless --fixed-fps 60 res://tests/worlds.tscn  the newer enemies, one-world things, walls of light, candles
    godot --headless --fixed-fps 60 res://tests/hands.tscn   menus, gamepad, options, keeping, offerings
    godot --headless --fixed-fps 60 res://tests/masher.tscn -- doctor     how a boss fares against someone who only swings
    godot --headless --fixed-fps 60 res://tests/vows.tscn    ladders, the Two Vows, trading places on death
    godot --headless --fixed-fps 60 res://tests/play.tscn    combat, dying, saving, the boss
    godot --headless --fixed-fps 60 res://tests/hunger.tscn  the reapers and Famine
    godot --headless --fixed-fps 60 res://tests/hush.tscn    the Belfry door and the Hushed
    godot --headless --fixed-fps 60 res://tests/vigil.tscn   Death
    godot --headless --fixed-fps 60 res://tests/cradle.tscn  both lovers at once, Vaelith, the choice, the four endings
    godot --headless --fixed-fps 60 res://tests/feel.tscn    solid ground, solid bodies, hit boxes, no press lost, the next room ready before the door
    godot --headless --fixed-fps 60 res://tests/opening.tscn  a new game played to the Smithy with nothing but the keys
    godot --headless --fixed-fps 60 res://tests/pictures.tscn    data/pictures.json lists what every room shows. After changing what is in a room, add `-- write`
    godot --headless --fixed-fps 60 res://tests/monkey.tscn -- 0 1 40     someone who presses buttons at random, 40 seconds in every room. `mortal` at the end lets them die
    godot --write-movie out.avi --fixed-fps 60 res://tests/film_room.tscn    films one climb of Old Steps
    godot --write-movie out.avi --fixed-fps 60 res://tests/film_play.tscn -- vow     plain gameplay, everything on screen. Also: keep fields silence doctor death
    godot --write-movie out.avi --fixed-fps 60 res://tests/film_parish.tscn  films every room of the parish

Font: Crimson Text, SIL Open Font License (see fonts/OFL.txt).
