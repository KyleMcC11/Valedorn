extends SceneTree
func _initialize():call_deferred("run")
func run():
 var w=load("res://World.tscn").instantiate()
 root.add_child(w)
 w.set_physics_process(false)
 for k in 2:
  w.ghost=k==1
  for p in [Vector2i(0,6),Vector2i(1,6)]:
   w.here=p
   var start=452 if p.x==0 else 36
   w.y=294 if p.x==0 else 246
   for j in 108:
    w.x=start+3*mini(j,107-j)
    w._physics_process(1.0/60)
    assert(w.ground)
    if j==53:assert(w.y==(246 if p.x==0 else 294))
   assert(w.y==(294 if p.x==0 else 246))
  w.here=Vector2i(2,6)
  w.move_room(Vector2i.DOWN)
  assert(w.here==Vector2i(2,7))
  var e=InputEventKey.new()
  e.pressed=true
  for direction in [1,-1]:
   e.keycode=KEY_DOWN if direction==1 else KEY_UP
   w._input(e)
   assert(w.climbing)
   for tick in 220:
    if w.climbing:w.climb_tick(direction,1.0/60)
   assert(w.ground and not w.climbing)
   assert(w.y==(294 if direction==1 else w.high()))
  w.move_room(Vector2i.UP)
  assert(w.here==Vector2i(2,6))
 print("Both realms passed stairs and ladder round trips")
 quit()
