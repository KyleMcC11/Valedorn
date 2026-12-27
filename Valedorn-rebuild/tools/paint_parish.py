"""The Weeping Parish, room by room. python3 paint_parish.py [room ...]   (all of them when none is named)
Every room is its own composition; only the hand that lays the stone is shared (paintkit.py)."""
import sys,numpy as np,paintkit as k
from paintkit import *
from flat import noise as smooth
def begin(*a):
    k.begin(*a)
    for n in 'H W xx yy B F R D S'.split(): globals()[n]=getattr(k,n)
# ---- where it begins: a nave open to the great figure that holds the two rings
def first_vow():
    begin('First Vow','dusk',101);wall(.5);Y=300
    d=arch(216,148,176,300,1.12);surround(d,216,148,176,300,15);B.cut(d<=0);band(B,40,400,300,((4,6),(6,3)))
    for s in(-1,1): column(B,216+s*160,9,176,300,1,8,(),0,5);capital(B,216+s*160,9,166,1)
    for cx in(566,684): window(cx,37,112,214,.12)
    for cx in(916,1130): window(cx,42,108,196,.2)
    niche(430,34,196,300,0,.0);statue(430,300,70,t=-.02)
    arcade(500,860,11,236,290,(1,2,4,5,8,9),-.02);band(B,500,860,290,((3,5),(7,3)));band(B,400,1270,226,((2,3),(3,6),(3,3)))
    niche(1022,26,150,250,76);arcade(884,980,3,214+6,258,(0,2));arcade(1066,1260,6,220,258,(1,3,4))
    xs=(20,404,498,625,745,862,990,1056,1200,1262)
    for x in(404,498,625,745,862,985,1062,1200): shaft(x,7 if x in(404,862) else 5,96,260 if x>870 else 300,cap=92)
    vault((404,498,625,745,862,985,1062,1200,1290),92,36);cracks(12);effigy(120,300,84,-.04)
    footing(((60,20,330,352,0),));haunch(20,40,1,70,64);haunch(1260,40,-1,54,52);corbels(420,1240,40,24);debris((22,60,300,16),(836,866,300,8),(1150,1190,260,8),(560,600,300,5))
    D['crows']=[];crows((300,298,0),(1022,146,0));D['ropes']=[[250,40,70,0],[812,40,96,0]];D['cloths']=[[500,110,74,0],[862,110,60,1],[1200,106,66,0]];D['drips']=[[352,44,300],[1236,44,260]]
    near(('arch',1440,330,170,170,1),('censer',620,96,120),('grille',760,330,8),('briar',0,330,1),('column',1190,352,1),('chain',980,120,130));finish()
# ---- the low church under the floor: squat pillars, the dead on their shelves
def undercrypt():
    begin('Undercrypt','crypt',102);wall(.9,1.5)
    xs=[60+i*166 for i in range(8)]
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        m=(a+b)/2;deep(m,62,176,300,0,1.03,i%2==0,9)
        if i in(0,2,5):
            for q in range(3): y=206+q*32;z=(arch(m,62,176,300,1.03)<-3)&box(m-54,y+19,m+54,y+24);B.put(z,8,1,-.02);u=(xx-m+46)/92;hg=np.interp(u,[0,.05,.15,.22,.45,.75,.95,1],[0,6,8,5,9,6,7,0]);B.put((u>0)&(u<1)&(yy>y+19-hg)&(yy<y+19)&(arch(m,62,176,300,1.03)<-3),9+np.sin(xx*.8+yy*.2)*1.3,BONE,-.16)
        elif i==3: ossuary(m-50,m+50,206,5,18,-.06)
        elif i==6: niche(m,24,214,296,66,-.02)
        else: mourner(B,m,298,92,0,-.02,4)
    for x in xs: column(B,x,15,150,300,1,8,(),-.03,6);capital(B,x,15,140,1,-.02);base(B,x,15,300,1,-.03)
    vault(xs+[1300],140,38,-.04);band(B,0,1280,150,((2,2),),t=-.05);cracks(12,40,140)
    for x in(143,475,807): roots(B,x,40,5,120,WOOD,2.6,t=-.10)
    footing();corbels(20,400,40,23);corbels(840,1240,40,23)
    for x,y in((440,100),(790,120)): roots(F,x,y,5,46,WOOD,2.4,t=-.14)
    debris((22,60,300,14),(210,236,300,8),(870,900,300,8),(1220,1256,300,12),(560,650,300,9))
    for x in(143,309,641,807,973): lamp(x+30,286,90,1.1,'fire');D['flames']+=[[x+28,290,298],[x+34,287,298],[x-40,291,298]];glow(x+30,280,60,.09)
    D['ropes']=[[352,40,54,0],[690,40,72,0],[1150,40,60,0]];D['cloths']=[[226,150,60,0],[1056,150,72,1]];D['drips']=[[312,44,300],[660,44,300],[902,44,300],[1090,44,300]]
    near(('grille',250,330,14),('roots',640,0,4,110),('chain',1010,130,140),('column',1420,350,-1),('briar',1626,300,-1),('censer',150,110,120));finish()
