extends Node2D
const BG=preload("res://lands.png")

const Z=["Forgotten Chapel","Sanctuary","Weeping Parish","Crimson Citadel","Starving Kingdom","Cathedral of Silence","Cradle of Sin"]
const C=["bba4a0","ebb86e","77b69f","d26e60","c8ad61","90a8dc","c68acb"]
const GOLD=Color("ffda94")
const ICE=Color("a5edff")
const DARK=Color("11111c")
const START=Vector2i(0,6)
const DIR=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]
var rooms={}
var seen={}
var seals={}
var here=START
var ghost=false
var atlas=false
var x=65.0
var y=294.0
var v=0.0
var face=1
var ground=true
var t=0.0
var msg=""
var delay=0.0
var won=false

func row(z,j,i,names):
 for n in names.split("|"):
  rooms[Vector2i(i,j)]=[z,n]
  i+=1

func _ready():
 texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
 row(6,0,5,"Thorn Choir|Vaelith|Black Sun")
 row(6,1,6,"Last Thread")
 row(5,2,4,"West Spire|Choir Loft|Death|Empty Organ|East Spire")
 row(5,3,3,"Pilgrim Gate|Vigil|Gravekeeper|Silent Nave|Ossuary|Vespers|Ash Gate")
 row(3,3,1,"War|Red Keep")
 row(4,3,10,"Golden Court|Famine")
 row(3,4,0,"Iron Foundry|Siege Lift|Headless General")
 row(4,4,10,"Hollow King|Granary|Dry Mill")
 row(3,5,0,"Cinder Well|Barracks|Outer Wall|Watchfire")
 row(1,5,5,"Belfry|Bell Tower|Archives")
 row(4,5,9,"Hayloft|Wheat Road|Tithe House|Wind Farm")
 row(0,6,0,"First Vow|Broken Bridge|Reliquary|Old Steps")
 row(1,6,4,"West Walk|Smithy|Tree of Vows|Well|East Walk")
 row(4,6,9,"Dust Gate|Empty Market")
 row(0,7,2,"Undercrypt|Burial Vault")
 row(2,7,5,"Sick Ward|Hospice|Sluice|Canal")
 row(2,8,3,"Floodgate|Plague Doctor|Infirmary|Lower Ward|Drain|Pestilence")
 seen[here]=true
 say("Walk right to the bridge. Press Q to cross as Elara.")
 if "--test" in OS.get_cmdline_user_args():
  check_routes()
 elif not OS.has_feature("dedicated_server") and Array(OS.get_cmdline_args()).all(func(arg):return not arg.ends_with(".gd")):
  restore_run()

func say(s):
 msg=s
 delay=3.6

func gate(a,b):
 var za=rooms[a][0]
 var zb=rooms[b][0]
 if za==zb:return ""
 if 6 in [za,zb]:return "Death"
 if 5 in [za,zb]:return "War + Famine"
 if 3 in [za,zb] or 4 in [za,zb]:return "Pestilence"
 return ""

func locked(a,b):
 var g=gate(a,b)
 return g!="" and (not seals.has(g) if g!="War + Famine" else not (seals.has("War") and seals.has("Famine")))

func move_room(d):
 var b=here+d
 if not link(here,b) or clip==DEATH:return
 var n=rooms[here][1]
 if d==Vector2i.UP and n=="Tree of Vows" and not solved.has(n):return
 if d==Vector2i.RIGHT and n in ["Reliquary","Sluice"] and not solved.has(n):
  say("The eastern seal holds. Inspect the mechanism with E.")
  return
 if locked(here,b):
  say("Seal required  /  "+gate(here,b))
  return
 fragments.clear()
 here=b
 seen[here]=true
 x=28 if d.x==1 else (width()-28 if d.x==-1 else (width()-138 if d.y==-1 else 138))
 y=high() if d.y==1 else 294
 if (b==START and d.x==-1) or (b==Vector2i(1,6) and d.x==1):y=246
 climbing=false
 v=0
 ground=true
 delay=0
 spawn_encounter()
 if foe==0:say("Hollow Pilgrim   /   Face the sickle as Caelen. Tap L before impact.")
 if foe==1:say("Veiled Sister   /   Jump the flame or dash through as Elara.")
 if foe==2:say("The Plague Doctor   /   Parry the cane. Jump the lantern fire.")

func kind(p):
 var n=rooms[p][1]
 if n in ["Pestilence","War","Famine","Death","Vaelith"]:return 2
 if n in ["Gravekeeper","Hollow King","Plague Doctor","Headless General"]:return 1
 return 0

# Room profiles. Ground is y=294, towers build upward into negative y.
const HALLS={"Broken Bridge":1344,"West Walk":1100,"Outer Wall":1200,"Wheat Road":1450,"Choir Loft":1050,"Canal":1250,"East Walk":1050,"Lower Ward":1120,"Thorn Choir":1020,"Barracks":1170,"Sluice":1100}
const TOWERS={"Old Steps":6,"Siege Lift":10,"Granary":8,"Tree of Vows":8,"Vigil":6,"Vespers":8,"Last Thread":10,"Hospice":6,"Undercrypt":6,"Silent Nave":8}
const WALLS=["Smithy:Belfry","Well:Archives","Sick Ward:Infirmary","Undercrypt:Burial Vault","Outer Wall:Headless General","Wheat Road:Hollow King","Empty Market:Wheat Road","Granary:Golden Court","Lower Ward:Drain","Gravekeeper:Choir Loft","Ossuary:Empty Organ","Infirmary:Lower Ward","Wind Farm:Dry Mill","Red Keep:Headless General"]
var vault_open=false
var solved={}
var wheel=0
var clue=false
var released=false
var bell=false
func link(a,b):
 if not rooms.has(b):return false
 var u=rooms[a][1]
 var w=rooms[b][1]
 if vault_open and u in ["Undercrypt","Burial Vault"] and w in ["Undercrypt","Burial Vault"]:return true
 return not (u+":"+w in WALLS or w+":"+u in WALLS)

func width():
 return HALLS.get(rooms[here][1],640)

func steps():
 return TOWERS.get(rooms[here][1],0)

func high():
 return 294-steps()*58

func bridge(p):
 if rooms[p][1] in FOES or rooms[p][1] in REST:return -1
 if rooms[p][1] in TOWERS or rooms[p][1] in HALLS or rooms[p][1]=="Reliquary":return -1
 if p==Vector2i(1,6):return 1
 if kind(p) or p==START or p==Vector2i(6,6):return -1
 var h=(p.x*7+p.y*3)%5
 return h if h<=1 else -1

func platforms():
 var n=rooms[here][1]
 if n=="First Vow":
  var floor_path=[[0,460,294],[580,640,246]]
  for i in 12:floor_path.append([460+i*10,470+i*10,290-i*4])
  return floor_path
 if n=="Broken Bridge":
  var span=[[0,61,246],[191,260,294],[572,772,294],[1084,1344,294]]
  for i in 13:span.append([61+i*10,71+i*10,246+i*4])
  span.append([260,572,294] if ghost else [772,1084,294])
  return span
 if steps():
  var tower=[[0,640,294]]
  for j in range(1,steps()+1):
   var l=205 if j%2 else 325
   var side=-1 if j%3==0 else j%2
   if n=="Tree of Vows" and not bell and j<steps():continue
   if j==steps():tower.append([64,330,high()])
   elif side<0 or side==int(ghost):tower.append([l,l+105,294-j*58])
  return tower
 if n=="Sluice":return [[0,width(),294]]
 if width()>640:
  var a=[[0,260,294]]
  var m=(width()-200)/2.0
  a.append([m,m+200,294])
  a.append([width()-260,width(),294])
  if n in ["Outer Wall","Wheat Road","Canal","Choir Loft"]:
   var start=260 if ghost else m+200
   var end=m if ghost else width()-260
   var span=(end-start)/3.0
   for i in 3:
    a.append([start+i*span,start+(i+1)*span,246 if i!=1 else 199])
  elif ghost:a.append([260,m,294])
  else:a.append([m+200,width()-260,294])
  return a
 var k=bridge(here)
 if k>=0:
  var r=[[0,215,294],[425,640,294]]
  if int(ghost)==k:r.append([215,425,294])
  return r
 var a=[[0,640,294]]
 if not kind(here) and here!=START and n not in FOES:
  var l=180+(here.x*29+here.y*11)%90
  a.append([l,l+85,235])
  a.append([l+109,l+205,182 if ghost else 219])
 return a

func interact():
 var n=rooms[here][1]
 if solved.has(n):return
 if n=="Reliquary" and abs(x-320)<58:
  if ghost:
   clue=true
   say("Elara reads the vow: the third moon opens the east.")
  elif not clue:say("Worn letters. Only the dead remember the vow.")
  else:
   wheel+=1
   say("Moon "+str(wheel)+" of 4")
   if wheel==3:
    solved[n]=true
    say("The eastern seal breaks.")
 if n=="Sluice":
  if abs(x-250)<55 and ghost:
   released=true
   say("The drowned keeper releases the wheel to the living.")
  if abs(x-760)<55 and not ghost:
   if released:
    solved[n]=true
    say("The canal drains. The east passage opens.")
   else:say("A spirit binds the wheel. Search west.")
 if n=="Tree of Vows":
  if abs(x-265)<55 and not ghost:
   bell=true
   say("The bell wakes the spirit stair. Jump, then switch above each ledge.")
  if abs(x-138)<55 and abs(y-high())<15 and ghost and bell:
   solved[n]=true
   say("The bell answers. The upper passage opens.")

var original_ink=false
const BASE_CAST=[preload('res://original/caelen.png'),preload('res://original/elara.png')]

func _input(e):
 if not e is InputEventKey or e.echo:return
 if not e.pressed:
  if e.keycode in [KEY_SPACE,KEY_W] and not book and not gallery and not atlas and clip==RISE and v< -175:v=-175
  return
 if book:
  book_key(e.keycode)
  return
 if e.keycode==KEY_T and not gallery and not atlas and clip!=DEATH:
  book=true
  focus_id=2 if ghost else 0
  return
 if e.keycode==KEY_F1:
  help=not help
  return
 if e.keycode==KEY_F3:
  original_ink=not original_ink
  say("Pixel characters" if original_ink else "Illustrated characters")
  return
 if e.keycode==KEY_F2:
  gallery=not gallery
  gallery_time=0
  return
 if gallery:
  if e.keycode==KEY_ESCAPE:gallery=false
  if e.keycode==KEY_RIGHT:sequence=(sequence+1)%12
  if e.keycode==KEY_LEFT:sequence=(sequence+11)%12
  gallery_time=0
  return
 if e.keycode in [KEY_M,KEY_TAB,KEY_ESCAPE]:
  atlas=not atlas if e.keycode!=KEY_ESCAPE else false
  return
 if atlas or clip==DEATH:return
 if here==Vector2i(2,7) and abs(x-139)<19:
  if (e.keycode==KEY_UP and y>high()+1) or (e.keycode==KEY_DOWN and y<293):
   if clip>=LIGHT:return
   stride=0
   climbing=true
   x=139
   v=0
   ground=false
   play(IDLE)
   return
 if climbing:
  if e.keycode in [KEY_SPACE,KEY_W,KEY_A,KEY_D,KEY_LEFT,KEY_RIGHT]:
   climbing=false
   ground=true
  else:return
 if e.keycode==KEY_F and hp<6 and bottles>0 and clip<LIGHT:
  bottles-=1
  hp=mini(6,hp+3)
  say("A draught of amber. Three wounds close.")
  return
 if plunging:return
 if clip==LIGHT and e.keycode==KEY_J and combo<2:
  chained=true
  return
 if clip in [HEAVY,LIGHT,PARRY,EVADE] and e.keycode in [KEY_SPACE,KEY_W,KEY_J,KEY_K,KEY_SHIFT,KEY_L,KEY_U,KEY_I]:
  if COUNTS[clip]/speed()-age<=0.135:
   buffered=e.keycode
   remaining=0.15
  return
 if clip in [HURT,HEAVY,LIGHT,PARRY,EVADE]:return
 if e.keycode in [KEY_U,KEY_I] and clip<LIGHT:
  invoke(e.keycode==KEY_I)
  return
 if casting>0.14 and e.keycode in [KEY_J,KEY_K]:return
 match e.keycode:
  KEY_Q:
   casting=0
   ghost=not ghost
   play(SHIFT)
   delay=0
  KEY_J,KEY_K,KEY_L,KEY_SHIFT:
   if clip>=LIGHT:return
   if not ground:
    if e.keycode==KEY_K and not ghost:
     plunging=true
     grace=0
     v=570
     play(FALL)
     return
    if e.keycode==KEY_SHIFT and ghost and 3 in learned and not air_used and dodge_wait<=0:
     air_used=true
     v=0
    elif e.keycode!=KEY_J:return
   if e.keycode==KEY_L and ghost:return
   if e.keycode==KEY_SHIFT and (not ghost or dodge_wait>0):return
   var dir=axis()
   if dir:face=dir
   if e.keycode==KEY_SHIFT:
    backstep=Input.is_key_pressed(KEY_S)
    dodge_wait=DODGE_RECOVERY
   if ground or e.keycode!=KEY_J:stride=0
   deflect=0
   play({KEY_J:LIGHT,KEY_K:HEAVY,KEY_L:PARRY,KEY_SHIFT:EVADE}[e.keycode])
  KEY_SPACE,KEY_W:
   try_jump()
  KEY_UP:
   if abs(x-138)<42 and abs(y-high())<18:
    if rooms[here][1]=="Tree of Vows" and not solved.has("Tree of Vows"):say("Elara must answer the bell with E.")
    else:move_room(Vector2i.UP)
  KEY_DOWN:
   if abs(x-width()+138)<42 and abs(y-294)<18:move_room(Vector2i.DOWN)
  KEY_E:
   if rooms[here][1] in REST and abs(x-REST[rooms[here][1]])<45 and abs(y-294)<16:
    rest()
    return
   if rooms[here][1]=="Plague Doctor" and enemy_hp>0:
    say("His lantern feeds the plague. Break his guard.")
    return
   if here==Vector2i(3,7) and abs(x-247)<38 and abs(y-294)<16:
    if ghost:
     thread_seen=true
     say("Elara   /   Follow the red thread west. Split the mortar with K.")
    else:say("Two rings, one empty niche. The dead remember what was buried.")
    return
   if here==Vector2i(2,7) and abs(x-497)<33 and abs(y-294)<16 and not blessing:
    if ghost or not thread_seen or not vault_open:
     say("A hollow in the wall. Seek the twin rings in the Burial Vault.")
    else:
     blessing=true
     bottles+=1
     say("Third vessel recovered. Rest at a shrine to save the blessing.")
    return
   interact()
   var place=rooms[here][1]
   if place in SHRINES and shattered.has(here) and abs(x-pot_x())<49 and abs(y-294)<20:
    memories[place]=true
    say(SHRINES[place])
   if abs(x-320)<48 and kind(here):
    var n=rooms[here][1]
    seals[n]=true
    if n=="Vaelith":won=true
    say("The curse is broken. Both rings fall silent." if won else "Claimed  /  "+n)
  KEY_R:
   if enemy_hp>0:return
   stride=0
   x=65
   y=294
   v=0
   play(IDLE)

