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
  var atlas=w.FLOW[int(side)].get_image()
  assert(atlas.has_mipmaps())
  for p in w.ANCHORS[int(side)]:
   var src=Rect2i(p[0],p[1],p[2]-p[0],p[3]-p[1])
   assert(atlas.get_region(src).get_used_rect().size.y>130)
  var poses={}
  key(KEY_D)
  for i in 60:
   tick(1)
   poses[w.frame()]=true
   assert(w.frame()<12)
  assert(poses.size()==12)
  key(KEY_D,false)
  key(KEY_A)
  tick(1)
  assert(w.face==-1 and w.pivot_time>0)
  tick(12)
  assert(w.pivot_time==0 and w.stride<0)
  key(KEY_A,false)
  tick(14)
  assert(w.stride==0 and w.clip==w.IDLE)
  setup(side)
  w.x=451
  key(KEY_D)
  var dy=0.0
  var last=w.feet().y
  for j in 60:
   tick(1)
   dy=maxf(dy,abs(last-w.feet().y))
   last=w.feet().y
   assert(w.ground)
  key(KEY_D,false)
  print("Largest stair change ",dy)
  assert(dy<1.5)
  setup(side)
  key(KEY_K)
  while w.clip==w.HEAVY and w.COUNTS[w.HEAVY]/w.speed()-w.age>0.115:tick(1)
  key(KEY_SPACE)
  assert(w.buffered==KEY_SPACE)
  tick(12)
  assert(w.v<0 and w.buffered==0)
  tick(60)
  assert(w.ground)
  w.gallery=true
  for j in 12:
   w.sequence=j
   w.gallery_time=0.12
   w.queue_redraw()
   await process_frame
  w.gallery=false
 print("Both movement sets, stair height, reversals, recovery and gallery passed")
 quit()