# ---- the grave they shared
def burial_vault():
    begin('Burial Vault','crypt',103);wall(.3,1.6);cx=320
    d=np.hypot(xx-cx,(yy-172)*1.05)-96;B.put((d>0)&(d<12),8-abs(d-6)*.6,1,.02);B.put((d>12)&(d<15),12,1,.08);B.put(d<=0,1+smooth(H,W,8,8,4)*.4,0,-.02);an=np.arctan2(yy-172,xx-cx);B.put((d>0)&(d<12)&(abs((an/np.pi*14)%1-.5)>.44),3,1,-.12);B.put((d<-6)&(d>-9),4,1,.02)
    for k0,x in enumerate((282,358)): q=abs(np.hypot(xx-x,yy-172)-46);z=q<8;over=(yy<172) if k0 else (yy>=0);z&=over|(abs(np.hypot(xx-282,yy-172)-46)>=8);B.put(z,9+np.sqrt(np.maximum(0,64-q*q)),GOLD,-.20)
    for s in(-1,1): statue(cx+s*150,300,104,t=0.)
    niche(70,26,190,300,86);niche(570,26,190,300,86);band(B,20,620,96,((2,3),(3,6),(3,3)));band(B,20,620,276,((3,3),(4,5),(3,2)))
    for x in(20,122,222,418,518,620): shaft(x,5,110,300,cap=104)
    for x in(122,222,418,518): rib(x,104,x+(cx-x)*.55,36,2.2)
    effigy(300,300,116,.02);cracks(9)
    for x in(250,272,384,402,446,205):       # lilies have found the light
        for j in range(3): a=-np.pi/2+R.uniform(-.5,.5);n=R.uniform(18,44);p=[(x+j*5,300),(x+j*5+np.cos(a)*n*.5,300+np.sin(a)*n*.6),(x+j*5+np.cos(a)*n,300+np.sin(a)*n)];seg(B,p,1.1,.8,LEAF,14,-.02);[seg(B,[p[-1],(p[-1][0]+np.cos(a+b)*7,p[-1][1]+np.sin(a+b)*7)],1.7,.5,BONE,16,.16) for b in(-1,-.4,.3,.9)]
        ivy(B,x,276,22)
    footing();haunch(20,40,1,60,58);haunch(620,40,-1,60,58)
    for x in(236,364): roots(F,x,40,7,86,WOOD,3,t=-.12)
    D['shafts']=[[246,30,352,30,40,270,1.5]];lamp(300,120,190,1.3);glow(310,140,150,.15);D['drips']=[[236,48,300],[588,44,300]];D['ropes']=[[96,40,60,0],[548,40,50,0]];crows((170,190,0),(470,190,0));debris((22,50,300,14),(590,618,300,12))
    near(('roots',300,0,7,70),('briar',0,330,1),('briar',640,330,-1),('grille',420,334,6));finish()