func _physics_process(dt):
 queue_redraw()
 if book:return
 if gallery:
  gallery_time+=dt
  return
 if atlas:return
 prior=feet()
 prior_cam=camera_pos
 prior_room=here
 if pause_hit>0:
  pause_hit-=dt
  return
 t+=dt
 magic_step(dt)
 jump_queue=maxf(0,jump_queue-dt)
 grace=maxf(0,grace-dt)
 walking=Input.is_key_pressed(KEY_CTRL)
 for f in fragments:
  f[0]+=f[2]*dt
  f[1]+=f[3]*dt
  f[3]+=480*dt
 while fragments.size() and fragments[0][1]>294:fragments.pop_front()
 delay-=dt
 dodge_wait=maxf(0,dodge_wait-dt)
 deflect=maxf(0,deflect-dt)
 try_pending(dt)
 var dx=axis()
 step_transition(dt,dx)
 if climbing:
  var climb_dir=int(Input.is_key_pressed(KEY_DOWN))-int(Input.is_key_pressed(KEY_UP))
  climb_tick(climb_dir,dt)
  follow(dt)
  return
 var was_ground=ground
 travel(dt,dx)
 var n=rooms[here][1]
 if n in ["Reliquary","Sluice"] and not solved.has(n):
  x=minf(x,width()-88)
 if x<8 or x>width()-8:
  var d=Vector2i.LEFT if x<8 else Vector2i.RIGHT
  x=clampf(x,8,width()-8)
  move_room(d)
 if was_ground and v>=0 and rooms[here][1] in ["First Vow","Broken Bridge"]:
  for floor_part in platforms():
   if x>=floor_part[0] and x<floor_part[1] and abs(y-floor_part[2])<=(8 if clip==EVADE else 4):
    y=floor_part[2]
    break
 if clip!=EVADE or not air_used:v+=810*dt
 var ny=y+v*dt
 ground=false
 for p in platforms():
  if x>=p[0] and x<=p[1] and y<=p[2] and ny>=p[2]:
   ny=p[2]
   v=0
   ground=true
 y=ny
 if ground:
  second_used=false
  air_used=false
  if plunging:
   plunging=false
   nova(Vector2(x,y-18),108 if 5 in learned else 62,5 if 1 in learned else 4,true)
  if jump_queue>0 and clip<LIGHT:leap()
 elif was_ground and not plunging:grace=0.095
 follow(dt)
 animate(dt,dx,was_ground)
 encounter_step(dt)
 if y>390:
  plunging=false
  x=160 if x<width()/2 else width()-160
  y=282 if n=="Broken Bridge" and x==160 else 294
  v=0
  say("Q   /   Exchange realms to restore the crossing.")

func label(s,px,py,size=11,col=GOLD):
 var f=ThemeDB.fallback_font
 var w=f.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,size).x
 var pos=Vector2(round(px-w/2),py)
 draw_string(f,pos+Vector2(1,1),s,HORIZONTAL_ALIGNMENT_LEFT,-1,size,Color.BLACK)
 draw_string(f,pos,s,HORIZONTAL_ALIGNMENT_LEFT,-1,size,col)

func box(a,b,w,h,c):
 draw_rect(Rect2(a,b,w,h),c)

func point(p):
 return Vector2(50+p.x*45,61+p.y*26)

func chart():
 box(0,0,640,360,Color("10111af9"))
 label("V A L E D O R N",320,22,16)
 label(str(rooms.size())+" rooms   /   "+str(seen.size())+" visited   /   "+("Realm of the Dead" if ghost else "Mortal Realm")+"   /   M to return",320,39,10,Color.WHITE)
 for p in rooms:
  for d in [Vector2i.RIGHT,Vector2i.DOWN]:
   if link(p,p+d):
    draw_line(point(p),point(p+d),Color("fc6856") if locked(p,p+d) else Color("928675"),3)
 for p in rooms:
  var q=point(p)
  var c=Color(C[rooms[p][0]])
  var name_on_map=rooms[p][1]
  var half=Vector2(9,12) if name_on_map in TOWERS else (Vector2(21,7) if name_on_map in HALLS else Vector2(15,9))
  var r=Rect2(q-half,half*2)
  draw_rect(r,c.darkened(0.36 if seen.has(p) else 0.76))
  draw_rect(r,Color.WHITE if p==here else c,false,2 if p==here else 1)
  var mark=["","!","B"][kind(p)]
  if bridge(p)>=0:mark="S" if bridge(p) else "M"
  if seals.has(rooms[p][1]):mark="+"
  if name_on_map in REST:mark="R"
  if name_on_map in ["Tree of Vows","Sluice","Reliquary"]:mark="+" if solved.has(name_on_map) else "?"
  if p==here:mark="@"
  label(mark,q.x,q.y+4,11,Color.WHITE)
 for i in 7:
  label(Z[i],(80+160*i) if i<4 else (110+210*(i-4)),292 if i<4 else 308,11,Color(C[i]))
 label("@  You     B  Boss     !  Miniboss     +  Claimed     S / M  Bridges     ?  Puzzle    R  Rest",320,330,10,Color.WHITE)
 label(rooms[here][1]+"    /    "+str(seals.size())+" of 9 altars",320,349,11)

func _draw():
 if book:
  show_book()
  return
 if gallery:
  show_cast()
  return
 if atlas:
  chart()
  return
 var z=rooms[here][0]
 var n=rooms[here][1]
 var id=z
 if n=="Plague Doctor":id=2
 if n in ["Ossuary","Undercrypt","Burial Vault","Lower Ward","Drain"]:id=7
 if n in ["Broken Bridge","West Walk","East Walk","Outer Wall","Old Steps"]:id=8
 if last_place!=here:follow(0)
 var body=feet()
 var mix_ratio=render_fraction if prior_room==here and prior.distance_to(body)<45 else 1.0
 var cam=prior_cam.lerp(camera_pos,mix_ratio)
 body=prior.lerp(body,mix_ratio)
 if z==0:
  chapel_view(n,cam)
 else:
  var cell=BG.get_size()/3
  var off=Vector2(id%3,floor(id/3.0))*cell
  var crop=Vector2(387,218)
  draw_texture_rect_region(BG,Rect2(0,0,640,360),Rect2(off+Vector2(24-x/80,65+(here.x*35+here.y*13)%43+maxf(0,294-y)/12),crop),Color("88a6ef") if ghost else Color.WHITE)
  box(0,0,640,360,Color("130f3831") if ghost else Color("170f231d"))
  atmosphere(cam,z)
  zone_details(z,cam)
 # Fade the frame edges behind the playable surfaces.
 for band in 18:
  var shade=hue(Color("090919"),0.034*(1.0-band/20.0))
  box(0,0,97-band*5,360,shade)
  box(543+band*5,0,97-band*5,360,shade)
  box(0,0,640,56-band*3,shade)
 if n in ["Broken Bridge","Old Steps","Outer Wall","Watchfire","West Walk","East Walk"] and not ghost:
  for j in 48:
   var a=Vector2(fposmod(139*j-52*t-cam.x*0.48,660),fposmod(97*j+(175+j%6*8)*t,370))
   draw_line(a,a+Vector2(-2,8),Color("cdc7e328"),0.7)
 if n=="Plague Doctor":quarantine()
 draw_set_transform(-cam)
 if z==0:architecture(n)
 if steps() and z!=0:
  for j in range(1,steps()):
   var l=205 if j%2 else 325
   var col=ICE if j%2 else GOLD
   if j%3==0:col=Color.WHITE
   draw_dashed_line(Vector2(l,294-j*58),Vector2(l+105,294-j*58),col,2,5)
  label("Blue  /  Elara     Gold  /  Caelen     White  /  Both",320,100,10,Color.WHITE)
 if width()>640 and n!="Sluice" and z!=0:
  var m=(width()-200)/2.0
  draw_dashed_line(Vector2(260,297),Vector2(m,297),ICE,2,5)
  draw_dashed_line(Vector2(m+200,297),Vector2(width()-260,297),GOLD,2,5)
  label("Elara",240,242,12,ICE)
  label("Caelen",width()-240,242)
  label("Q   /   Exchange here",width()/2,211)
  if n in ["Outer Wall","Wheat Road","Canal","Choir Loft"]:label("Jump the steps",width()/2,232,10,Color.WHITE)
 if n in ["Reliquary","Sluice"] and not solved.has(n):
  for j in 5:box(width()-80+j*5,35,2,259,Color("ba674a"))
  if n=="Reliquary":device(320,294,"Read inscription" if ghost else "Turn dial  "+str(wheel),ghost)
  else:
   device(250,294,"Keeper freed" if released else "Free keeper",true)
   device(760,294,"Turn sluice",false)
 if n=="Tree of Vows" and not solved.has(n):
  if not bell:device(265,294,"Ring bell",false)
  device(138,high(),"Answer bell",true)
 if z!=0:
  for p in platforms():ledge(p,z)
 elif n=="Broken Bridge" and abs(x-672)<90:label("Q   Exchange",672,209)
 elif n=="Old Steps" and y>257:label("Blue   Elara     Gold   Caelen",320,137,10)
 elif n=="Undercrypt" and abs(x-139)<48 and not climbing and y>260:label("↑   Climb",139,215)
 decor()
 for i in 4:
  var d=DIR[i]
  if link(here,here+d):
   var xx=[15,width()-15,138,width()-138][i]
   var yy=high() if i==2 else 294
   var c=Color.SALMON if locked(here,here+d) else GOLD
   if z==0:
    if (n=="First Vow" and i==1) or (n=="Broken Bridge" and i==0):yy=246
    doorway(i,xx,yy,c)
   else:
    box(xx-10,yy-26,20,25,DARK)
    label(["<",">","↑","↓"][i],xx,yy-8,16,c)
   if abs(x-xx)<42 and i>=2:label(rooms[here+d][1],xx,yy-66,11,c)
 if kind(here) and enemy_hp<=0:
  box(301,284,38,10,DARK)
  box(309,265,22,21,DARK)
  box(305,264,30,3,GOLD)
  draw_arc(Vector2(320,243+sin(t*2)*3),10,0,TAU,30,ICE if seals.has(n) else GOLD,2)
  label("Claimed" if seals.has(n) else "E   /   Claim "+n,320,205)
 if bridge(here)>=0 and int(ghost)!=bridge(here):label("Q   /   Shift",320,288,12,ICE)
 crypt_details()
 draw_encounter(cam)
 draw_magic()
 draw_set_transform(body-cam,0,Vector2(face,1))
 # Keep the immediate silhouette distinct from dark walls.
 for r in 9:
  draw_circle(Vector2(6,-25),50-4*r,hue(ICE if ghost else GOLD,0.012))
 hero()
 draw_set_transform(Vector2.ZERO)
 overlay(n,z)

