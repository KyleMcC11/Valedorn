extends SceneTree
func _initialize():call_deferred("check")
func check():
 var w=load("res://World.tscn").instantiate()
 root.add_child(w)
 for side in 2:
  var art=w.INK[side].get_image()
  var count=0
  for row in 13:
   for k in (8 if row==12 else w.COUNTS[row]):
    var r=art.get_region(Rect2i(w.ink_cell(row,k))).get_used_rect()
    if r.size.y<50 or r.position.x==0 or r.position.y==0 or r.end.x==384 or r.end.y==336:print("Check ",side," ",row," ",k," ",r)
    count+=1
  print(count," frames checked")
 quit()