# ---- the bridge: nothing left of the roof, and the drowned city below
def broken_bridge():
    begin('Broken Bridge','dusk',104);wall(.55)
    for i,cx in enumerate((126,322,518,756,972,1160)): window(cx,70 if i<3 else 74,150,268,None,(0,1.2,.5,1.5,.8,0)[i],1.2,13,light=.8)
    for x in(28,224,420,628,864,1070,1252): column(B,x,12,60,300,1,8,(130,),0,6);capital(B,x,12,118);base(B,x,12,268)
    band(B,0,1280,268,((3,5),(4,8),(4,4)));arcade(0,1280,44,282,330,(),-.03);band(B,0,1280,330,((4,5),(4,2)),t=-.06);B.put(yy>338,0,DARK,-.1);[seg(B,[(x,360),(x+R.uniform(-8,8),338+R.uniform(0,10))],1.6,.6,LEAF,2,-.05) for x in range(244,460,7)]
    broken_top(30,17,5);z=smooth(H,W,30,900,77);cracks(6,20,120)
    for x,h in((126,34),(518,26),(1160,38)): pass
    for x in(224,628,1070): ivy(B,x-14,70,90);ivy(B,x+12,64,50)
    footing();haunch(20,180,1,1,1)
    for x0,x1 in((240,300),(400,460)):    # the piers of the bridge, seen where the road has dropped away
        pass
    debris((22,50,260,12),(212,238,260,8),(462,500,260,9),(600,638,260,10),(1102,1140,260,9),(1220,1250,260,10))
    for x in(238,462,638,1102): ivy(F,x,262,44,None,LEAF,-.05)
    crows((224,116,0),(628,116,0),(700,266,0),(990,266,0),(1070,116,0),(330,266,0));D['cloths']=[[224,140,90,0],[628,140,104,1],[864,140,84,0],[1070,140,96,1]];D['ropes']=[[322,56,70,1],[972,70,60,1]]
    near(('briar',0,300,1),('grille',330,326,7),('column',980,350,1),('briar',1500,330,-1),('rags',1240,0,120,70),('chain',620,90,100));finish()
# ---- a cloister walk, kept as they left it
def west_walk():
    begin('West Walk','dusk',105);wall(.35)
    for cx in(98,232,366): window(cx,44,134,214,None,0,1.2,9,light=.9)
    niche(470,36,150,260,0);statue(470,260,74);window(576,22,112,190,.05,saints=False)
    for x in(26,165,299,428,520,628): shaft(x,6,100,260,cap=96)
    vault((26,165,299,428,520,628),96,36);arcade(34,424,15,226,256,(1,3,6,8,11,13));band(B,20,428,214,((3,5),(4,3)));band(B,520,630,206,((3,5),(3,3)));arcade(526,624,4,216,256,(1,2));cracks(6)
    footing(((110,22,292,350,54),(500,34,296,350,'skulls')));slab(260,360,260,'gap');slab(260,320,300,'l');corbels(24,618,40,22);debris((22,44,260,8),(590,618,260,8),(380,404,260,5))
    D['cloths']=[[165,112,62,0],[299,112,70,1]];D['ropes']=[[232,40,60,0]];crows((98,212,0),(366,212,0));D['drips']=[[340,44,260]]
    near(('arch',640,320,170,170,1),('grille',60,330,9),('censer',400,84,100));finish()
