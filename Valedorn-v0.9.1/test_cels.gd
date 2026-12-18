extends SceneTree
func _initialize():
 var w=load("res://World.tscn").instantiate()
 for side in 2:
  var img=w.PAINT[side].get_image()
  assert(img.has_mipmaps())
  var seen={}
  for row in 13:
   assert(w.KEYS[row].size()==(8 if row==12 else w.COUNTS[row]))
   for pose in w.KEYS[row]:
    if seen.has(pose):continue
    var p=w.PIVOTS[side][pose]
    var rect=Rect2i(p[0],p[1],p[2]-p[0],p[3]-p[1])
    assert(Rect2i(Vector2i.ZERO,img.get_size()).encloses(rect))
    assert(img.get_region(rect).get_used_rect().size.y>120)
    seen[pose]=true
  assert(seen.size()==16)
  print("Checked all 16 poses and 13 action mappings for ",side)
 w.free()
 quit()
