extends SceneTree
func _initialize():
 call_deferred("run")
func run():
 var w=load("res://World.tscn").instantiate()
 root.add_child(w)
 w.set_physics_process(false)
 var e=InputEventKey.new()
 e.pressed=true
 e.keycode=KEY_SPACE
 var jumps=0
 for p in w.rooms:
  w.here=p
  w.y=294
  w.x=257
  w.ground=true
  w.v=0
  for side in [false,true]:
   w.ghost=side
   w.queue_redraw()
   await process_frame
  var n=w.rooms[p][1]
  w.ghost=false
  if n=="Reliquary":
   w.x=320
   w.move_room(Vector2i.RIGHT)
   assert(w.here==p)
   w.ghost=true
   w.interact()
   w.ghost=false
   for i in 3:w.interact()
   assert(w.solved.has(n))
  if n=="Sluice":
   w.x=250
   w.ghost=true
   w.interact()
   w.x=760
   w.ghost=false
   w.interact()
   assert(w.solved.has(n))
  if n=="Tree of Vows":w.interact()
  for j in range(1,w.steps()+1):
   var target=260 if j%2 else 369
   if j==w.steps():target=265
   w._input(e)
   for tick in 60:
    w.x=move_toward(w.x,target,173.0/60)
    if tick==24:w.ghost=j%2==1
    w._physics_process(1.0/60)
    if w.ground:break
   assert(w.y==294-j*58,n+str(j))
   jumps+=1
  if n=="Tree of Vows":
   w.x=138
   w.ghost=true
   w.interact()
   assert(w.solved.has(n))
 w.atlas=true
 w.queue_redraw()
 await process_frame
 print(jumps," tested jumps, puzzles ",w.solved)
 quit()
