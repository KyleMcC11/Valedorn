extends SceneTree
func _initialize():call_deferred("check")
func check():
 var w=load("res://World.tscn").instantiate()
 root.add_child(w)
 var event=InputEventKey.new()
 event.keycode=KEY_F3
 event.pressed=true
 for side in 2:
  var a=w.CAST[side].get_image()
  var b=w.BASE_CAST[side].get_image()
  assert(a.get_height()==b.get_height()+(112 if side==0 else 0))
  a=a.get_region(Rect2i(Vector2i.ZERO,b.get_size()))
  var old=BitMap.new()
  var current=BitMap.new()
  old.create_from_image_alpha(b)
  current.create_from_image_alpha(a)
  assert(old.get_true_bit_count()==current.get_true_bit_count())
  for j in a.get_height():
   for i in a.get_width():
    assert(old.get_bit(i,j)==current.get_bit(i,j))
 w._input(event)
 assert(w.original_ink)
 w._input(event)
 assert(not w.original_ink)
 print("Original silhouettes match pixel for pixel. F3 passed.")
 quit()
