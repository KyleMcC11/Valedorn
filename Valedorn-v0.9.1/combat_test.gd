extends SceneTree
var w
func _initialize():call_deferred("check")
func press(k):
 var e=InputEventKey.new()
 e.pressed=true
 e.keycode=k
 w._input(e)
func steps(n):
 for i in n:w._physics_process(1.0/60)
func check():
 w=load("res://World.tscn").instantiate()
 root.add_child(w)
 w.set_physics_process(false)
 w.save_path="user://test04-"+str(Time.get_ticks_usec())+".json"
 w.here=Vector2i(2,6)
 w.x=235
 w.spawn_encounter()
 w.ex=280
 w.clock=0
 steps(31)
 assert(w.state=="wind")
 press(KEY_L)
 steps(18)
 assert(w.state=="stun" and w.hp==6)
 steps(10)
 press(KEY_K)
 steps(60)
 assert(w.enemy_hp==0)
 w.here=Vector2i(3,7)
 w.x=247
 w.spawn_encounter()
 steps(92)
 assert(w.bolts.size()==1)
 steps(102)
 assert(w.hp==5)
 press(KEY_F)
 assert(w.hp==6 and w.bottles==1)
 w.ghost=true
 press(KEY_E)
 assert(w.thread_seen)
 w.ghost=false
 w.x=56
 w.face=-1
 press(KEY_K)
 steps(65)
 assert(w.vault_open)
 w.move_room(Vector2i.LEFT)
 w.x=497
 press(KEY_E)
 assert(w.blessing)
 w.here=Vector2i(3,8)
 w.x=325
 w.rest()
 w.blessing=false
 w.restore_run()
 assert(w.blessing and w.bottles==3)
 DirAccess.remove_absolute(ProjectSettings.globalize_path(w.save_path))
 w.move_room(Vector2i.RIGHT)
 assert(w.foe==2)
 w.x=320
 press(KEY_E)
 assert(not w.seals.has("Plague Doctor"))
 w.hp=1
 w.immunity=0
 w.incoming(1,true)
 assert(w.clip==w.DEATH)
 steps(105)
 assert(w.here==Vector2i(3,8) and w.hp==6 and w.ghost)
 w.move_room(Vector2i.RIGHT)
 w.x=302
 w.face=1
 w.ex=352
 w.clock=0
 steps(50)
 assert(w.hp==4)
 steps(85)
 assert(w.state=="cast")
 steps(60)
 assert(w.bolts.size()>=1 or w.hp<4)
 w.enemy_hp=2
 w.immunity=1
 w.play(w.LIGHT)
 steps(40)
 assert(w.enemy_hp==0)
 press(KEY_E)
 assert(w.seals.has("Plague Doctor"))
 print("PASS: parry, counter, bolt, flask, crypt, save, revival, Doctor phases and seal")
 # Full health duel with keyboard attacks, no damage overrides.
 w.seals.clear()
 w.defeated.clear()
 w.x=300
 w.face=1
 w.ghost=false
 w.hp=6
 w.immunity=0
 w.play(w.IDLE)
 w.spawn_encounter()
 for tick in 2400:
  if w.enemy_hp==0:break
  assert(w.hp>0 and w.foe==2)
  if w.clip<w.LIGHT and w.ground:
   if w.state=="wind" and w.clock<0.155:press(KEY_L)
   elif w.state=="stun" and w.clock>0.8:press(KEY_K)
   elif w.state=="cast" and w.clock<0.14:press(KEY_SPACE)
   elif w.state=="recover" and w.clock<0.67 and w.clock>0.5:press(KEY_J)
  steps(1)
 assert(w.enemy_hp==0)
 print("Doctor defeated from full health with timed inputs")
 quit()