# ---- the forge he left lit
def smithy():
    begin('Smithy','forge',106);wall(1.1,1.6);xs=(150,236,404,618)
    # the hood: a chimney broad as a chapel
    h=(abs(xx-512)<54+np.clip(yy-120,0,70)*.62)&(yy>40)&(yy<196);B.put(h,10+smooth(H,W,8,6,3)*.5,1,-.06);hh,ht=k.courses(60,10,14,16,30);B.put(h&(yy<184),9+hh*.8,1,ht-.09);band(B,410,614,186,((3,5),(5,9),(5,5)),1,12)
    d=arch(512,72,250,300,1.0);B.put(box(414,196,610,300),4+hh*.7,1,ht-.12);surround(d,512,72,250,300,8);B.put(d<=0,0,3,-.12);u=np.hypot((xx-512)/66.,(yy-300)/40.);e=smooth(H,W,4,3,8);ci,cg=k.rubble(71,11,9);co=(u+e*.07<1)&(d<0);B.put(co,5+np.minimum(cg,3)*1.2,WOOD,-.24+(ci*7.7%1)*.10);hot=co&(cg<2.6-1.7*u+e*.35);B.put(hot,3,RED,-.02+.20*(1-u));B.put(co&(cg<1.7-1.6*u+e*.3),3,GOLD,-.04+.16*(1-u));B.put(co&(ci%5==0)&(u<.75),5,RED,.0)
    for x,s in((206,1),(366,-1)): niche(x,22,226,300,0,-.02)
    for j in range(5): x=170+j*17;column(B,x,1.4,110,156+j%3*9,IRON,9,(),.1);B.put((abs(xx-x)<4)&(abs(yy-150-j%3*9)<4+j%2*3),10,IRON,.1)
    B.put(box(154,106,256,111),9,WOOD,.05)
    for x in(156,268,392,628): shaft(x,6,90,300,cap=84,t=-.06)
    B.put(box(20,220,142,226),6,1);niche(72,30,262,300,0,-.04);ossuary(26,136,232,1,12,-.05);cracks(6);B.put(box(140,206,404,209),7,IRON,0)
    wheel=np.hypot(xx-206,yy-190);B.put((wheel<34)&(wheel>27),9-abs(wheel-30),IRON,.05);an=np.arctan2(yy-190,xx-206);B.put((wheel<28)&(abs(((an/np.pi*4)+.5)%1-.5)*wheel*.78<2),8,IRON,.04);B.put(wheel<7,12,IRON,.1)
    footing(((70,30,66,150,74),));column(F,320,11,28,300,2,8,[y for y in range(70,290,60)],-.12,4);base(F,320,11,300,2,-.08)
    slab(320,380,0,'r')
    for y in(80,180): slab(260,320,y,'r')
    for y in(120,240): slab(320,380,y,'l')
    haunch(140,40,1,40,44);haunch(620,40,-1,50,50);debris((22,60,300,10),(590,618,300,14),(150,180,300,8))
    lamp(512,270,260,1.7,'fire');glow(512,280,140,.16);glow(300,270,150,.08);D['embers']=[[512,280,60]];D['ropes']=[[430,40,96,0],[232,40,40,0],[592,40,120,0]];D['cloths']=[]
    near(('chain',470,120,130),('chain',488,90,100),('grille',430,330,8),('pillar',14,0,16));finish()
