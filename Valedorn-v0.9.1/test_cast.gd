extends SceneTree
func _initialize():
 call_deferred("check")
func check():
 var w=load("res://World.tscn").instantiate()
 root.add_child(w)
 w.set_physics_process(false)
 var key=InputEventKey.new()
 key.pressed=true
 for who in [false,true]:
  w.ghost=who
  var sheet=w.CAST[int(who)].get_image()
  for i in w.COUNTS.size():
   for f in w.COUNTS[i]:
    var r=sheet.get_region(Rect2i(f*128,i*112,128,112)).get_used_rect()
    assert(r.size.y>10)
    if r.position.y==0:print("top edge ",who," ",i," ",f)
  for attack in [KEY_J,KEY_K]:
   w.play(w.IDLE)
   w.shattered.clear()
   w.fragments.clear()
   w.x=388
   w.y=294
   w.face=1
   w.ground=true
   key.keycode=attack
   w._input(key)
   for tick in 65:w._physics_process(1.0/60)
   assert(w.shattered.has(w.here))
   key.keycode=KEY_E
   w._input(key)
   assert(w.memories.has("First Vow"))
  for action in [KEY_L,KEY_SHIFT]:
   key.keycode=action
   w._input(key)
   for tick in 100:w._physics_process(1.0/60)
   assert(w.clip==w.IDLE)
  assert(w.ghost==who)
 w.here=Vector2i(2,7)
 w.x=608
 w.face=1
 w.ground=true
 w.y=294
 w.play(w.HEAVY)
 assert(not w.link(w.here,w.here+Vector2i.RIGHT))
 for tick in 60:w._physics_process(1.0/60)
 assert(w.link(w.here,w.here+Vector2i.RIGHT))
 key.keycode=KEY_F2
 w._input(key)
 assert(w.gallery)
 key.keycode=KEY_RIGHT
 for i in 12:
  w._input(key)
  w._physics_process(0.2)
  await process_frame
 assert(w.sequence==0)
 print("Both characters passed sprite, urn, memory, action and exchange checks")
 quit()