func check_routes():
 var reach={START:true}
 for step in 80:
  for p in reach.keys():
   if kind(p):seals[rooms[p][1]]=true
   for d in DIR:
    if link(p,p+d) and not locked(p,p+d):reach[p+d]=true
 print("Reached ",reach.size()," / ",rooms.size(),"   altars ",seals.size())
 get_tree().quit(0 if reach.size()==rooms.size() and seals.size()==9 else 1)

func device(px,py,title,spirit):
 var col=ICE if spirit else GOLD
 if "bell" in title:
  var by=py-36
  for k in [-14,14]:
   box(px+k-1,by-17,3,53,DARK)
   box(px+k-1,by-17,1,51,Color("95644a"))
  box(px-17,by-18,35,4,Color("644331"))
  box(px-17,by-18,35,1,col)
  box(px-1,by-14,3,9,GOLD)
  draw_circle(Vector2(px,by+12),3,col)
  for j in range(17):
   var w=4+round(sqrt(j))+maxi(0,j-12)
   box(px-w,by-7+j,w*2,1,Color("553731"))
   box(px-w+1,by-7+j,w,1,Color("b18046"))
   box(px-w+3,by-7+j,2,1,col)
  box(px-12,by+9,24,2,col)
  label(("E   " if ghost==spirit else "Q   ")+title,px,py-66,11,col)
  return
 var centre=Vector2(px,py-30)
 draw_texture_rect_region(WORK,Rect2(px-15,py-16,30,16),Rect2(240,154,165,110))
 draw_circle(centre,21,Color("251917"))
 for index in 4:
  draw_arc(centre,[20,18,15,8][index],0,TAU,36,[Color("865330"),col,Color("734424"),col][index],1)
 for j in 12:
  var axis=Vector2.RIGHT.rotated(j*PI/6+wheel*PI/2)
  draw_line(centre+axis*10,centre+axis*17,Color("a66d3c"),2)
  draw_circle(centre+axis*18,1,col)
 draw_line(centre,centre+Vector2.UP.rotated(wheel*PI/2)*16,col,2)
 draw_circle(centre,4,Color("c7955c"))
 draw_circle(centre,2,col)
 label(("E   " if ghost==spirit else "Q   ")+title,px,py-72,11,col)
const STONE=preload("res://terrain.png")
var shattered={}
var fragments=[]
var memories={}
const SHRINES={"First Vow":"We carved our names beneath the chapel steps.","West Walk":"You tied the loose strap of my sword with red silk.","Granary":"Our last harvest tasted of smoke.","Vigil":"I remember your voice before I remember my own."}

func hue(c,alpha):
 return Color(c,alpha)

func lantern(px,py,c,seed_id):
 var f=sin(t*10+seed_id)+0.6*sin(t*17+px)
 var tip=Vector2(px+sin(t*6+px)*0.7,py+f*0.45)
 veil(tip,Vector2(23,28),c,0.24+0.05*f)
 veil(tip,Vector2(10,12),c,0.49+0.08*f)
 box(px-1,py-2,3,5,c)
 box(px,py-4+round(f),1,5,Color("fff9d9"))

# A soft falloff shared by light bloom, vapour and spray. One upload per scene.
var haze_tex
func veil(at,radii,colour,opacity):
 if haze_tex==null:
  var image=Image.create(128,128,false,Image.FORMAT_RGBA8)
  for j in 128:
   for i in 128:
    var d=Vector2(i-63.5,j-63.5).length()/63.5
    image.set_pixel(i,j,Color(1,1,1,pow(maxf(0,1-d*d),3)))
  haze_tex=ImageTexture.create_from_image(image)
 draw_texture_rect(haze_tex,Rect2(at-radii,radii*2),false,hue(colour,opacity))

func vapour(cam,z):
 var cool=ICE if ghost else Color(["e3bbae","e9c1a6","b8dbcb","f09869","e5cb91","b5c5dd","d791a0"][z])
 for i in 10:
  var flow=1 if i<6 else -1
  var px=fposmod(133*i+here.x*91+flow*t*(5+i%4)-cam.x*(0.09 if i<6 else 0.23),1024)-192
  var py=223+29*sin(i*23+t*0.27)+i*3
  veil(Vector2(px,py),Vector2(146+22*cos(i+t*0.25),19+7*sin(t*0.4+i)),cool,0.091 if ghost else 0.069)

func night_moth(anchor,i):
 var phase=t*(1.25+i*0.18)+i*2.1
 var p=anchor+Vector2(24*cos(phase)+8*sin(phase*2.3),14*sin(phase*1.7)-13+4*cos(phase*3))
 var tone=ICE if ghost else Color("ffdc94")
 var beat=cos(t*(19+i)+i)
 veil(p,Vector2(11,11),tone,0.29+0.1*beat)
 for side in [-1,1]:
  var tip=p+Vector2(side*(2.1+1.3*beat),-1.6+beat*1.8+side*cos(phase))
  draw_colored_polygon(PackedVector2Array([p,tip,tip+Vector2(-side*0.4,1.4),p+Vector2(0,1)]),hue(tone,0.84))
 draw_circle(p,0.67,Color("fff7e1"))

func window_light(rose):
 var light=Color("83ecff") if ghost else Color("ff9260")
 var pulse=0.5+0.5*sin(t*1.18)+0.18*cos(t*2.3)
 veil(rose,Vector2(131,131),light,0.08+0.12*pulse)
 veil(rose,Vector2(39,39),light,0.12+0.15*pulse)
 for i in 5:
  var start=rose+Vector2(-49+i*23,15+sin(i*4)*26)
  var finish=start+Vector2(-114+sin(t*0.45+i)*8,214)
  var w=[8,21,4,12,6][i]
  var bright=hue(light,(0.046+0.04*pulse)*(1+sin(i+t*0.71)*0.32))
  var clear=hue(light,0)
  var half=start.lerp(finish,0.35)
  var a=Vector2(w,0)
  draw_polygon(PackedVector2Array([start-a,start+a,half+a*1.4,finish+a*2,finish-a*2,half-a*1.4]),PackedColorArray([clear,clear,bright,clear,clear,bright]))

func flock(cam):
 var travel=fposmod(t+2.7+here.x*0.63,22.0)
 if travel>13:return
 for i in 6:
  var p=Vector2(725-70*travel+18*i-cam.x*0.13,99+i*7+12*sin(t*0.86+i*0.28)-23*sin(i*2))
  var flap=sin(8.7*t+i*3.4)*0.85+0.15
  var r=3.2+(i%3)*1.2
  var shade=Color("c4f6ff96") if ghost else Color("211827d0")
  for side in [-1,1]:
   var span=Vector2(side*r,0)
   var joint=p+span*0.52-Vector2(0,r*(flap*0.41+0.26))
   var tip=p+span-Vector2(0,r*flap)
   draw_colored_polygon(PackedVector2Array([p,joint,tip,joint+Vector2(0,r*0.25),p+Vector2(0,1)]),shade)

func cataract(top,drift,reach,spread):
 var spray=ICE if ghost else Color("ffe5d7")
 for i in 16:
  var life=fposmod(t*(0.61+0.04*(i%5))+i*0.38,1.0)
  var q=life*life
  var point=top+Vector2(spread*sin(i*29.3)+drift*sqrt(q),reach*q)
  var tail=Vector2(drift*0.09,3+q*12)
  draw_line(point,point+tail,hue(spray,0.26*sin(PI*life)),0.55+i%3*0.33)
 for i in 3:
  var p=top+Vector2(drift+sin(i*4+t)*14,reach+5*sin(t*1.5+i))
  veil(p,Vector2(52,17+i*4),spray,0.11)

func chapel_air(n,cam,scroll):
 # Convert painting coordinates to screen space using the same crop as chapel_view.
 var scale_bg=Vector2(640.0/768,360.0/434.5)
 if n=="First Vow":
  window_light((Vector2(470,116)-scroll)*scale_bg)
  var rings=(Vector2(246,231)-scroll)*scale_bg
  veil(rings,Vector2(28,24),GOLD,0.13+0.09*sin(t*1.8))
  for i in 3:night_moth(rings+Vector2(i*21-15,-18*i),i)
  for pt in [Vector2(775,250),Vector2(796,234),Vector2(815,251),Vector2(686,319)]:
   var f=sin(t*9+pt.x)+0.46*sin(t*17+pt.y)
   veil((pt-scroll)*scale_bg,Vector2(22,27),ICE if ghost else GOLD,0.2+0.115*f)
 elif n=="Broken Bridge":
  flock(cam)
  cataract((Vector2(525,248)-scroll)*scale_bg,-17,79,6.3)
  cataract((Vector2(475,258)-scroll)*scale_bg,-12,61,3.5)
  cataract((Vector2(394,313)-scroll)*scale_bg,6,39,2.6)
  if ghost:veil((Vector2(501,57)-scroll)*scale_bg,Vector2(115,104),ICE,0.1+0.06*sin(t*0.95))
 elif n=="Old Steps":flock(cam)
 elif n=="Reliquary":
  for i in 2:night_moth(Vector2(285+60*i-cam.x*0.38,163),i)
 else:
  for i in 4:
   var life=fposmod(t*0.32+i*0.37,1.0)
   var at=Vector2(73+i*159-cam.x*0.12,248)
   if life<0.56:
    var pos=at-Vector2(0,185*(1-pow(life/0.56,2)))
    draw_line(pos,pos+Vector2(0,4),hue(ICE,0.4*life),0.8)
   else:
    var ring=(life-0.56)/0.44
    draw_set_transform(at,0,Vector2(1,0.23))
    draw_arc(Vector2.ZERO,2+ring*22,0,TAU,32,hue(ICE,0.45*(1-ring)),1.5)
    draw_set_transform(Vector2.ZERO)
 vapour(cam,0)

func atmosphere(cam,z):
 var seed_id=here.x*101+here.y*17
 var flame=Color("79dfff") if ghost else Color("ffae4d")
 # Separate distant motes and hanging lights move at different depths.
 for j in 6:
  var px=round(fposmod(j*176+seed_id-cam.x*0.38,1056))-30
  if px<0 or px>650:continue
  var end=round(66+(j*47+seed_id)%87-cam.y*0.075)
  var sway=round(sin(t*1.2+j)*3)
  for k in range(0,int(end),5):
   var cx=px+round(sway*k/end)
   box(cx-1,k,3,5,Color("281f23"))
   box(cx,k,1,3,Color("94754e"))
  px+=sway
  if j%3==1:
   for k in 7:
    box(px-k,end+k,k*2+1,1,Color("4e3733"))
   for k in [-5,5]:box(px+k,end+6,1,12,DARK)
   box(px-7,end+17,15,3,DARK)
   box(px-6,end+17,12,1,GOLD)
   lantern(px,end+12,flame,j)
  else:
   draw_arc(Vector2(px,end+4),4,0,TAU,12,Color("bf9863"),1)
 vapour(cam,z)
 if rooms[here][1] in ["West Walk","East Walk","Outer Wall","Wheat Road","West Spire","East Spire"]:flock(cam)
 for i in 46:
  var px=round(fposmod(i*83+t*6+sin(i+t)*9-cam.x*0.45,640))
  var py=round(fposmod(i*47-t*(9+i%9)-cam.y*0.31,330))
  box(px,py,2 if i%6==0 else 1,1,hue(flame,0.66+sin(i+t*3)*0.3))
 if ghost:
  for j in 5:
   var px=fposmod(seed_id+j*151-cam.x*0.55-t*8,765)-50
   var py=275+sin(t+j)*3
   for k in 39:
    var w=4+floor(k/6.0)
    box(px-w+sin(k*0.2+t)*k/20,py-37+k,2*w,1,hue(ICE,(39-k)*0.005))
   draw_circle(Vector2(px,py-41),5,hue(ICE,0.24))
   box(px-3,py-42,4,5,hue(DARK,0.25))
 elif z==3:
  for i in 14:box(fposmod(53*i+t*23,640),fposmod(77*i-t*34,350),2,3,Color("ff713b"))