# ---- a chapel the great tree has eaten
def tree_of_vows():
    begin('Tree of Vows','roots',107);wall(.45,1.4)
    window(120,72,196,420,None,1.3,1.2,13);window(440,72,196,420,None,.6,1.2,13);rose(280,70,40,.9,.5)
    for cx,f in((70,64),(180,0),(400,72),(500,0)): niche(cx,24,520,620,f)
    band(B,20,540,434,((3,4),(4,7),(4,3)));arcade(20,540,18,452,488,(2,5,6,11,15));band(B,20,540,488,((3,5),(5,3)))
    for x in(20,214,346,540): shaft(x,8,60,620,cap=150)
    vault((20,214,346,540),150,36);cracks(12)
    for x in(60,150,240,330,470): roots(B,x,40,3,240,WOOD,3.4,t=-.12)
    footing(((90,26,652,700,40),(590,24,200,300,82),(590,24,380,480,82)))
    # the trunk: bark in long ropes, two names cut into it
    def bough(x0,x1,y,way,limb):
        inn=x0 if way>0 else x1;n=x1-x0
        for j,(r0,r1,sag) in enumerate(((13,6,26),(8,3,44))): p=[(300+(inn-300+way*n*q*.98)*1. if q>0 else 300,y+12+sag*(1-q)**1.6+2*np.sin(q*9+j)) for q in np.linspace(0,1,14)];p=[(300+((inn+way*n*.97)-300)*q,y+10+r0*(1-q)*.6+(sag+34)*(1-q)**1.7) for q in np.linspace(0,1,16)];limb and seg(F,p,r0,r1,WOOD,8-j*3,-.12-j*.05)
        if limb: return
        t=(xx>=x0)&(xx<x1);b=smooth(H,W,7,3,int(y));F.put(t&(yy>=y-1)&(yy<y+9+b*2),14+b*1.4+np.sin(xx*.35)*.7,WOOD,-.01+np.where(yy<y+2,.20,0)-np.clip(yy-y-3,0,9)*.012);F.put(t&(yy>=y-2)&(yy<y+1)&(smooth(H,W,5,1,int(y)+3)>-.2),18,LEAF,.06)
        for x in np.arange(x0+8,x1,15): roots(F,x,y+8,1,R.uniform(16,50),WOOD,2,t=-.12);ivy(F,x+4,y+8,R.uniform(8,30),None,LEAF,-.04)
    # red leaves: behind the boughs, thick where the light reaches them
    def leaves(P,cx,cy,rx,ry,n,mat=RED,t=0.):
        for _ in range(n):
            a,q=R.uniform(0,6.28),R.uniform(0,1)**.6;x,y=cx+np.cos(a)*q*rx,cy+np.sin(a)*q*ry;r=R.uniform(2.4,4.6);b=slice(max(0,int(y-6)),max(0,int(y+7))),slice(max(0,int(x-6)),max(0,int(x+7)))
            if P.h[b].size==0: continue
            z=(abs(xx[b]-x)+abs(yy[b]-y)*1.3+.5*(xx[b]-x)*np.sign(np.cos(a)))<r;z&=~S[b];P.h[b]=np.where(z,8+R.uniform(0,4)-abs(xx[b]-x)*.5,P.h[b]);P.m[b]=np.where(z,mat,P.m[b]);P.t[b]=np.where(z,t-.20-.16*(y-cy)/ry+R.uniform(-.08,.10),P.t[b])
    for c in((120,92,96,44,520),(214,70,80,30,300),(420,86,110,40,560),(510,140,36,50,170),(48,150,34,56,170),(440,176,54,20,120),(180,300,46,18,90),(430,416,46,16,80),(170,536,40,14,70)): leaves(B,*c)
    B_=((260,400,40,1),(340,460,140,1),(140,260,260,-1),(340,460,380,1),(140,260,500,-1))
    for a in B_: bough(*a,True)
    cx=300+16*np.sin(yy*.012)+smooth(H,W,900,30,9)*4;w=25+30*np.clip((yy-520)/100,0,1)**2.2+12*np.clip((140-yy)/100,0,1);u=(xx-cx)/w;z=(abs(u)<1+.05*smooth(H,W,3,14,8))&(yy<622)&~S;g=np.sin(u*9+np.sin(yy*.03+u*2)*1.4+smooth(H,W,6,24,5)*.8);F.put(z,6+np.sqrt(np.maximum(0,1-np.minimum(1,u*u)))*w*.62+g*2.3,WOOD,-.12+.05*g)
    kn=np.hypot((xx-cx-4)/10.,(yy-350)/14.);F.put(kn<1,8,DARK,.0);F.put((kn>=1)&(kn<1.5),24-abs(kn-1.2)*8,WOOD,.05)
    for a in B_: bough(*a,False)
    for c in((268,30,40,16,90),(440,150,30,12,36),(156,270,28,12,34),(446,390,26,11,30),(152,508,24,10,26)): leaves(F,*c,t=.06)
    D['petals']=[[26]]
    for a in((230,618,-1),(380,618,1)):
        for j in range(4): p=[(300+a[2]*20,570+j*9)];x,y=p[0];[p.append((x:=x+a[2]*R.uniform(6,12),y:=min(619,y+R.uniform(2,9)))) for _ in range(9)];seg(F,p,9-j,2.5,WOOD,7+j,-.10)
    debris((22,60,620,16),(500,538,620,14))
    crows((372,38,1),(150,258,1),(448,378,1),(120,418,0),(440,418,0));D['ropes']=[[70,40,150,0],[500,40,110,0]];D['cloths']=[[160,512,70,0],[246,272,50,1],[440,392,64,0],[214,170,90,1]];D['drips']=[[90,44,620],[520,44,620]]
    lamp(300,340,200,.5)
    near(('roots',110,0,5,160),('roots',560,0,5,120),('briar',0,520,1),('briar',640,700,-1),('grille',300,810,7));finish()
