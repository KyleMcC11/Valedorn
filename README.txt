UNTIL ONE REMAINS     /     Valedorn 0.9.1
Godot 4.8 • keyboard • single-player exploration and combat prototype

Extract the entire ZIP. Import project.godot with Godot's project manager.
Allow textures to import, then press F5. No external add-ons are needed.

0.9.1   MOVEMENT
Use Ctrl + direction to walk, release Ctrl to run, then reverse direction.
Tap Space for a short jump or hold for the full arc. Try J J J and time
a jump or dodge in the last 135 ms of attack recovery. One pending input
is retained. The illustrated run has 12 poses per cycle, with distance
controlling the playback rate. F2 then Right shows both runs side by side.
The draw pass interpolates player and camera positions between ticks.
Stair art follows a ramp while the original collision steps remain in use.
The legacy pixel option and ladder art retain their older drawings.
Open in Godot 4.8, then run test_flow.gd with --headless --script to
check reversals, recovery, stairs and both illustrated run cycles.
0.9   THE TWO VOWS
T opens the skill tree and pauses combat. Move with arrows or WASD.
Enter learns or refunds the selected skill. Refunding an earlier skill
also refunds its dependent upgrade. You begin with three shared points.
Collect memories or seals to earn more. Rest with E at a ring shrine
to save the build. A v0.8 save starts with no skills spent.

Try Iron oath, Cold fire and Starfall for the preview build.
For exploration, try Mist step and Second breath instead.

Hold Ctrl while moving for precision speed. Release Space early for
a shorter jump. Edge grace lasts 95 ms. A jump pressed up to 130 ms
before landing can trigger on contact. The camera follows smoothly.
J also attacks in midair. Tap J again during each light swing to queue
the next hit. The third strike adds 2 damage. K remains a heavy attack.
As Caelen, press K while airborne to plunge. Aftershock extends its radius.
As Elara, press U for a bolt (24 mana) or I for Starfall (55 mana once
learned). Starfall hits nearby enemies and clears nearby hostile shots.
Mana regenerates at 6 per second after casting. Elara regains 12 on a
melee hit. Kindling lets Caelen restore 25 for her with each parry.
Mist step allows Shift once in the air per jump, subject to dodge
recovery. Second breath adds a second jump. Both reset on landing.
The F2 viewer covers the original moves. Try the new moves in play.
The F3 pixel option uses legacy poses. Ctrl now selects separate walk drawings in illustrated mode.

FIRST MINUTE
Press F2 to compare 12 moves side by side. Use Left and Right to choose
a move and Space to replay. F2 or Escape returns to the same position.
Walk up to the clay urn in First Vow and strike it. Move to the gold
ring and press E to read a memory. Head east and switch to Elara to
cross the broken span. Change back on the central island.

KEYBOARD
A / D or Left / Right   Walk to a side exit
Space or W              Jump
Q                       Exchange realms, including during jumps
Up / Down               Take a marked passage
E                       Use a mechanism, recover a memory or take a seal
J / K                   Light / heavy strike
L                       Caelen only. Face an incoming melee strike to parry.
Shift                   Elara only. Dash forward through an attack.
S + Shift               Elara only. Dodge back while facing the enemy.
F                       Use one flask to recover up to three health
E at a ring shrine      Rest and save to the single local slot
M / Tab                 Toggle room map
R                       Reset position outside combat
F1                      Toggle control guide
F2                      Compare animations
F3                      Toggle pixel and illustrated characters

EXPLORATION
Gold paths hold Caelen. Blue paths hold Elara. White holds both.
Leap towards dashed ledges and swap near the top of a jump.
The three puzzle rooms are marked with ?. Ring the Sanctuary bell
and have Elara answer from the upper landing. Release the ghost keeper
at the Sluice and turn the wheel as Caelen. Open the Reliquary using
a clue read by Elara. A heavy strike can break cracked masonry in the
Undercrypt. Find four memories hidden inside urns in distant rooms.

Pestilence in the southeast opens both wings. Collect War and Famine
to reach the cathedral, then Death to reach Vaelith.

THE CHAPEL AND THE PARISH
First Vow has a shrine east of the starting point. Rest with E. Shrines
are marked R on the map. Saving overwrites user://valedorn-04.json.
A shrine records your location, realm, memories, puzzles, room discovery,
seals and flask capacity. Resting or dying brings ordinary foes back.
Death switches lovers at the last shrine, retaining progress in memory.
Save again before exiting. Closing without saving loses recent changes.

In the Reliquary, face the pilgrim as Caelen and parry late in the red warning.
Follow up with K while the guard is broken. The Veiled Sister fires
projectiles that must be jumped or dashed through. The Plague Doctor
alternates cane attacks and lantern fire. Watch for a second bolt when
his health runs low. Recover his seal at the centre with E.
For the optional flask, descend from Old Steps to the Burial Vault.
Inspect the epitaph as Elara and follow the thread. Have Caelen
examine the vessel in the Undercrypt. Save the reward at Floodgate.

BUILD NOTES
The 60 rooms use shared regional art. Five rooms have enemy encounters.
The Plague Doctor is the first working miniboss. The remaining boss
and miniboss rooms use placeholder altars. Enemies use static art with
movement and colour cues. This build has no sound. The shrine and enemy
atlas is visitors.png. No additional software or paid assets required.