func ledge(p,z):
 var a=p[0]
 var span=p[1]-a
 var b=p[2]
 var floor_tile=b==294
 var mat=[0,2,1,1,1,3,2][z]
 if floor_tile and z!=2:mat=0
 if ghost:mat=3 if mat!=2 else 2
 var tint=Color("a1c2ef") if ghost else Color.WHITE
 var height=46 if floor_tile else 23
 var edge=ICE if ghost else GOLD
 if steps() and not floor_tile:
  var j=roundi((294-b)/58.0)
  if j%3==0 or j==steps():edge=Color.WHITE
 if floor_tile:
  box(a,b+14,span,54,Color("100f19"))
  for i in range(0,int(span),54):
   box(a+i,b+12,mini(13,span-i),51,Color("251e25"))
 var pieces=ceili(span/218.0)
 var sy=[75,375,651,953][mat]
 var sh=[235,211,238,274][mat]
 for i in pieces:
  var start=round(a+i*span/float(pieces))
  var stop=round(a+(i+1)*span/float(pieces))
  draw_texture_rect_region(STONE,Rect2(start,b-3,stop-start,height),Rect2(0,sy,1254,sh),tint)
 if floor_tile:
  box(a,b,span,1,hue(edge,0.42))
  for u in range(0,int(span),9):
   var fade=0.12+0.11*sin(u*1.7)
   box(a+u,b,mini(9,span-u),1,hue(edge,fade))
   box(a+u,b+2,mini(9,span-u),2,hue(DARK,0.22))
 else:box(a,b,span,1,hue(edge,0.59))
 if not floor_tile:return
 for j in range(32,int(span)-10,121):
  var loc=a+j
  var seed_id=int(loc+here.x*7+here.y*4)
  for k in 14:
   var h=3+(k*13+seed_id)%10
   var blade=Vector2(loc+k-9,b)
   draw_line(blade,blade+Vector2(sin(t*1.9+k)*3+sin(t)*2,-h),Color("416276") if ghost else Color("5b5136"),1)
  if seed_id%3==0:
   for k in 3:
    var h=[7,14,10][k]
    box(loc+4*k,b-h,3,h,Color("c4a37d"))
    lantern(loc+4*k+1,b-h-3,ICE if ghost else Color("ffad44"),k)
  if seed_id%2==0:
   for k in 24:
    box(loc+sin(k*0.35+t)*1.5,b+6+k,2,1,Color("5b3434"))
    if k%4==0:box(loc+sin(k+t)*3,b+6+k,4,2,Color("853b37") if not ghost else Color("487e87"))

func pot_x():
 return 422 if width()==640 else 116

func vault_wall():
 if vault_open:return
 var place=rooms[here][1]
 if place not in ["Undercrypt","Burial Vault"]:return
 var wall=619 if place=="Undercrypt" else 0
 var col=Color("90a5cc") if ghost else Color("b7a692")
 for j in 8:
  draw_texture_rect_region(WORK,Rect2(wall,278-j*16,21,16),Rect2(85+(j%5)*120,177,102,85),col)
 strip(3,wall-5,154,32,16,col)
 for j in 6:
  draw_line(Vector2(wall+8+(j%2)*5,243+j*7),Vector2(wall+8+((j+1)%2)*5,250+j*7),ICE if ghost else GOLD,1)
 if abs(x-wall-10)<76:label("K   /   Fracture",565 if wall else 75,215,11)

func decor():
 vault_wall()
 var n=rooms[here][1]
 if kind(here) or bridge(here)>=0 or n in ["Reliquary","Sluice"]:return
 var px=pot_x()
 if not shattered.has(here):
  for i in 18:
   var w=round(4+4*sin(i*PI/18))
   box(px-w,276+i,w*2,1,Color("39272b"))
   box(px-w+2,276+i,w,1,Color("805340"))
   box(px-w+3,276+i,2,1,Color("b7825a"))
  for i in [275,282,286]:
   box(px-7,i,14,1,Color("ac7f4e"))
 elif n in SHRINES and not memories.has(n):
  draw_arc(Vector2(px,277+sin(t*3)*3),6,0,TAU,16,GOLD,2)
  if abs(x-px)<49:label("E   /   Remember",px,213)
 for f in fragments:
  box(f[0],f[1],3,3,Color("d8935e"))

func strike_pot():
 var place=rooms[here][1]
 if not vault_open and clip==HEAVY and y>270:
  if (place=="Undercrypt" and x>561 and face==1) or (place=="Burial Vault" and x<79 and face==-1):
   vault_open=true
   say("A hidden passage opens beneath the chapel.")
 var dx=(pot_x()-x)*face
 var n=rooms[here][1]
 if dx<0 or dx>64 or abs(y-294)>22 or kind(here) or bridge(here)>=0 or n in ["Reliquary","Sluice"] or shattered.has(here):return
 shattered[here]=true
 for i in 10:fragments.append([pot_x(),284,face*(i*19-51),-72-i*13])
# Each clip occupies one row of both sheets. The origin is the standing foot.
const CAST=[preload("res://caelen.png"),preload("res://elara.png")]
enum {IDLE,RUN,RISE,FALL,LAND,LIGHT,HEAVY,PARRY,EVADE,HURT,DEATH,SHIFT}
const COUNTS=[8,12,4,4,4,8,12,6,8,5,14,10]
const RATE=[7,15,11,12,20,14,13,15,20,13,13,25]
var stride=0.0
var dodge_wait=0.0
var backstep=false
var deflect=0.0
const DASH_TIME=0.30
const DODGE_RECOVERY=0.58
func axis():
 return int(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))-int(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))

func travel(dt,dx):
 if clip==EVADE:
  # The integral of a decelerating burst, independent of physics tick rate.
  var a=clampf(age/DASH_TIME,0,1)
  var b=clampf((age+dt)/DASH_TIME,0,1)
  x+=face*(-59 if backstep else 104)*(b-a)*(2.0-a-b)
  return
 if clip==LIGHT and not ground:
  stride=move_toward(stride,dx*(155 if ghost else 105),dt*940)
  x+=stride*dt
  return
 if clip in [LIGHT,HEAVY,PARRY,HURT,DEATH]:
  stride=0
  return
 var rate=4400.0 if ghost else 1320.0
 if dx==0:rate=5400.0 if ghost else 2200.0
 if dx and stride*dx<0:rate*=1.9
 stride=move_toward(stride,dx*((92.0 if ghost else 76.0) if walking else (212.0 if ghost else 154.0)),rate*dt)
 if dx and casting<=0.14:face=dx
 if ground and casting>0.14:stride=0
 if ground:
  var dist=abs(stride)*dt
  gait=fposmod(gait+dist/(7.44 if ghost else 7.9),12.0)
  walk_phase=fposmod(walk_phase+dist/11.5,4.0)
 x+=stride*dt

var clip=IDLE
var age=0.0
var swing=false

func play(action):
 if action!=LIGHT or clip!=LIGHT:combo=0
 chained=false
 if action in [HURT,DEATH]:
  buffered=0
  plunging=false
  casting=0
  jump_queue=0
 clip=action
 age=0.0
 swing=false

func cadence(side,row):
 if row==RUN:return 28.5 if side else 19.5
 if row==EVADE:return 8.0/DASH_TIME
 if row==PARRY:return 13.0
 if row==LAND:return 32.0 if side else 19.0
 if row in [LIGHT,HEAVY]:return RATE[row]*(1.42 if side else 1.0)
 return float(RATE[row])

func speed():
 if clip==LIGHT and combo==2:return cadence(ghost,clip)*0.85
 return cadence(ghost,clip)

func frame():
 var k=int(age*speed())
 if clip==RUN:return int(gait)%12
 if clip in [IDLE,FALL]:return k%COUNTS[clip]
 return mini(COUNTS[clip]-1,k)

func animate(dt,dx,was_ground):
 age+=dt
 if not swing and ((clip==LIGHT and frame()>=4) or (clip==HEAVY and frame()>=8)):
  swing=true
  strike_pot()
  weapon_hit()
 if chained and clip==LIGHT and frame()>=6:
  combo+=1
  play(LIGHT)
  return
 if clip==DEATH and age*speed()>=COUNTS[DEATH]:
  revive()
 if clip==LAND and dx!=0 and age>=0.067:
  play(RUN)
  return
 if clip>=LAND and age*speed()+0.00001<COUNTS[clip]:return
 var next=IDLE
 if not ground:next=RISE if v<0 else FALL
 elif not was_ground:next=LAND
 elif dx!=0 or abs(stride)>35:next=RUN
 if next!=clip:play(next)

const INK=[preload("res://caelen-ink.png"),preload("res://elara-ink.png")]
func ink_cell(row,k):
 var cell=k
 for i in row:cell+=COUNTS[i]
 return Rect2((cell%10)*384,floori(cell/10.0)*336,384,336)

const PAINT=[preload("res://caelen-cels.png"),preload("res://elara-cels.png")]
# left, top, right, bottom, planted centre, ground line. Each drawing has its own pivot.
const PIVOTS=[
 [
 [42,0,249,309,166,303],[322,0,564,309,480,303],[635,23,932,302,790,289],[962,30,1246,306,1111,298],
 [0,330,318,607,168,590],[326,325,609,618,481,605],[623,306,906,601,787,578],[939,307,1240,623,1094,617],
 [5,730,298,926,167,919],[305,620,588,927,474,919],[601,703,959,926,752,919],[957,705,1250,926,1078,919],
 [21,928,275,1254,165,1240],[300,968,612,1252,473,1233],[612,951,901,1251,792,1236],[929,1036,1254,1250,1095,1231]
 ],[
 [60,0,253,305,159,293],[336,0,567,305,473,294],[634,0,940,299,793,286],[970,0,1217,301,1103,289],
 [12,318,325,600,160,586],[344,310,587,618,470,605],[644,302,892,605,775,583],[959,315,1238,609,1103,590],
 [10,705,274,920,153,909],[299,619,586,922,444,908],[589,678,987,917,749,903],[937,685,1254,910,1074,896],
 [20,923,247,1246,157,1234],[299,989,586,1239,470,1225],[635,936,900,1246,794,1225],[920,1029,1246,1249,1093,1227]
 ]]
const KEYS=[
 [0,0,0,1,1,1,1,0],[2,2,3,3,3,4,4,4,5,5,5,2],
 [6,6,6,6],[7,7,7,7],[8,8,8,0],
 [0,12,9,9,10,10,11,0],[0,12,12,9,9,9,9,9,10,10,11,11],
 [12,12,12,12,12,0],[8,13,13,13,13,13,8,0],[14,14,14,1,0],
 [14,14,14,14,8,8,15,15,15,15,15,15,15,15],[1,12,12,8,8,8,12,12,1,0],
 [6,6,6,6,5,5,5,5]]
const MOTION=[preload("res://caelen-motion.png"),preload("res://elara-motion.png")]
# Source rectangle edges and root pivot for the gait and defensive cels.
const STEPS=[
 [[32,34,353,345,203,333],[405,48,699,345,565,333],[765,34,1058,345,921,333],[1126,30,1416,340,1283,335],
 [30,390,365,703,202,688],[400,399,692,705,565,688],[760,388,1051,703,924,688],[1116,382,1416,698,1283,697],
 [18,754,310,1077,178,1064],[389,735,665,1077,538,1064],[723,712,1049,1076,897,1064],[1103,750,1390,1079,1255,1064]],
 [[13,35,359,348,200,337],[398,36,702,350,562,337],[765,31,1065,350,927,337],[1115,16,1421,345,1286,339],
 [14,390,378,711,200,695],[386,387,701,713,563,700],[749,390,1061,713,925,700],[1121,383,1446,701,1286,698],
 [6,803,327,1043,178,1025],[351,810,700,1043,534,1025],[702,852,1119,1043,888,1024],[1125,774,1432,1044,1261,1023]]]
func motion_cel(side,index,origin,zoom,tint):
 var p=STEPS[side][index]
 var rect=Rect2(p[0],p[1],p[2]-p[0],p[3]-p[1])
 var ratio=zoom*(0.152 if side else 0.168)
 draw_texture_rect_region(MOTION[side],Rect2(origin+(rect.position-Vector2(p[4],p[5]))*ratio,rect.size*ratio),rect,tint)