# ---- where the water is let in: a drowned charnel hall
def floodgate():
    begin('Floodgate','crypt',108);wall(1.2,1.3)
    # the sluice: two leaves of iron between towers, and the wheel that lifts them
    B.put(box(60,110,204,300),3,3,-.02)
    for j in range(6): x=72+j*24;B.put((abs(xx-x)<9)&(yy>116)&(yy<300),8-abs(xx-x)*.12,IRON,-.02+.02*(j%2));B.put((abs(xx-x)<9)&(((yy-116)%36)<3),11,IRON,.08)
    for x in(52,212): column(B,x,14,70,300,1,10,(),0,5);capital(B,x,14,62)
    q=np.hypot(xx-132,yy-92);an=np.arctan2(yy-92,xx-132);B.put((q<40)&(q>32),13-abs(q-36),IRON,.08);B.put((q<33)&(abs(((an/np.pi*4))%1-.5)*q*.78<2.4),12,IRON,.05);B.put(q<9,17-q*.5,IRON,.12);B.put((q>39)&(q<46)&(((an/np.pi*12)%1)<.5),10,IRON,.05)
    for i,m in enumerate((330,498,666,834)): deep(m,64,170,300,0,1.03,i%2==1,10);(ossuary(m-50,m+50,204,3,18,-.05) if i in(0,2) else mourner(B,m,298,96,0,-.03,4))
    xs=(250,414,582,750,918)
    for x in xs: column(B,x,14,150,300,1,8,(),-.03,6);capital(B,x,14,140);base(B,x,14,300)
    vault(xs+(1034,),140,38,-.05);ossuary(1086,1256,96,10,19,-.03,5.);B.t[box(1086,90,1256,300)]-=np.clip((yy[box(1086,90,1256,300)]-200)/100,0,1)*.08;niche(1170,30,214,300,80,0.);niche(980,28,130,240,72)
    wl=(yy>262+smooth(H,W,20,900,5)*4)&(xx<930);B.t[wl]-=.09;B.m[wl&(B.m==0)&(smooth(H,W,9,4,6)>.6)]=LEAF
    for x in(300,470,640,800): ivy(B,x,60,R.uniform(40,110));roots(B,x+30,40,3,90,WOOD,2.2,t=-.12)
    footing();corbels(24,556,40,23);corbels(664,1036,40,23);haunch(560,40,-1,40,44);haunch(660,40,1,40,44)
    for x in(200,400,900): roots(F,x,40,4,52,WOOD,2.4,t=-.13)
    debris((22,46,300,8),(785,818,300,12),(1090,1130,300,14),(1230,1256,300,10));D['shafts']=[[566,30,652,30,-40,270,1.2]];lamp(604,110,170,.9);glow(604,150,120,.12)
    for x in(330,666,1170): lamp(x,280,100,1.2,'fire');D['flames']+=[[x-38,291,299],[x-32,288,299],[x+36,290,299]];glow(x,276,70,.09)
    D['ropes']=[[132,132,60,0],[760,40,84,0],[1130,40,46,0]];D['drips']=[[240,44,300],[372,44,300],[540,44,300],[720,44,300],[870,44,300]];D['cloths']=[[414,152,60,1],[750,152,72,0]]
    near(('roots',420,0,5,120),('grille',560,336,8),('chain',900,140,150),('chain',918,100,110),('briar',1500,330,-1),('censer',1250,96,110));finish()
