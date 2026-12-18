extends SceneTree
var w
func _initialize():call_deferred("check")
func key(code,down=true):
 var e=InputEventKey.new()
 e.keycode=code
 e.pressed=down
 if code in [KEY_D,KEY_S,KEY_A]:
  Input.parse_input_event(e)
  Input.flush_buffered_events()
 else:w._input(e)
func tick(n):
 for i in n:w._physics_process(1.0/60)
func setup(side):
 w.ghost=side
 w.here=w.START
 w.x=245
 w.y=294
 w.face=1
 w.ground=true
 w.v=0
 w.stride=0
 w.hp=6
 w.dodge_wait=0
 w.immunity=0
 w.pause_hit=0
 w.spawn_encounter()
 w.play(w.IDLE)
func check():
 w=load("res://World.tscn").instantiate()
 root.add_child(w)
 w.set_process_input(false)
 w.set_physics_process(false)
 for side in [false,true]:
  setup(side)
  assert(w.MOTION[int(side)].get_image().has_mipmaps())
  key(KEY_L if side else KEY_SHIFT)
  assert(w.clip==w.IDLE)
  key(KEY_D)
  tick(30)
  print("Distance after 0.5 s ",w.x-245)
  assert(w.stride==(212 if side else 154))
  key(KEY_D,false)
 for trial in 4:
  setup(false)
  key(KEY_L)
  tick(16 if trial==1 else 6)
  w.incoming(-1 if trial==2 else 1,trial!=3)
  assert(w.hp==(6 if trial==0 else 5))
  if trial==0:assert(w.state=="stun")
 setup(true)
 key(KEY_SHIFT)
 tick(6)
 w.incoming(-1,false)
 assert(w.hp==6)
 tick(12)
 assert(is_equal_approx(w.x,349.0))
 key(KEY_SHIFT)
 assert(w.clip!=w.EVADE)
 w.incoming(1,true)
 assert(w.hp==5)
 setup(true)
 key(KEY_S)
 key(KEY_SHIFT)
 key(KEY_S,false)
 tick(20)
 assert(is_equal_approx(w.x,186.0) and w.face==1)
 setup(true)
 w.here=Vector2i(3,7)
 w.spawn_encounter()
 w.bolts.append({"x":294.0,"v":-154.0,"y":272})
 key(KEY_SHIFT)
 tick(20)
 assert(w.bolts.is_empty() and w.hp==6)
 for pos in range(387,461):
  setup(true)
  w.x=pos
  key(KEY_SHIFT)
  tick(18)
  assert(w.ground,str(pos))
 print("PASS: defence restrictions, timing, backstep, projectile, recovery and stairs")
 quit()