func actor(side,row,k,dest,tint=Color.WHITE):
 if original_ink:
  draw_texture_rect_region(CAST[side],dest,Rect2(k*128,row*112,128,112),tint)
  return
 var pose=KEYS[row][k]
 var p=PIVOTS[side][pose]
 var origin=dest.position+Vector2(dest.size.x*0.5,dest.size.y*91/112)
 var zoom=dest.size.x/128.0
 if row==RUN:
  if walking and not gallery:
   flow_cel(side,[0,3,1,2][int(walk_phase)] if side else int(walk_phase),origin,zoom,tint)
  else:
   var drawing=STRIDES[side][k%12]
   var delta_root=REGISTRATION[side][k%12]
   origin+=Vector2(delta_root[0],delta_root[1])*zoom
   if drawing>=20:
    var q=PIVOTS[side][drawing-20]
    var region=Rect2(q[0],q[1],q[2]-q[0],q[3]-q[1])
    var scale_factor=(0.176 if side else 0.186)*zoom
    draw_texture_rect_region(PAINT[side],Rect2(origin+(region.position-Vector2(q[4],q[5]))*scale_factor,region.size*scale_factor),region,tint)
   elif drawing<0:flow_cel(side,-drawing,origin,zoom,tint)
   else:motion_cel(side,drawing,origin,zoom,tint)
  return
 if row in [RISE,FALL]:
  var vertical=v if not gallery else (-350+86*k if row==RISE else 86*k)
  if vertical< -282:flow_cel(side,8,origin,zoom,tint)
  elif vertical< -210:action_cel(1+8*side,origin,zoom,tint)
  elif vertical< -115:flow_cel(side,9,origin,zoom,tint)
  elif vertical< -30:action_cel(2+8*side,origin,zoom,tint)
  elif vertical<86:flow_cel(side,10,origin,zoom,tint)
  elif vertical<175:
   var airborne=PIVOTS[side][6]
   draw_texture_rect_region(PAINT[side],Rect2(origin+Vector2(airborne[0]-airborne[4],airborne[1]-airborne[5])*zoom*0.174,Vector2(airborne[2]-airborne[0],airborne[3]-airborne[1])*zoom*0.174),Rect2(airborne[0],airborne[1],airborne[2]-airborne[0],airborne[3]-airborne[1]),tint)
  elif vertical<269:flow_cel(side,11,origin,zoom,tint)
  else:action_cel(3+8*side,origin,zoom,tint)
  return
 if row==LAND:
  if k==1 and (gallery or axis()==0):action_cel(8*side,origin,zoom,tint)
  else:flow_cel(side,[7,6,7,4][k],origin,zoom,tint)
  return
 if row in [LIGHT,HEAVY]:
  # Sequence indices 0..15 use the original sheet, 20..35 the jump
  # and combo sheet and 40..55 the transition drawings.
  var seq=[0,52,53,54,10,11,55,44]
  if row==HEAVY:seq=[0,52,54,9,9,53,9,54,10,11,55,44]
  elif not gallery and combo==1:
   seq=[55,44,32,54,33,10,11,55] if side else [55,44,24,53,25,54,26,52]
  elif not gallery and combo==2:
   seq=[44,32,53,54,33,10,55,44] if side else [52,54,26,9,27,11,55,44]
  var id=seq[k]
  if id>=40:
   flow_cel(side,id-40,origin,zoom,tint)
   return
  if id>=20:
   action_cel(id-20,origin,zoom,tint)
   return
  pose=id
  p=PIVOTS[side][id]
 if row==PARRY and side==0:
  motion_cel(side,[8,9,9,10,10,11][k],origin,zoom,tint)
  return
 if row==EVADE and side==1:
  motion_cel(side,[8,9,9,10,10,10,11,11][k],origin,zoom,tint)
  return
 var factor=zoom*0.174
 var size_px=Vector2(p[2]-p[0],p[3]-p[1])
 var offset=Vector2(p[0]-p[4],p[1]-p[5])
 # Elara’s thrust crosses the empty space above the next cape.
 if side==1 and pose in [10,11]:
  for bounds in ([[589,678,987,774],[589,774,933,917]] if pose==10 else [[989,685,1254,774],[937,774,1254,910]]):
   var piece=Rect2(bounds[0],bounds[1],bounds[2]-bounds[0],bounds[3]-bounds[1])
   draw_texture_rect_region(PAINT[side],Rect2(origin+(piece.position-Vector2(p[4],p[5]))*factor,piece.size*factor),piece,tint)
  return
 var src=Rect2(p[0],p[1],size_px.x,size_px.y)
 draw_texture_rect_region(PAINT[side],Rect2(origin+offset*factor,size_px*factor),src,tint)

func hero():
 if climbing:
  var k=int(abs(y-high())/5.0)%8
  actor(int(ghost),12,k,Rect2(-64,-91,128,112))
  return
 var light=ICE if ghost else GOLD
 if clip==SHIFT:
  for i in 14:
   var angle=i*2.4+age*9
   var rad=24*sin(age*7.8)
   box(round(cos(angle)*rad),round(-age*125+sin(angle)*9),2,2,light)
 # Clamp contact shadows to the actual surface under the character.
 if ground:
  for led in platforms():
   if abs(y-led[2])>1 or x<led[0] or x>led[1]:continue
   for j in 4:
    var r=19-j*4
    var lo=maxf(led[0]-x,-r)
    var hi=minf(led[1]-x,r)
    box(round(lo if face>0 else -hi),j-1,round(hi-lo),1,Color("1e151c").darkened(0.1) if j==1 else hue(DARK,0.52-j*0.14))
   if not original_ink:
    for foot in [-11,11]:
     var contact=x+face*foot
     if contact>led[0]+5 and contact<led[1]-5:
      box(foot-5,0,10,2,hue(DARK,0.42))
      box(foot-7,2,14,1,hue(DARK,0.19))
   break
 if clip==LAND:
  for i in [-1,1]:
   for j in 5:box(i*(7+j+age*80),-sin(age*16)*j,2,1,hue(light,0.6))
 var zone=rooms[here][0]
 var tint=Color(["fff6e9","ffe9d8","d4e4dc","ffc7ad","ffebc8","d7e2ff","f9ccd0"][zone])
 if rooms[here][1] in ["Old Steps","Broken Bridge","East Walk","West Walk"]:tint=Color("edf4ef")
 if ghost:tint=Color("e4eaff")
 var near_light=0.0
 for led in platforms():
  if led[2]!=294:continue
  for j in range(32,int(led[1]-led[0])-10,121):
   var loc=led[0]+j
   if int(loc+here.x*7+here.y*4)%3!=0:continue
   near_light=maxf(near_light,1.0-Vector2(x-loc-4,y-294).length()/66.0)
 tint=tint.lerp(Color(1.24,1.06,0.9) if not ghost else Color(1.02,1.14,1.28),near_light)
 if clip==HURT and frame()<3:tint=Color("ff9080")
 if ghost and clip==EVADE:
  var drag=1 if backstep else -1
  var fade=sin(PI*clampf(age/DASH_TIME,0,1))
  for i in 5:
   var start=Vector2(drag*(6+i*3),-5-i*5)
   draw_line(start,start+Vector2(drag*(26+i*4)*fade,2),hue(ICE,0.55*fade),1.0)
  veil(Vector2(17*drag,-12),Vector2(43,16),ICE,0.32*fade)
 if not ghost and clip==PARRY and age<0.24:
  veil(Vector2(16,-39),Vector2(20,25),GOLD,0.42)
 if clip in [LIGHT,HEAVY] and swing:
  var progress=(age*speed()-(4 if clip==LIGHT else 8))/3.0
  if progress>=0 and progress<1:
   draw_arc(Vector2(3,-26),51 if clip==LIGHT else 68,-1.1+progress,0.34+progress,20,hue(light,0.82*(1-progress)),1.8)
 if clip<=RUN and not original_ink and casting<=0:
  if pivot_time>0:
   flow_cel(int(ghost),5,Vector2.ZERO,1,tint)
   return
  if brake_time>0:
   flow_cel(int(ghost),4 if brake_time>0.036 else 0,Vector2.ZERO,1,tint)
   return
  if start_time>0 and not walking:
   flow_cel(int(ghost),6,Vector2.ZERO,1,tint)
   return
 if clip==SHIFT and not ground:
  actor(int(ghost),RISE if v<0 else FALL,1,Rect2(-64,-91,128,112),tint)
 elif clip==SHIFT and abs(stride)>30:
  actor(int(ghost),RUN,int(gait),Rect2(-64,-91,128,112),tint)
 elif plunging and not original_ink:
  action_cel(7,Vector2.ZERO,1,tint)
 elif ghost and casting>0 and not original_ink and clip<LIGHT:
  action_cel(14 if casting>0.27 or casting<0.07 else 15,Vector2.ZERO,1,tint)
 elif not original_ink and deflect>0 and clip==IDLE and not ghost:
  motion_cel(0,10 if deflect>0.08 else 11,Vector2.ZERO,1.0,tint)
 else:
  actor(int(ghost),clip,frame(),Rect2(-64,-91,128,112),tint)

func standard(px,top,length,seed_id):
 var base=Color("343055") if ghost else Color("711f27")
 var trim=Color("86a9cd") if ghost else Color("cd934f")
 box(px-21,top-2,43,3,Color("533622"))
 box(px-21,top-2,43,1,trim)
 for i in 30:
  var rag=(i*13+seed_id)%9+abs(15-i)
  var end=length-rag
  for j in range(0,int(end),3):
   var swell=round(j*0.09*sin(t*1.6+j*0.07+seed_id))
   var c=base.lightened(0.065+sin(i*0.56+j*0.03)*0.055)
   if i==2 or i==27 or j==12:c=trim
   if abs(i-15)+abs(j-36)*0.75<7 and abs(i-15)+abs(j-36)*0.75>4:c=trim
   box(px+i-15+swell,top+j,1,4,c)

func zone_details(z,cam):
 var seed_id=here.x*19+here.y*29
 var warm=ICE if ghost else Color("f1bc6b")
 var stone=Color("1b1d2bcc")
 if z==0:
  # Votive gold rings and worn ribbon tied to the chapel arch.
  for j in 2:
   var px=round(93+j*447-cam.x*0.14)
   var py=round(122+j*52+sin(t*1.3+j)*2)
   var centre=Vector2(px,py)
   draw_line(Vector2(px-10,0),centre-Vector2(4,9),Color("a33836"),2)
   for k in [-5,5]:
    draw_arc(centre+Vector2(k,0),10,0,TAU,22,Color("36202b"),3)
    draw_arc(centre+Vector2(k,0),10,0,TAU,22,warm,1)
   for k in 21:
    box(px+sin(k*0.23+t)*k*0.23,py+9+k,2,1,Color("9a3236"))
 if z==1 or z==6:
  for i in 23:
   var py=fposmod(i*73+t*(13+i%11)-cam.y*0.6,355)
   var px=fposmod(seed_id+i*91+t*9+sin(t+py/26+i)*14,640)
   var leaf=hue(ICE,0.75) if ghost else Color("bd3c33")
   draw_line(Vector2(px,py),Vector2(px+cos(t*2+i)*4,py+2),leaf,1)
 if z==2:
  var dry=ghost or solved.has("Sluice")
  if not dry:
   for i in 55:
    var px=fposmod(157*i-t*19,640)
    var py=fposmod(37*i+t*(150+i%34),355)
    draw_line(Vector2(px,py),Vector2(px-1,py+7),Color("c8d9ec50"),1)
   box(0,270,640,54,Color("15373d85"))
   for i in 76:
    var px=fposmod(29*i+t*5+sin(t+i)*7,645)
    var py=270+i%25+sin(t*2+i)*1.5
    box(px,py,4+i%15,1,Color("a3c4b967"))
  else:
   for i in 11:
    var px=fposmod(i*86-cam.x*0.5,740)-54
    draw_arc(Vector2(px,298),28,PI,TAU,20,stone,5)
    for j in 5:box(px-18+j*9,277,2,21,stone)
 if z==3:
  for i in 3:
   var px=fposmod(130+i*229-cam.x*0.45,720)-36
   standard(px,36,94+(i+seed_id)%4*20,i)
 if z==4:
  for i in 2:
   var centre=Vector2(140+i*360-cam.x*0.12,160+i*18)
   box(centre.x-4,centre.y,8,138,stone)
   for j in 4:
    var a=j*PI/2+seed_id+(-1 if ghost else 1)*t*0.38
    var arm=Vector2.RIGHT.rotated(a)
    var side=arm.orthogonal()*8
    draw_line(centre,centre+arm*46,stone,2)
    for k in range(15,46,2):
     draw_line(centre+arm*k,centre+arm*k+side,stone,2)
   draw_circle(centre,4,warm)
  for i in 85:
   var px=fposmod(i*39-cam.x*0.8,640)
   var tip=Vector2(px+sin(t*1.6+i*0.07)*6,282-i%21)
   draw_line(Vector2(px,295),tip,stone,1)
   draw_line(tip,tip+Vector2(2,-6),hue(warm,0.63),2)
 if z==5:
  for i in 12:
   var px=fposmod(seed_id+i*124-cam.x*0.7,790)-45
   var py=273+12*sin(i)
   box(px-4,py-12,8,58,stone)
   box(px-10,py,21,3,stone)
   for k in 3:
    var h=8+(k*11+i*17)%15
    box(px+4*k,py-h,2,h,Color("cdb993"))
    lantern(px+4*k,py-h-3,warm,i+k)
 if z==6:
  for i in 5:
   var prev=Vector2(0,45+i*6)
   for k in 36:
    var p=Vector2(k*19,43+sin(k*0.09)*(33+i*16)+sin(t+k*0.22)*2)
    draw_line(prev,p,Color("9f212e"),1)
    if (k+i)%9==0:draw_arc(p+Vector2(0,6),6,0,TAU,16,GOLD,1)
    prev=p