# ---- the ward: a hall of prayer turned into a hall of beds
def sick_ward():
    begin('Sick Ward','ward',109);wall(.25,1.7,-.01)
    for i,cx in enumerate((116,276,436,596,756,916,1220)): window(cx,40 if cx<1200 else 24,112,196,(.05,.5,.15,.1,.45,.1,.1)[i],saints=i in(0,3,5,6),light=1.)
    for x in(28,196,356,516,676,836,996,1176,1262): shaft(x,6,96,260,cap=90)
    vault((28,196,356,516,676,836,996,1176,1280),90,36);band(B,0,1280,208,((3,4),(3,6),(3,3)))
    for x in(76,156,236,312,470,556,640,800,880,960): bed(x,260,66,x not in(156,640,880))
    niche(1086,40,150,260,0);statue(1086,260,78);arcade(1184,1256,3,222,256,(1,));cracks(10)
    for x in(116,276,596,916): B.put((abs(xx-x)<1.4)&box(0,214,W,236),10,WOOD);B.put((abs(yy-220)<1.4)&(abs(xx-x)<6),10,WOOD)
    footing();slab(760,820,220,'chain',40);corbels(24,1256,40,24);haunch(20,40,1,50,50);haunch(1260,40,-1,50,50);debris((338,358,260,6),(462,480,260,6),(700,718,260,6),(860,884,260,8),(1236,1256,260,8))
    D['cloths']=[[196,108,120,0],[356,108,96,1],[516,108,124,0],[676,108,90,1],[836,108,120,0],[996,108,104,1]];D['ropes']=[[416,40,54,0],[540,40,70,0]];D['drips']=[[404,44,300],[742,44,300]];crows((276,194,0),(756,194,0))
    near(('rags',90,0,110,96),('rags',700,0,130,84),('grille',470,332,8),('column',1100,352,-1),('rags',1420,0,110,100),('censer',340,96,110));finish()
# ---- his theatre: a rose of sick light, and everything he could not cure
def plague_doctor():
    begin('Plague Doctor','ward',110);wall(.2,1.8);rose(320,138,70,.12,1.)
    for cx in(104,536): window(cx,38,116,206,.1)
    for x in(26,168,226,414,472,614): shaft(x,7,92,260,cap=86)
    rib(168,86,250,36);rib(226,86,190,36,1.8);rib(414,86,450,36,1.8);rib(472,86,390,36);rib(26,86,90,36);rib(614,86,550,36)
    band(B,20,620,222,((3,4),(3,7),(3,4)));arcade(232,408,7,236,258,());arcade(32,164,5,236,258,(1,3));arcade(478,610,5,236,258,(0,2,4))
    for x in(196,444): niche(x,17,130,212,58)
    cracks(6);footing(((80,24,292,350,'skulls'),(320,60,296,352,'skulls'),(560,24,292,350,'skulls')));corbels(24,616,40,22);haunch(20,40,1,56,54);haunch(620,40,-1,56,54);debris((22,46,260,8),(592,618,260,10))
    D['cloths']=[[168,104,96,0],[472,104,90,1]];D['ropes']=[[60,40,70,0],[584,40,84,0]];crows((104,204,0),(536,204,0),(320,220,0))
    near(('rags',0,0,90,80),('rags',560,0,90,92),('grille',40,336,5),('grille',500,336,6));finish()
# ---- the tower above the tower: wind, and a bell nobody rings
def bell_tower():
    begin('Bell Tower','tower',111);wall(.5)
    window(196,64,150,330,None,0,1.25,13);window(470,64,150,330,None,.7,1.25,13)
    for cx in(130,240,430,530): slit(cx,430,486,12)
    niche(230,26,560,656,76);niche(430,26,560,656,76);window(530,30,560,628,.2);window(110,30,560,628,.25)
    band(B,20,620,346,((3,4),(3,7),(4,4)));arcade(24,618,21,364,400,(2,5,6,9,13,17,18));band(B,20,620,400,((3,5),(4,3)));band(B,20,620,520,((3,4),(4,6),(3,3)))
    for x in(26,333,614): shaft(x,8,60,660,cap=140)
    # the frame that carries the bell
    for y in(52,): B.put(box(180,y,486,y+13),16+smooth(H,W,20,2,4)*.8,WOOD,-.02)
    for s,x in((1,196),(-1,470)): seg(B,[(x,150),(x+s*92,62)],6,6,WOOD,10,-.04);B.put((abs(xx-x)<7)&box(0,52,W,330),14-abs(xx-x)*.2,WOOD,-.03)
    cracks(10);footing(((500,50,690,718,0),));slab(260,400,660,'gap')
    haunch(140,360,-1,1,1);corbels(142,618,40,24);haunch(620,40,-1,56,54);debris((22,50,660,12),(590,618,660,12),(146,170,660,5),(100,138,260,6))
    crows((196,328,0),(470,328,0),(250,50,0),(110,626,0),(530,626,0));D['ropes']=[[330,130,250,1],[560,40,120,0],[96,40,90,0]];D['cloths']=[[333,156,110,0],[60,372,80,1],[590,412,90,0]];D['drips']=[[170,364,660]]
    near(('arch',560,240,190,170,1),('chain',200,420,300),('censer',560,560,260),('briar',640,760,-1),('column',120,850,1),('grille',300,830,8));finish()