The original regional background atlas is lands.png. Terrain strips
are in terrain.png. Both are original generated concept art. Sprite
sheets are rendered from the bundled pixel animation source. Rebuild
optionally with Node.js using node build-sprites.js in this folder.
Each cell is 128 by 112. Foot origin is (64,91). The 12 rows are
idle, run, jump, fall, land, light, heavy, parry, dash, hurt, death,
exchange. Per-row frame counts are 8 12 4 4 4 8 12 6 8 5 14 10.
The game needs no Node installation.

After importing, run the following checks from this folder if desired
godot --headless -- --test
godot --headless --script verify.gd
godot --headless --script test_cast.gd
godot --headless --script combat_test.gd

0.3.2 character study
The two characters use pixel patterns with keyed poses and generated
intermediate motion. The bronze circlet sits above the knight's visor.
Use F2 for animation checks. To inspect the three stages separately,
node build-sprites.js --study writes study-caelen.png and study-elara.png.
The first three cells show silhouette, body blocks and final colours.

0.4.2 uses the v0.4 character shapes, weapons, poses and animation timings.
F3 toggles both palettes in gameplay and the gallery. The original folder
holds the previous sheets. Rebuilding the sprites updates the new set only.

0.5   FORGOTTEN CHAPEL
First Vow, Broken Bridge, Reliquary, Old Steps, Undercrypt and Burial
Vault have new scenery and platform art. The rest of the kingdom retains
the previous artwork. The compact HUD is shared. F1 shows controls.

Walk east up the stairs and down onto the bridge. Use Elara on the left
span and Caelen on the right. Switch on the stone island in the middle.
Take the ladder near the east end of the Reliquary with Down. In the
Undercrypt hold Down to descend and Up to ascend. Press Up again on the
landing to return. At Old Steps jump and exchange to reach the hanging
platforms. Press Down on the right to find the Burial Vault instead.

nave.png and crypt.png hold the new background paintings. masonry.png
holds stone, timber, railing and rubble strips. The player sheets have
an additional eight-frame climbing row. The first 12 rows retain the
original designs and timing. Climbing always uses the blended palette.

Additional tests
godot --headless --script test_chapel.gd
godot --headless --script test_palette.gd

0.5.1   ELARA (legacy pixel art)
Elara now wears layered plum robes with a long ivory braid and carries
a forward-pointing rapier. The flame disappears when she uses both hands
or falls. Press Q to play as her or F2 to compare animations.
node build-sprites.js --flat rebuilds her alternate F3 palette.

0.6   ILLUSTRATED EDITION
For version 0.6 the default player sheets are caelen-ink.png and elara-ink.png.
F3 switches back to the previous pixel sprites. The painted backdrops
are active in both modes. Movement, collision and save location are
unchanged. Opening the game can load your existing v0.4 or v0.5 save.
Resting at a shrine replaces the same single save slot.

The new player animation renderer uses vector shapes and keyed poses.
The 103 frames per character include climbing. Use F2 to compare the
first twelve moves. The enemies, props, HUD and some platform details
still use older assets. The game is silent.
Developers can rebuild the artwork with Node.js and Inkscape using
node source/illustrate.js from this directory. Run the illustrated
atlas check after import with godot --headless --script test_ink.gd.

0.6.1   NIGHTFALL
The illustrated style is on by default. The region atlas, both chapel
realms and the underground views have darker lighting. The cast viewer
uses the same rose window scene in each realm. Press F2 to see both
characters together and use the left and right keys to change animations.
This is a visual revision. Existing saves load from the same local slot.

0.7   PAINTED CHARACTERS
The default protagonists now use caelen-cels.png and elara-cels.png.
F2 shows the exact same drawings enlarged. F3 toggles the pixel art.
The two transparent sheets contain 16 generated illustrations each.
The PIVOTS and KEYS arrays in world.gd place each pose and map action
timing to held cels. The previous vector build script only affects
the archived 0.6 art. Climbing currently reuses airborne and run poses.
All actions retain their previous gameplay timing and collision bounds.
This is a limited animation pass. Some stance changes are abrupt.

0.7.1   AMBIENT MOTION
Visit First Vow and Broken Bridge in each realm. Watch the rings,
rose window, falls and sky. The underground chapel rooms have drips
and ripples. Low mist moves in every area. Ambient effects follow
the game clock and pause on the map. Collision and saves are unchanged.
Run godot --headless --script test_air.gd after importing to exercise
the room draw paths in both realms.

0.8   WEIGHT AND EVASION
Both heroes have eight illustrated running poses, with separate speeds
and acceleration. Compare them with F2 and Right. The defence pages
show the unused character at rest. F3 retains the legacy pixel option.
Caelen runs at 154 units/s. His grounded guard catches a frontal melee
attack within 0.24 seconds. A successful parry stuns for 1.32 seconds
and opens a bonus damage window. Jump over missiles.
Elara runs at 212 units/s and recovers faster from attacks and landings.
Her grounded dodge lasts 0.30 seconds and avoids damage for the first
0.20 seconds. A forward dash covers 104 units and a backstep covers 59.
The strip below her name refills in 0.58 seconds from the start of the
dodge. The other abilities and saves are shared as before.
The motion atlases add twelve drawings per character. Jumping, climbing
and some attacks still use held poses. Run test_defence.gd and
combat_test.gd with godot --headless --script after import.