# The gallery has a separate clock so previewing a move never affects a run.
const CLIPS=["Idle","Run","Jump","Fall","Land","Light strike","Heavy strike","Parry","Dash","Hit reaction","Death","Exchange"]
var gallery=false
var gallery_time=0.0
var sequence=0
func show_cast():
 draw_texture_rect_region(NAVE,Rect2(0,0,320,360),Rect2(188,5,412,457),Color("857485"))
 draw_texture_rect_region(NAVE,Rect2(320,0,320,360),Rect2(188,475,412,457),Color("747999"))
 box(0,0,640,360,Color("09071965"))
 box(319,0,2,360,Color("090719bd"))
 label("CAELEN   /   ELARA" if not original_ink else "PIXEL CHARACTERS",320,29,13)
 label(CLIPS[sequence]+"   /   "+str(sequence+1)+" of 12",320,61,18,Color.WHITE)
 for side in 2:
  var cx=165+side*310
  var ink=GOLD if side==0 else ICE
  var unavailable=(side==1 and sequence==PARRY) or (side==0 and sequence==EVADE)
  var row_id=IDLE if unavailable else sequence
  var fps=cadence(side,row_id)
  var count=COUNTS[row_id]
  var wait=0 if sequence in [IDLE,RUN,FALL] else int(0.55*fps)
  var k=mini(int(gallery_time*fps)%(count+wait),count-1)
  draw_circle(Vector2(cx,176),101,hue(ink,0.08))
  draw_arc(Vector2(cx,176),103,0,TAU,96,hue(ink,0.32),1)
  box(cx-120,257,240,1,ink)
  actor(side,row_id,k,Rect2(cx-192,257-91*3,384,336))
  label("CAELEN" if side==0 else "ELARA",cx,288,13,ink)
  label("Idle" if unavailable else "Frame "+str(k+1)+" / "+str(count),cx,306,10,Color.WHITE)
 label("Arrows   Move     Space   Replay     F3   Art     F2   Return",320,343,12)

# Votive shrines and the first parish encounters.
const ICONS=preload("res://visitors.png")
const CROPS=[Rect2(135,42,339,531),Rect2(737,10,450,571),Rect2(111,590,461,649),Rect2(720,580,451,660)]
const REST={"First Vow":216,"Tree of Vows":83,"Hospice":75,"Floodgate":325}
const FOES={"Reliquary":0,"Burial Vault":1,"Sick Ward":1,"Infirmary":0,"Plague Doctor":2}
const NAMES=["Hollow Pilgrim","Veiled Sister","Plague Doctor"]
var hp=6
var bottles=2
var thread_seen=false
var blessing=false
var home=START
var defeated={}
var foe=-1
var enemy_hp=0
var enemy_max=0
var ex=0.0
var toward=-1
var state="hunt"
var clock=0.0
var phase=0
var hurt_time=0.0
var immunity=0.0
var pause_hit=0.0
var spark=0.0
var bolts=[]
var save_path="user://valedorn-04.json"

func rest():
 home=here
 hp=6
 bottles=3 if blessing else 2
 defeated.clear()
 mana=100
 var data={"learned":learned,"blessing":blessing,"thread":thread_seen,"home":rooms[here][1],"ghost":ghost,"seals":seals,"solved":solved,"memories":memories,"vault":vault_open,"bell":bell,"released":released,"clue":clue,"seen":seen.keys().map(func(p):return rooms[p][1])}
 var file=FileAccess.open(save_path,FileAccess.WRITE)
 if file==null:
  say("Restored health. Could not save to disk.")
  return
 file.store_string(JSON.stringify(data))
 file.close()
 say("Vows renewed. Progress saved. The restless return.")

func restore_run():
 if not FileAccess.file_exists(save_path):return
 var data=JSON.parse_string(FileAccess.get_file_as_string(save_path))
 if not data is Dictionary or data.get("home","") not in REST:return
 for p in rooms:
  if rooms[p][1]==data.home:home=p
  if rooms[p][1] in data.get("seen",[]):seen[p]=true
 here=home
 x=REST[data.home]
 ghost=data.ghost
 seals=data.seals
 solved=data.solved
 memories=data.memories
 learned.clear()
 for id in range(8):
  if id in data.get("learned",[]).map(func(num):return int(num)) and balance()>0 and (id<4 or id-4 in learned):learned.append(id)
 mana=100
 shattered.clear()
 for p in rooms:
  if rooms[p][1] in memories:shattered[p]=true
 vault_open=data.vault
 bell=data.bell
 released=data.released
 clue=data.clue
 blessing=data.get("blessing",false)
 thread_seen=data.get("thread",false)
 bottles=3 if blessing else 2
 won=seals.has("Vaelith")
 say("The last vow still holds.")

func revive():
 mana=100
 stride=0
 dodge_wait=0
 deflect=0
 here=home
 x=REST[rooms[here][1]]
 y=294
 v=0
 ground=true
 ghost=not ghost
 hp=6
 bottles=3 if blessing else 2
 defeated.clear()
 fragments.clear()
 spawn_encounter()
 play(SHIFT)
 say("One breath returns. The other falls silent.")

func spawn_encounter():
 buffered=0
 pivot_time=0
 start_time=0
 brake_time=0
 soul.clear()
 burst=0
 grace=0
 casting=0
 jump_queue=0
 plunging=false
 var n=rooms[here][1]
 foe=FOES.get(n,-1)
 if defeated.has(n) or seals.has(n):foe=-1
 enemy_max=[5,4,21][foe] if foe>=0 else 0
 enemy_hp=enemy_max
 ex=440 if x<320 else 193
 toward=-1 if x<320 else 1
 state="hunt"
 phase=0
 clock=0.55
 hurt_time=0
 spark=0
 bolts.clear()

func weapon_hit():
 if enemy_hp<=0:return
 var ahead=(ex-x)*face
 var reach=(82 if clip==HEAVY else 62)+(14 if foe==2 else 0)
 if ahead< -10 or ahead>reach or abs(y-294)>(85 if foe==2 else 42):return
 var damage=(4 if not ghost else 3) if clip==HEAVY else 2
 if clip==HEAVY and not ghost and 1 in learned:damage+=1
 if combo==2:damage+=2
 if ghost:mana=minf(100,mana+12)
 deal(damage,face,clip==HEAVY or combo==2)

func deal(damage,direction,strong):
 if state=="stun":damage+=2
 enemy_hp=maxi(0,enemy_hp-damage)
 hurt_time=0.13
 pause_hit=(0.052 if ghost else 0.10) if strong else (0.027 if ghost else 0.05)
 ex=clampf(ex+direction*(5 if foe==2 else 13),38,602)
 if enemy_hp==0:
  defeated[rooms[here][1]]=true
  bolts.clear()
  say("The lantern goes dark. Claim the seal with E." if foe==2 else NAMES[foe]+" falls silent.")
 elif foe!=2 and (strong or state=="stun"):
  state="recover"
  clock=0.45

func incoming(dir,parryable):
 if immunity>0 or clip==DEATH or (ghost and clip==EVADE and age<0.20):return
 if not ghost and parryable and clip==PARRY and age<0.24 and face==dir:
  state="stun"
  clock=1.32
  if 0 in learned:mana=minf(100,mana+25)
  if 4 in learned:hp=mini(6,hp+1)
  deflect=0.16
  spark=0.32
  play(IDLE)
  pause_hit=0.105
  say("Guard broken. Strike now.")
  return
 hp=maxi(0,hp-(2 if foe==2 else 1))
 immunity=1.05
 play(DEATH if hp==0 else HURT)

func encounter_step(dt):
 immunity=maxf(0,immunity-dt)
 spark-=dt
 hurt_time-=dt
 if enemy_hp<=0 or clip==DEATH:return
 for i in range(bolts.size()-1,-1,-1):
  var shot=bolts[i]
  shot.x+=shot.v*dt
  if abs(x-shot.x)<13 and y>shot.y and y-47<shot.y:
   bolts.remove_at(i)
   incoming(-sign(shot.v),false)
  elif shot.x<0 or shot.x>640:bolts.remove_at(i)
 clock-=dt
 if state=="hunt":
  var dist=abs(x-ex)
  toward=1 if x>ex else -1
  if clock>0:return
  if foe==1 or (foe==2 and phase%2==1):
   state="cast"
   clock=0.87
  elif dist<(91 if foe==2 else 61):
   state="wind"
   clock=0.62 if foe==0 else (0.47 if enemy_hp<11 else 0.73)
  else:
   ex+=toward*dt*(66 if foe==0 else 83)
  return
 if clock>0:return
 if state=="wind":
  ex=clampf(ex+toward*16,33,607)
  var gap=(x-ex)*toward
  state="recover"
  clock=1.06
  phase+=1
  if gap>=-14 and gap<(110 if foe==2 else 66) and y>246:incoming(-toward,true)
 elif state=="cast":
  bolts.append({"x":ex,"y":272,"v":toward*154})
  if foe==2 and enemy_hp<11:bolts.append({"x":ex,"y":262,"v":toward*105})
  state="recover"
  clock=1.16
  phase+=1
 else:
  state="hunt"
  clock=0.08

func draw_encounter(cam):
 var n=rooms[here][1]
 if n in REST:
  var px=REST[n]
  draw_texture_rect_region(ICONS,Rect2(px-32,202,64,94),CROPS[3])
  lantern(px,259,ICE if ghost else GOLD,4)
  if abs(x-px)<45 and abs(y-294)<16:label("E   Rest & save",px,193)
 if enemy_hp<=0:return
 var h=[57,66,114][foe]
 var w=[37,52,81][foe]
 var bob=round(sin(t*3)*5)-9 if foe==1 else (round(sin(t*13)*1.5) if state=="hunt" else 0)
 var top=294-h+bob
 var shade=Color.WHITE
 if state=="wind":shade=Color("ff9570")
 if state=="cast":shade=Color("a2deff")
 if state=="stun":shade=GOLD
 if hurt_time>0:shade=Color(1.8,1.25,1.2)
 if state=="wind":
  box(ex if toward>0 else ex-(125 if foe==2 else 82),291,125 if foe==2 else 82,3,Color("ec7454"))
 if state=="cast":lantern(ex+toward*18,272,ICE,0)
 draw_set_transform(Vector2(round(ex),top)-cam,0,Vector2(-toward,1))
 draw_texture_rect_region(ICONS,Rect2(-w/2.0,0,w,h),CROPS[foe],shade)
 draw_set_transform(-cam)
 if foe!=2:
  box(ex-19,top-8,38,4,DARK)
  box(ex-18,top-7,36*enemy_hp/float(enemy_max),2,Color("d36455"))
 if state in ["wind","cast","stun"]:
  label({"wind":"!","cast":"Jump","stun":"Break"}[state],ex,top-14,12,ICE if state=="cast" else GOLD)
 if spark>0:
  for i in 9:draw_line(Vector2(ex,252),Vector2(ex,252)+Vector2.RIGHT.rotated(i*0.7)*spark*100,GOLD,2)
 for b in bolts:
  draw_circle(Vector2(b.x,b.y),8,Color("69d5ff76"))
  draw_circle(Vector2(b.x,b.y),4,ICE)