# ---- the last chapel under the sky
def belfry():
    begin('Belfry','tower',112);wall(.3)
    niche(190,40,150,260,0);window(80,30,120,212,.15);window(300,34,116,206,None,0);window(384,26,116,206,None,.4);niche(470,36,150,260,0);statue(470,260,78);window(572,32,116,206,.12)
    for x in(26,130,250,344,420,520,618): shaft(x,6,96,260,cap=90)
    vault((26,130,250,344,420,520,618),90,36);band(B,20,132,222,((3,5),(4,3)));band(B,250,424,218,((3,5),(4,3)));band(B,520,620,218,((3,5),(4,3)));arcade(254,420,7,230,258,(1,4));arcade(526,616,4,230,258,(0,2));cracks(6)
    footing(((150,34,292,350,54),(520,40,294,350,'skulls')));slab(320,380,260,'gap');corbels(24,616,40,22);debris((22,46,260,8),(594,618,260,8))
    crows((300,204,0),(384,204,0));D['ropes']=[[226,40,66,0],[540,40,60,0]];D['cloths']=[[250,106,72,1],[420,106,84,0]]
    near(('censer',560,90,100),('grille',100,332,9));finish()
# ---- the treasury: what they thought worth saving
def reliquary():
    begin('Reliquary','dusk',113);wall(.4,1.7)
    for x in(110,330,440,550):
        niche(x,30,104,176,0,0,1.25)
        if x==110: q=np.hypot(xx-x,yy-96);B.put((q>17)&(q<21),8,GOLD,-.05);B.put((abs((np.arctan2(yy-96,xx-x)/np.pi*12)%1-.5)<.16)&(q>21)&(q<30),7,GOLD,-.02);continue
        for y,n in((128,3),(152,4),(175,3)):
            B.put(box(x-27,y,x+27,y+3),9,WOOD,.02)
            for j in range(n):
                X=x-20+j*(40/(n-1));kind=R.integers(3);hgt=R.uniform(10,17)
                if kind==0: skull(B,X,y-6,4.6,.06)
                elif kind==1: B.put((abs(xx-X)<3.4)&(yy>y-hgt)&(yy<y),10-abs(xx-X)*.6,GOLD,-.10);B.put((abs(xx-X)<4.8)&((abs(yy-y+1)<1.4)|(abs(yy-y+hgt)<1.4)),12,GOLD,0);B.put((abs(xx-X)<1.6)&(yy>y-hgt+4)&(yy<y-4),6,RED,.05)
                else: B.put((abs(xx-X)<1.2)&(yy>y-hgt-3)&(yy<y),10,GOLD,0);B.put((abs(yy-y+hgt-2)<1.2)&(abs(xx-X)<5),10,GOLD,0);B.put(np.hypot(xx-X,(yy-y+1)*2)<5,9,GOLD,-.05)
    window(220,34,104,150,.05,saints=True,light=1.1)
    for x in(26,166,274,385,495,612): shaft(x,5,84,180,cap=80)
    vault((26,166,274,385,495,612),80,34);cracks(3)
    footing(((110,30,232,330,84),(270,44,240,336,'skulls'),(430,44,240,336,'skulls'),(570,28,232,330,84)));corbels(24,616,40,20);debris((22,44,180,7),(596,618,180,5))
    D['ropes']=[[300,40,34,0]];D['cloths']=[[166,92,56,0],[385,92,50,1]];lamp(330,150,120,.8,'fire');lamp(550,150,120,.8,'fire');near(('chain',90,70,80),('censer',520,30,60),('grille',200,332,10));finish()
ALL=[first_vow,undercrypt,burial_vault,broken_bridge,west_walk,smithy,tree_of_vows,floodgate,sick_ward,plague_doctor,bell_tower,belfry,reliquary]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
