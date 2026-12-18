extends SceneTree
func _initialize():call_deferred("check")
func check():
 var w=load("res://World.tscn").instantiate()
 root.add_child(w)
 w.set_physics_process(false)
 for place in w.rooms:
  w.here=place
  w.x=w.width()/2.0
  for realm in [false,true]:
   w.ghost=realm
   w.t+=0.71
   w.queue_redraw()
   await process_frame
 assert(w.haze_tex!=null)
 print("Ambient layers rendered for ",w.rooms.size()," rooms in both realms")
 quit()