func crypt_details():
 if here not in [Vector2i(3,7),Vector2i(2,7)]:return
 var vault=here.x==3
 var cx=247 if vault else 497
 for j in 3:
  draw_arc(Vector2(cx,248),24+j*3,PI,TAU,24,[DARK,Color("95755c"),DARK][j],3)
 for i in [-1,1]:
  box(cx+i*27-4,248,9,46,DARK)
  box(cx+i*27-2,248,3,45,Color("655246"))
  box(cx+i*27-6,284,13,10,Color("493d39"))
 if vault:
  for dx in [-6,6]:draw_arc(Vector2(cx+dx,256),10,0,TAU,18,ICE if ghost else GOLD,2)
  if ghost:
   var start=Vector2(cx,264)
   for k in 24:
    var end=Vector2(cx-10*(k+1),266+sin(t+k*0.3)*6)
    draw_line(start,end,Color("d33248"),2)
    start=end
  if abs(x-cx)<38:label("E   Read epitaph",cx,207)
 elif not blessing:
  box(cx-15,284,30,10,DARK)
  var ink=GOLD if thread_seen and vault_open and not ghost else Color("7f889b")
  draw_circle(Vector2(cx,273),8,ink)
  box(cx-3,260,6,10,ink)
  box(cx-5,259,10,3,DARK)
  if abs(x-cx)<33:label("E   Examine",cx,206)

func quarantine():
 # The abandoned ward. A row of tied beds frames the operating table.
 for px in [68,518]:
  for k in 3:
   var xx=px+k*20
   var low=105+(k*27)%51
   draw_line(Vector2(xx,33),Vector2(xx,low),Color("39252d"),2)
   draw_arc(Vector2(xx,low),6,0,TAU,15,GOLD,1)
   for j in 19:
    box(xx+round(sin(t+j*.21)*j*.16),low+6+j,2,1,Color("8f2830"))
 for i in 4:
  var px=39+i*151
  var base=258+i%2*6
  for dx in [0,110]:
   box(px+dx,base-23,3,56,Color("29212a"))
   draw_circle(Vector2(px+dx+1,base-23),3,Color("95765b"))
  box(px,base,111,5,DARK)
  for j in 105:
   var h=round(8+7*sin(j*0.032)+10*exp(-pow((j-14)/7.0,2)))
   box(px+j+4,base-h,1,h+6,Color("50474a"))
   box(px+j+4,base-h,1,3,Color("968776"))
   if j%13<3:box(px+j+4,base-h+4,1,h,Color("423c42"))
  if ghost:
   lantern(px+20,base-29,ICE,i)
  else:
   box(px+37,base-15,6,21,Color("6c3435"))

const NAVE=preload("res://nave.png")
const CRYPT=preload("res://crypt.png")
const WORK=preload("res://masonry.png")
const VIEWS={"First Vow":0,"Broken Bridge":1,"Reliquary":2,"Old Steps":3,"Undercrypt":4,"Burial Vault":5}
var climbing=false
var help=false
func chapel_view(n,cam):
 var idx=VIEWS[n]
 if ghost and idx in [0,1]:idx+=6
 var img=NAVE if idx in [0,1,6,7] else CRYPT
 idx=[0,1,0,1,2,3,2,3][idx]
 var cell=img.get_size()/2
 var off=Vector2(idx%2,(idx%4)/2)*cell
 var u=clampf((x+cam.x*0.2)/width(),0,1)
 var rise=clampf((294-y)/400.0,0,1)
 var tint=Color.WHITE
 if ghost and img==CRYPT:tint=Color("869bd7")
 draw_texture_rect_region(img,Rect2(0,0,640,360),Rect2(off+Vector2(4+u*60,4+26*(1-rise)),cell-Vector2(68,36)),tint)
 box(0,0,640,360,Color("08142b1a") if ghost else Color("1d11161c"))
 chapel_air(n,cam,Vector2(4+u*60,4+26*(1-rise)))
 for i in 31:
  var pos=Vector2(round(fposmod(i*73+t*4+sin(t+i)*8-cam.x*0.4,640)),round(fposmod(i*47-t*9-cam.y*0.43,360)))
  draw_circle(pos,1,hue(ICE if ghost else GOLD,0.4+sin(t*2+i)*0.3))
 if n=="Burial Vault" and ghost:
  for i in 48:
   var u2=i/48.0
   box(351-104*u2+sin(u2*8+t)*8,117+132*u2,2,3,Color("bc3542"))

func strip(kind_id,a,b,span,height,shade):
 var sy=[146,465,732,1045][kind_id]
 var hh=[142,125,164,143][kind_id]
 var pieces=ceili(span/238.0)
 for i in pieces:
  var left=round(span*i/float(pieces))
  var right=round(span*(i+1)/float(pieces))
  draw_texture_rect_region(WORK,Rect2(a+left,b,right-left,height),Rect2(4,sy,1246,hh),shade)

func staircase(start,base,up,count):
 var tint=Color("869ed5") if ghost else Color("e8d8c2")
 for i in count:
  var b=base+up*(i+1)*4
  var a=start+i*10
  box(a,b,11,360-b,Color("17131e"))
  for j in range(b+25,362,24):
   draw_texture_rect_region(WORK,Rect2(a,j,10,24),Rect2(81+i*70,179,55,102),Color("6d6571"))
  draw_texture_rect_region(WORK,Rect2(a,b-2,11,35),Rect2(50+i%9*83,157,56,115),tint)
  box(a,b,11,1,hue(ICE if ghost else GOLD,0.58))

func support(a,b,height):
 var tint=Color("6578a4") if ghost else Color("817474")
 box(a-9,b,18,height,Color("171620"))
 for j in range(0,height,25):
  draw_texture_rect_region(WORK,Rect2(a-10,b+j,20,25),Rect2(270,185,109,90),tint)
 box(a-13,b,26,6,Color("39303a"))

func wood_ladder(cx,top,bottom):
 for dx in [-10,10]:
  box(cx+dx-2,top-14,5,bottom-top+16,DARK)
  box(cx+dx-1,top-14,3,bottom-top+16,Color("79503b"))
  box(cx+dx-1,top-14,1,bottom-top+16,Color("c29668"))
 for i in range(top,bottom,10):
  box(cx-10,i,21,4,DARK)
  box(cx-10,i,21,2,Color("c4a078"))

func architecture(n):
 var tint=Color("91ade2") if ghost else Color("eee3d3")
 var dull=Color("53668b") if ghost else Color("827676")
 if n=="First Vow":
  strip(2,0,259,188,36,dull)
  strip(2,319,259,139,36,dull)
  strip(2,574,212,66,35,dull)
  staircase(460,294,-1,12)
 if n=="Broken Bridge":
  staircase(61,242,1,13)
  for px in [227,603,740,1120]:support(px,294,84)
  for px in [249,582,762,1095]:
   box(px-3,245,6,49,DARK)
   box(px-2,247,3,47,Color("83634c"))
   lantern(px,241,ICE if ghost else GOLD,px)
  for j in 2:
   var a=260+j*512
   var ink=ICE if j==0 else GOLD
   for i in 52:
    var u=i/52.0
    box(a+u*312,266+sin(u*PI)*14,6,1,hue(ink,0.68))
    if int(ghost)!=1-j and i%3==0:box(a+u*312,294+sin(t+i*2)*2,3,2,hue(ink,0.7))
  strip(2,572,253,200,42,dull)
 if n in ["Old Steps","Undercrypt"]:
  for j in range(1,steps()+1):
   var b=294-j*58
   var px=205 if j%2 else 325
   var col=ICE if j%2 else GOLD
   if j==steps():
    support(89,b,355)
    strip(2,64,b-32,266,33,dull)
   else:
    for edge in [px+8,px+96]:
     for k in range(b-95,b,6):
      box(edge,k,2,5,Color("3b302d"))
      box(edge,k,1,3,Color("9c815c"))
    if j%3 and j%2!=int(ghost):
     strip(1,px,b-3,105,17,hue(col,0.25))
     for k in range(0,105,9):box(px+k,b,4,1,col)
  if n=="Undercrypt":wood_ladder(139,high(),294)
  else:
   strip(3,0,259,168,38,dull)
   strip(2,448,252,192,45,dull)
 if n in ["Reliquary","Burial Vault"]:
  strip(2,0,260,180,36,dull)
  strip(2,472,260,168,36,dull)
  strip(3,335,272,120,25,dull)
 for p in platforms():
  var a=p[0]
  var span=p[1]-a
  var b=p[2]
  if span<16:continue
  var wood=(n=="Broken Bridge" and span==312) or (b<240 and b!=high())
  if wood:
   strip(1,a,b-6,span,clampf(span/6.0,19,36),tint)
   box(a,b,span,1,hue(ICE if ghost else GOLD,0.5))
  else:
   if b>=240:
    box(a,b+17,span,365-b,Color("15131d"))
    strip(3,a,b+28,span,42,Color("564752"))
   strip(0,a,b-5,span,39,tint)
   if b==294:
    for j in range(41,int(span)-12,160):
     for k in 3:
      var h=[7,13,5][k]
      box(a+j+k*4,b-h,3,h,Color("d2b488"))
      lantern(a+j+k*4+1,b-h-3,ICE if ghost else Color("ffa84b"),k)
 if n=="First Vow":strip(3,0,313,243,50,Color("64505b"))

func doorway(i,xx,yy,c):
 if i<2:
  var pos=xx-5 if i==0 else xx+5
  for d in [-1,1]:draw_line(Vector2(pos,yy-23),Vector2(xx,yy-23+d*6),c,2)
 else:
  if i==3:wood_ladder(xx,yy+6,yy+85)
  else:
   var arch=Vector2(xx,yy-43)
   draw_circle(arch,17,Color("17111bca"))
   box(xx-17,yy-43,34,43,Color("17111bca"))
   for j in 3:draw_arc(arch,17+j*2,PI,TAU,24,[DARK,Color("9c7960"),Color("473739")][j],2)
   for dx in [-19,19]:
    draw_texture_rect_region(WORK,Rect2(xx+dx-6,yy-46,12,46),Rect2(74,755,94,131))
    box(xx+dx-7,yy-5,14,5,Color("685146"))
  label("↑" if i==2 else "↓",xx,yy-13,14,c)

func overlay(n,z):
 var ink=ICE if ghost else GOLD
 box(9,10,145,27,Color("0d101bd9"))
 for j in [-1,1]:
  draw_arc(Vector2(27+j*4,23),8,0,TAU,22,ink,1)
 for j in 6:
  box(44+17*j,17,16,6,Color("4e3037"))
  if j<hp:
   box(44+17*j,17,16,6,Color("ab273e"))
   box(44+17*j,17,16,1,Color("f28b76"))
 for j in (3 if blessing else 2):
  draw_circle(Vector2(48+j*10,30),3,GOLD if j<bottles else Color("423844"))
 label("ELARA" if ghost else "CAELEN",116,33,9,ink)
 box(10,39,91 if ghost else 71,13,Color("0d101bce"))
 label("Shift   Dodge" if ghost else "L   Parry",55 if ghost else 45,49,9,ink)
 if ghost:box(10,52,91*(1.0-dodge_wait/DODGE_RECOVERY),1,ICE)
 label(n.to_upper(),320,23,12,Color("fff2d7"))
 if ghost:
  box(10,58,91,5,DARK)
  box(10,58,91*mana/100,4,ICE)
  label("U  Bolt   I  Starfall" if 6 in learned else "U  Soulfire",55,75,9,ICE)
 label("T  Skills   ·   M  Map   ·   F1  Help",547,23,10,Color("fff2d7"))
 if foe==2 and enemy_hp>0:
  box(184,54,272,6,DARK)
  box(186,55,268*enemy_hp/float(enemy_max),4,Color("b44044"))
  label("T H E   P L A G U E   D O C T O R",320,49,10)
 if delay>0 or help:
  if help:
   box(0,305,640,23,Color("100e1af2"))
   label("Ctrl  Walk      J x3  Chain      Air K  Plunge      U / I  Magic      T  Skills",320,321,11,ICE)
  box(0,328,640,32,Color("100e1af2"))
  label("A D Move   Space Jump   Q Swap   ↑ ↓ Exit   E Use   J K Strike   F Heal   L Parry   Shift Dash   S+Shift Backstep" if help else msg,320,348,11,Color.WHITE)

func climb_tick(direction,dt):
 y=clampf(y+direction*dt*95,high(),294)
 if direction!=0:
  if clip!=RUN:play(RUN)
  age+=dt*0.56
 elif clip!=IDLE:play(IDLE)
 if y==high() or y==294:
  climbing=false
  ground=true
  play(IDLE)

# The two trees share an earned budget. No currency is stored separately.
var book=false
var focus_id=0
var learned=[]
const TITLES=["Kindling","Iron oath","Cold fire","Mist step","Mercy","Aftershock","Starfall","Second breath"]
const NOTES=[
 "Parrying restores 25 mana for Elara.",
 "Caelen's heavy strikes deal 1 more damage.",
 "Soulfire bolts deal 3 damage instead of 2.",
 "Shift in the air to dash once before touching down.",
 "A successful parry also heals one wound.",
 "Plunge with K to strike within 108 units on landing.",
 "Press I to spend 55 mana on a blast that clears nearby shots.",
 "Press Space in flight for one extra jump as Elara."]
func balance():
 return 3+memories.size()+seals.size()-learned.size()

func book_key(key):
 match key:
  KEY_T,KEY_ESCAPE:book=false
  KEY_LEFT,KEY_A:focus_id=focus_id/4*4+(focus_id+3)%4
  KEY_RIGHT,KEY_D:focus_id=focus_id/4*4+(focus_id+1)%4
  KEY_UP,KEY_DOWN,KEY_W,KEY_S:focus_id=(focus_id+4)%8
  KEY_ENTER,KEY_SPACE:
   if focus_id in learned:
    learned.erase(focus_id)
    learned.erase(focus_id+4)
   elif balance()>0 and (focus_id<4 or focus_id-4 in learned):learned.append(focus_id)

func show_book():
 for i in 2:
  var col=GOLD if i==0 else ICE
  var cx=160+320*i
  draw_texture_rect_region(NAVE,Rect2(i*320,0,320,360),Rect2(180,6+i*470,465,452),Color("887577") if i==0 else Color("6980a3"))
  box(i*320,0,320,360,Color("080a18ad"))
  label("CAELEN" if i==0 else "ELARA",cx,77,15,col)
  label("Steel   /   L   Parry" if i==0 else "Soulfire   /   U   Cast",cx,93,10,Color.WHITE)
  for d in [-1,1]:
   var arm=cx+d*70
   draw_line(Vector2(cx,99),Vector2(arm,114),hue(col,0.55),1)
   draw_line(Vector2(arm,114),Vector2(arm,194),hue(col,0.55),1)
   draw_arc(Vector2(arm,178),3,0,TAU,12,col,1)
 box(319,63,1,175,Color("fbdfbb55"))
 label("T H E   T W O   V O W S",320,27,17,Color("ffe5bb"))
 label("Shared points   "+str(balance())+"     /     +1 for each memory or seal",320,46,11,Color.WHITE)
 for i in 8:
  var col=GOLD if i%4<2 else ICE
  var cx=90+140*(i%4)+40*(int(i%4>=2))
  var py=136+78*(i/4)
  var owned=i in learned
  var locked_node=i>=4 and i-4 not in learned
  var selected=i==focus_id
  box(cx-61,py-22,122,44,Color("0b0b17eb"))
  if selected:veil(Vector2(cx,py),Vector2(97,47),col,0.22)
  draw_rect(Rect2(cx-61,py-22,122,44),col if selected else hue(col,0.35),false,2 if selected else 1)
  label(TITLES[i],cx,py-2,12,Color.WHITE if not locked_node else Color("aaa9b7"))
  label("BOUND" if owned else ("LOCKED" if locked_node else "1 POINT"),cx,py+13,9,col)
 box(0,249,640,111,Color("090b16ee"))
 label(NOTES[focus_id],320,274,12,Color.WHITE)
 var tip="Enter to refund this branch" if focus_id in learned else ("Requires "+TITLES[focus_id-4] if focus_id>=4 and focus_id-4 not in learned else ("Enter to learn" if balance()>0 else "Refund a skill or find a memory"))
 label(tip,320,297,11,ICE if focus_id%4>=2 else GOLD)
 label("Arrows   Select      /      T   Return      /      Rest at a shrine to save",320,337,10,Color("d5c9b8"))

const ACTIONS=preload("res://vows.png")
const RECTS=[
 [3,117,294,312,161,306],[329,64,592,312,471,305],[652,32,909,282,793,292],[967,12,1232,312,1115,305],
 [8,396,311,618,159,608],[315,333,619,618,479,610],[631,318,898,617,793,609],[932,425,1247,617,1083,610],
 [14,714,286,936,158,922],[331,642,587,939,462,931],[641,621,886,877,780,901],[950,641,1225,926,1092,916],
 [6,994,306,1239,157,1223],[312,996,650,1233,461,1221],[652,936,881,1236,776,1225],[927,958,1248,1239,1097,1226]]
func action_cel(index,origin,zoom,tint):
 var p=RECTS[index]
 var rect=Rect2(p[0],p[1],p[2]-p[0],p[3]-p[1])
 var ratio=zoom*0.174
 draw_texture_rect_region(ACTIONS,Rect2(origin+(rect.position-Vector2(p[4],p[5]))*ratio,rect.size*ratio),rect,tint)
 if index==13:
  draw_texture_rect_region(ACTIONS,Rect2(origin+Vector2(189,-169)*ratio,Vector2(36,24)*ratio),Rect2(650,1052,36,24))

var mana=100.0
var soul=[]
var casting=0.0
var burst=0.0
var centre_fx=Vector2.ZERO
var heavy_wave=false
var grace=0.0
var jump_queue=0.0
var air_used=false
var second_used=false
var plunging=false
var chained=false
var combo=0
var walking=false
var gait=0.0
var wave_radius=0.0
var camera_pos=Vector2.ZERO
var last_place=Vector2i(-1,-1)
func follow(dt):
 var target=Vector2(clampf(x-320,0,width()-640),clampf(y-205,minf(0,high()-110),0))
 if last_place!=here or camera_pos.distance_to(target)>200:camera_pos=target
 else:camera_pos=camera_pos.lerp(target,1-exp(-dt*12))
 last_place=here

func leap():
 ground=false
 grace=0
 jump_queue=0
 v=-355
 play(RISE)

func try_jump():
 if clip>=LIGHT or plunging:return
 if ground or grace>0:leap()
 elif ghost and 7 in learned and not second_used:
  second_used=true
  leap()
 else:jump_queue=0.13

func nova(at,radius,power,steel):
 centre_fx=at
 burst=0.32
 heavy_wave=steel
 wave_radius=radius
 if not steel:
  for b in bolts.duplicate():
   if at.distance_to(Vector2(b.x,b.y))<=radius:bolts.erase(b)
 if enemy_hp>0 and at.distance_to(Vector2(ex,268))<=radius:
  deal(power,sign(ex-x),steel)

func invoke(big):
 if not ghost or casting>0 or plunging:return
 if big and 6 not in learned:
  say("Unlock Starfall in the Two Vows   /   T")
  return
 var cost=55 if big else 24
 if mana<cost:
  say("Low mana. Land a sword strike to recover it.")
  return
 mana-=cost
 casting=0.35
 if axis():face=axis()
 if big:nova(Vector2(x,y-23),126,4,false)
 else:soul.append(Vector3(x+face*22,y-30,face*397))

func magic_step(dt):
 casting=maxf(0,casting-dt)
 burst=maxf(0,burst-dt)
 if casting<=0:mana=minf(100,mana+dt*6)
 for i in range(soul.size()-1,-1,-1):
  var b=soul[i]
  b.x+=b.z*dt
  if enemy_hp>0 and abs(b.x-ex)<19 and b.y>=294-(110 if foe==2 else 58) and b.y<=294:
   soul.remove_at(i)
   deal(3 if 2 in learned else 2,sign(b.z),false)
  elif b.x<0 or b.x>width():soul.remove_at(i)
  else:soul[i]=b

func draw_magic():
 for b in soul:
  var p=Vector2(b.x,b.y)
  veil(p,Vector2(33,24),ICE,0.65)
  for i in 14:
   draw_circle(p+Vector2(-i*sign(b.z)*2,sin(i*0.43+t*19)*i*0.21),4-i*0.26,hue(ICE,0.95-i*0.06))
  draw_circle(p,2.6,Color.WHITE)
 if burst>0:
  var q=1-burst/0.32
  var shade=GOLD if heavy_wave else ICE
  var r=wave_radius*(1-pow(1-q,3))
  veil(centre_fx,Vector2(r+10,r+10),shade,0.48*(1-q))
  for i in 12:
   var angle=t*1.4+i*TAU/12
   var end=centre_fx+Vector2.RIGHT.rotated(angle)*r
   draw_line(end,end+Vector2.RIGHT.rotated(angle)*9,hue(shade,1-q),2)
  draw_arc(centre_fx,r+1,0,TAU,64,hue(shade,1-q),2)

# Visual roots are independent of physical collision. The last two columns are
# the planted point (virtual floor in an airborne drawing).
const FLOW=[preload("res://caelen-flow.png"),preload("res://elara-flow.png")]
const ANCHORS=[
 [[20,0,310,312,181,301],[329,0,582,312,477,300],[643,0,916,313,809,301],[957,0,1210,312,1128,300],
 [2,336,329,610,178,599],[329,318,586,616,469,606],[630,339,911,606,786,592],[933,365,1218,610,1088,593],
 [19,647,293,934,159,920],[323,634,585,909,466,920],[633,619,896,874,781,907],[949,618,1245,939,1109,930],
 [8,939,290,1250,169,1237],[295,940,609,1250,459,1236],[618,937,936,1250,789,1237],[936,986,1242,1250,1089,1237]],
 [[39,0,282,310,165,298],[345,0,600,310,478,297],[674,0,909,308,799,296],[998,0,1222,309,1110,296],
 [8,320,312,605,165,592],[344,315,590,616,483,608],[637,318,916,607,783,592],[950,335,1211,604,1087,591],
 [38,616,279,939,170,928],[333,615,593,916,474,914],[648,615,899,880,787,896],[953,618,1208,939,1091,925],
 [20,942,279,1251,160,1240],[319,942,600,1250,470,1238],[622,937,935,1250,776,1239],[947,951,1236,1250,1097,1240]]]
func flow_cel(side,id,origin,zoom,tint):
 var p=ANCHORS[side][id]
 var src=Rect2(p[0],p[1],p[2]-p[0],p[3]-p[1])
 var ratio=zoom*0.174
 draw_texture_rect_region(FLOW[side],Rect2(origin+(src.position-Vector2(p[4],p[5]))*ratio,src.size*ratio),src,tint)

# Signed indices distinguish the added drawings from the original running sheet.
const STRIDES=[[0,1,2,-9,3,22,4,5,6,-8,7,-6],[0,1,2,-10,3,24,4,5,6,-6,25,7]]
# Root corrections measured against the centre of the helmet and hairline.
const REGISTRATION=[
 [[0,0],[1,0],[0,0],[1,0],[0,0],[0,-1],[1,0],[1,0],[0,0],[-1,-2],[1,1],[-3,-5]],
 [[0,0],[0,0],[0,0],[3,2],[0,0],[3,2],[0,0],[0,0],[0,0],[0,0],[2,2],[0,0]]]
var pivot_time=0.0
var brake_time=0.0
var start_time=0.0
var last_direction=0
var walk_phase=0.0
var buffered=0
var remaining=0.0
var prior=Vector2.ZERO
var prior_cam=Vector2.ZERO
var prior_room=Vector2i(-10,-10)
var render_fraction=1.0

func _process(_delta):
 if book or atlas or gallery or pause_hit>0:return
 if not is_physics_processing():return
 render_fraction=clampf(Engine.get_physics_interpolation_fraction(),0,1)
 queue_redraw()

func feet():
 var foot=y
 if ground and not climbing:
  var room_name=rooms[here][1]
  if room_name=="First Vow" and x>=455 and x<=580 and y>=246:
   foot=clampf(294-(x-455)*0.4,246,294)
  if room_name=="Broken Bridge" and x>=61 and x<=191 and y>=246:
   foot=clampf(246+(x-66)*0.4,246,294)
 return Vector2(x,foot)

func step_transition(dt,dx):
 pivot_time=maxf(0,pivot_time-dt)
 brake_time=maxf(0,brake_time-dt)
 start_time=maxf(0,start_time-dt)
 if not ground or clip>RUN:
  pivot_time=0
  brake_time=0
  start_time=0
 elif dx!=last_direction:
  if dx==0 and abs(stride)>65:
   brake_time=0.085 if ghost else 0.115
   start_time=0
   pivot_time=0
  elif dx!=0:
   brake_time=0
   if dx!=face and (abs(stride)>10 or last_direction!=0):
    pivot_time=0.068 if ghost else 0.092
   start_time=pivot_time+(0.055 if ghost else 0.084)
 last_direction=dx

func try_pending(dt):
 if not buffered:return
 remaining-=dt
 if remaining<=0 or clip in [DEATH,HURT] or climbing:
  buffered=0
 elif clip<LIGHT and casting<=0.14:
  var event=InputEventKey.new()
  event.keycode=buffered
  event.pressed=true
  buffered=0
  _input(event)
