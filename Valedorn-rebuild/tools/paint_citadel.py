"""The Crimson Citadel, room by room. python3 paint_citadel.py [room ...]
Built by soldiers: horseshoe arches in striped stone, battlements, armour, and the machines that melted the bells."""
import sys,numpy as np,cv2,paintkit as k
from paintkit import *
from flat import noise as smooth
ROCK='130a0c 2a181a 4a2c29 75493b a47052 cc9a6d f2d0a0';SOOT='0a080a 151114 221b1e 342a2c 4c3f3f 6b5b58 948480'
k.MOODS.update({
 'rampart':{WALL:'12090f 22101a 381a23 54292d 73403a 945f50 ba8b70',TRIM:'150b10 29151b 432428 623835 845349 a87763 d3aa8a',STONE:ROCK,DARK:'0a0609 130b0f 1c1015 28171b 372124 4a2f30 634344',BLUE:'1a0a0c 35120f 5c2014 8f3a1c c26a2e e8a350 fbdc9a'},
 'keep':{WALL:'0c070b 190c13 2a131c 3f1d26 572c33 754145 9b6763',TRIM:'0f080b 211317 372227 523739 71524f 95736b c2a596',STONE:ROCK,DARK:'080508 100a0e 181016 23161d 312027 442f35 5e4549',BLUE:'1a070a 360c11 5f141a 8f2424 bd4a33 e2874f f9cd90'},
 'foundry':{IRON:'0a090b 17151a 26232a 3a363d 57525a 7f7980 b3acad',WALL:'09080a 141014 211a1d 322829 473a39 625250 877570',TRIM:'0b090b 181316 282023 3c3132 554645 746260 9d8a83',STONE:ROCK,DARK:SOOT,BLUE:'1a0c08 381a0c 663010 9d5418 cf8a30 efc05c fff0b0'}})
def begin(*a):
    k.begin(*a)
    for n in 'H W xx yy B F R D S'.split(): globals()[n]=getattr(k,n)
def horseshoe(cx,half,spring):
    """distance outside the opening; the round of the arch swells past its own pillars"""
    r=half*1.1;c=spring-r*.42;return np.where(yy<spring,np.hypot(xx-cx,yy-c)-r,abs(xx-cx)-half*.93)
def shoe(cx,half,spring,foot,fill='open',light=1.,lip=13,lean=-.3,t=0.,fig=0):
    """fill: open to the sky, glass, or dark"""
    d=np.maximum(horseshoe(cx,half,spring),yy-foot);r=half*1.1;c=spring-r*.42;an=np.arctan2(c-yy,xx-cx);n=max(9,int(half*.42)|1);v=np.floor(((an+.6)/(np.pi+1.2))*n);up=yy<spring;w=(d>0)&(d<lip)&up
    B.put(w,7.5-abs(d-lip/2)*.12,np.where(v%2==0,STONE,WALL),t+np.where(v%2==0,-.17,-.02));B.put(w&(abs((((an+.6)/(np.pi+1.2))*n)%1-.5)>.45),3,DARK,-.05);B.put((d>=lip)&(d<lip+3)&up,10,TRIM,t+.06);B.put((d>=0)&(d<2)&up,9.5,TRIM,t+.04)
    ins=d<=0;top=c-r
    for s in(-1,1): column(B,cx+s*(half*.93+5),4.5,spring+5,foot,TRIM,5,(),t-.02);band(B,cx+s*(half*.93+5)-6,cx+s*(half*.93+5)+6,spring-3,((3,4),(4,2)),TRIM,8,t+.03);band(B,cx+s*(half*.93+5)-5,cx+s*(half*.93+5)+5,foot-7,((3,2),(4,4)),TRIM,8,t)
    if fill=='dark':
        h,m=courses(k.SEED+77,9,14,14,30);B.put(ins,h*.45,DARK,m+.02+t);B.put(ins&(d>-5)&(xx<cx),0,DARK,t-.16)
        if fig: knight(B,cx,foot,fig,t-.02)
    else:
        B.cut(ins)
        if fill=='glass':     # a lattice of eight-pointed stars, burning
            u,q=((xx-cx)/18.+.5)%1-.5,((yy-c)/18.+.5)%1-.5;a,b=abs(u),abs(q);star=np.minimum(np.maximum(a,b)-.30,(a+b)-.42);sel=star<0;ci=np.floor((xx-cx)/18.+.5)+np.floor((yy-c)/18.+.5)*3;tt=-.10+((ci*2.3)%1)*.14+.16*np.clip(1-(yy-top)/(foot-top),0,1);lost=smooth(H,W,8,8,int(cx))>1.9
            B.put(ins&~lost,2,np.where(sel,np.where(ci%4==0,GOLD,BLUE),RED),tt);B.put(ins&~lost&(abs(star)<.05),4,DARK,.02)
        for j in(-1,0,1): B.put(ins&(abs(xx-cx-j*half*.5)<1.2),6,IRON,.03)
        for y in range(int(top+14),int(foot),24): B.put(ins&(abs(yy-y)<1.1),6,IRON,.04)
    B.put(box(cx-half-lip-4,foot,cx+half+lip+4,foot+4),11,TRIM,.10);B.put(box(cx-half-lip,foot+4,cx+half+lip,foot+9),7,TRIM,-.04)
    if light and fill!='dark': ht=foot-top;D['shafts'].append([cx-half*.8,top+ht*.2,cx+half*.8,top+ht*.2,lean*(ht+70),ht*.8+76,light]);lamp(cx,(top+foot)/2,max(80,half*2.8),.7*light);glow(cx,(top+foot)/2,half*2.2,.10*light)
def knight(P,x,foot,h,t=0.,mat=WALL,z=5):
    """a stone soldier leaning on his sword; most have lost something"""
    s=h/80.;y=lambda v:foot-v*s;L=lambda a,b,r0,r1,d=0,m=None:seg(P,[(x+p*s,y(q)) for p,q in(a,b)],r0*s,r1*s,m or mat,z+d,t)
    cape=(abs(xx-x)<(12+np.clip((yy-y(60))/(60*s),0,1)*9)*s)&(yy>y(62))&(yy<foot);P.put(cape,z+np.sin((xx-x)/s*.9)*1.4,mat,t-.12)
    for q in(-1,1): L((q*5,36),(q*7,18),5,4,3);L((q*7,18),(q*7,2),4,4,4);P.put((abs(xx-x-q*8*s)<5.5*s)&(yy>y(5))&(yy<foot),z+9,mat,t);P.put(np.hypot(xx-x-q*7*s,yy-y(19))<4*s,z+11,mat,t+.07)
    b=(abs(xx-x)<(11-abs((yy-y(48))/s)*.16)*s)&(yy>y(62))&(yy<y(32));P.put(b,z+7+np.sqrt(np.maximum(0,1-((xx-x)/(12*s))**2))*6*s-((abs((yy-y(40))%(5*s))<1)*2)*(yy>y(44)),mat,t)
    for q in(-1,1): u=np.hypot((xx-x-q*13*s)/(7*s),(yy-y(59))/(5.5*s));P.put(u<1,z+9+5*np.sqrt(np.maximum(0,1-u*u)),mat,t+.05);L((q*14,56),(q*10,42),3.6,3,8);L((q*10,42),(q*1.5,38),3,2.6,11)
    q=np.hypot((xx-x)/(6*s),(yy-y(70))/(8*s));P.put((q<1)|((abs(xx-x)<6*s)&(yy>y(70))&(yy<y(63))),z+8+6*np.sqrt(np.maximum(0,1-np.minimum(1,q*q))),mat,t+.04);P.put((abs(yy-y(70))<1.1*s)&(abs(xx-x)<4.6*s),z+3,DARK,-.12);P.put((abs(xx-x)<.9*s)&(yy>y(80))&(yy<y(70)),z+15,mat,t+.05)
    P.put((abs(xx-x)<1.7*s)&(yy>y(36))&(yy<foot),z+16-abs(xx-x)*2,IRON,t+.04);P.put((abs(yy-y(36))<1.4*s)&(abs(xx-x)<7*s),z+17,IRON,t+.05);P.put(np.hypot(xx-x,yy-y(43))<2.2*s,z+18,GOLD,t-.05)
def tower(cx,r,top,foot,t=0.,crown=True,slits=(),seed=3):
    h,m=courses(seed+int(cx),11,17,16,34);a=abs(xx-cx);b=(a<r)&(yy>=top)&(yy<foot);P=np.sqrt(np.maximum(0,r*r-(xx-cx)**2));B.put(b,8+P*.8+h*.9,WALL,m*.9-.04+t-np.clip((yy-foot+90)/300,0,.1))
    for y in slits: B.put(b&(a<3)&(abs(yy-y)<13),2,DARK,-.1);B.put(b&(a<1.6)&(abs(yy-y)<11),3,GOLD,-.02);B.put(b&(a>=3)&(a<6)&(abs(yy-y)<16),12+P*.8,TRIM,t);lamp(cx,y,46,.9)
    if crown:
        for j in range(-6,7): X=cx+j*(r+6)/6.;B.put((abs(xx-X)<3.4)&(yy>=top+12)&(yy<top+30-abs(xx-X)),14+P*.5,TRIM,t-.05)
        c=(a<r+8);B.put(c&(yy>=top)&(yy<top+14),16+np.sqrt(np.maximum(0,(r+8)**2-(xx-cx)**2))*.7+h*.5,WALL,m*.7+t);B.put(c&(yy>=top-3)&(yy<top+1),24+r*.5,TRIM,t+.05)
        z=c&(yy>=top-20)&(yy<top)&(((xx-cx+7)%28)<15);B.put(z,16+P*.6+h*.6,WALL,t+.02);B.put(z&(yy<top-17),26+r*.4,TRIM,t+.1)
def curtain(y,keep,merlon=26):
    """the wall of the citadel ends in battlements; above it is the burning sky"""
    u=(xx+5)%(merlon*1.7);m=u<merlon;cap=y-20-np.maximum(0,8-abs(u-merlon/2)*.7);cutm=(yy<np.where(m,cap,y))&~keep;B.cut(cutm);e=(yy<np.where(m,cap,y)+3)&~cutm&~keep&(B.m>=0);B.h[e]+=4;B.t[e]+=.16;B.put(box(0,y+16,W,y+20)&~keep,8,TRIM,.04);B.put(box(0,y+20,W,y+25)&~keep,4,TRIM,-.08)
def swords(x,y,s=1.,n=2,shield=True):
    for j in range(n):
        a=-np.pi/2+(j-(n-1)/2)*1.25*(2/n);v=np.array([np.cos(a),np.sin(a)]);l=34*s;p=np.array([x,y]);seg(B,[tuple(p-v*l*.6),tuple(p+v*l)],1.9*s,1.,IRON,8,.05);g=p-v*l*.38;w=np.array([-v[1],v[0]])*6*s;seg(B,[tuple(g-w),tuple(g+w)],1.4*s,1.4*s,GOLD,10,-.05)
    if shield: u,q=(xx-x)/(11*s),(yy-y)/(15*s);d=np.maximum(abs(u),abs(q)*.9)+np.clip(q,0,1)*abs(u)*.6;B.put(d<1,15-abs(u)*3,RED,-.10);B.put((d>=.82)&(d<1.05),17,IRON,.05);B.put(((abs(u)<.12)|(abs(q+.2)<.09))&(d<.8),17,GOLD,-.04)
def pipe(x0,x1,y,r,t=0.): b=(xx>=x0)&(xx<x1)&(abs(yy-y)<r);B.put(b,8+np.sqrt(np.maximum(0,r*r-(yy-y)**2)),IRON,t-.05);[B.put((abs(xx-x)<3)&(abs(yy-y)<r+3),10+r-abs(yy-y)*.4,IRON,t+.04) for x in np.arange(x0+14,x1,62)]
def vpipe(x,r,y0,y1,t=0.): column(B,x,r,y0,y1,IRON,6,[y for y in range(int(y0)+30,int(y1),74)],t-.05)
def girder(y,x0=20,x1=620,t=0.):
    B.put(box(x0,y,x1,y+14),7,IRON,t-.10);B.put(box(x0,y,x1,y+3),12,IRON,t+.03);B.put(box(x0,y+11,x1,y+14),12,IRON,t-.02);u=((xx-x0)%28);B.put(box(x0,y+3,x1,y+11)&((abs(u-(yy-y)*1.6-4)<1.5)|(abs(28-u-(yy-y)*1.6-4)<1.5)),10,IRON,t);[B.put(np.hypot(xx-x,yy-y-1.5)<1.4,14,IRON,.12) for x in np.arange(x0+14,x1,28)]
def gear(x,y,r,sp,ph=0): D.setdefault('gears',[]).append([x,y,r,sp,ph]);B.put(np.hypot(xx-x,yy-y)<r*.16,6,IRON,-.02)
def pour(x,y0,y1,w): D.setdefault('pours',[]).append([x,y0,y1,w]);glow(x,(y0+y1)/2,60,.06);lamp(x,(y0+y1)/2,120,1.1,'fire')
def smoke(x,y): D.setdefault('smoke',[]).append([x,y])
def crucible(x,y,s=1.,lipx=1):
    """a pot the size of a chapel bell, tipped on its trunnions"""
    q=(yy-y)/(44*s);w=(34-q*9-np.clip(q-.7,0,1)*30)*s;b=(q>0)&(q<1)&(abs(xx-x)<w);B.put(b,10+np.sqrt(np.maximum(0,w*w-(xx-x)**2))*.7+smooth(H,W,6,4,int(x))*.6,IRON,-.24)
    for j in(.04,.45): B.put((abs(q-j)<.05/s+.02)&(abs(xx-x)<w+3),16+20*s*.6,IRON,-.12)
    B.put((abs(q+.02)<.05)&(abs(xx-x)<w-3),12,GOLD,.22);B.put((abs(xx-x-lipx*36*s)<7*s)&(yy>y-1)&(yy<y+8*s),16,IRON,.03)
    for e in(-1,1): chain(B,x+e*30*s,max(20,y-150),y+4,3.4,IRON)
    glow(x,y-6,40*s,.08)
def furnace(cx,half,foot,spring):
    d=np.maximum(horseshoe(cx,half,spring),yy-foot);shoe(cx,half,spring,foot,'dark',0,15);u=np.hypot((xx-cx)/(half*.95),(yy-foot)/(half*.62));e=smooth(H,W,4,3,8);ci,cg=k.rubble(71,10,8);co=(u+e*.07<1)&(d<0);B.put(co,5+np.minimum(cg,3)*1.2,WOOD,-.24+(ci*7.7%1)*.10);B.put(co&(cg<2.6-1.7*u+e*.35),3,RED,.0+.20*(1-u));B.put(co&(cg<1.7-1.6*u+e*.3),3,GOLD,-.02+.16*(1-u))
    for j in range(-2,3): B.put((abs(xx-cx-j*half*.36)<1.6)&(yy>spring-half*.3)&(yy<foot)&(d<0),10,IRON,.02)
    lamp(cx,foot-24,half*3.6,1.7,'fire');glow(cx,foot-20,half*1.9,.17);D['embers'].append([cx,foot-16,half*.8]);D.setdefault('blaze',[]).append([cx,foot-8,half*.72,half*.62])
def bunk(x,foot,w=74,names=True):
    for s in(-1,1): column(B,x+s*w/2,2.2,foot-74,foot,WOOD,9,(),.02);B.put(np.hypot(xx-x-s*w/2,yy-foot+76)<3.4,14,WOOD,.05)
    for y in(foot-52,foot-16): B.put(box(x-w/2,y,x+w/2,y+4),11,WOOD,.0);hg=4+2*smooth(H,W,9,900,int(x+y));B.put((abs(xx-x)<w/2-3)&(yy>y-hg)&(yy<y+1),9+np.sin(xx*.5)*1.1,BONE if R.random()<.5 else CLOTH,-.16);B.put((abs(xx-x+w/2-12)<8)&(yy>y-8)&(yy<y),12,BONE,-.08)
def pikes(x0,x1,foot,h,n):
    """the ones who tried the wall"""
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n+R.uniform(-3,3);y=foot-h*R.uniform(.75,1.05);column(B,x,1.1,y,foot,WOOD,12,(),.0);B.put((abs(xx-x)<np.clip((yy-y+12)*.35,0,3))&(yy>y-12)&(yy<y),14,IRON,.12)
        if i%2==0: q=np.hypot((xx-x)/5.5,(yy-y-8)/7.);B.put(q<1,14+4*np.sqrt(np.maximum(0,1-q*q)),IRON,.0);B.put((abs(yy-y-8)<1)&(abs(xx-x)<4),10,DARK,-.1);[B.put((abs(xx-x-R.uniform(-4,4))<1)&(yy>y+14)&(yy<y+14+R.uniform(5,20)),13,CLOTH,.02) for _ in range(4)]
def deck(x0,x1,y,mast=None,top=None):
    """an iron stage: bolted plates, a lattice under them, held by a mast or by chains"""
    on=(xx>=x0)&(xx<x1)
    if mast is not None:
        for s,yy2 in((0,y+44),(1,y+30)):
            e=x1-8-s*30 if mast<=x0+10 else x0+8+s*30;seg(F,[(mast,yy2),(e,y+10)],3.4,2.4,IRON,8,-.05)
        lo,hi=min(mast,x0),max(mast,x1);F.put(box(lo,y+4,hi,y+11),9,IRON,-.10)
    if top is not None:
        for x in(x0+8,x1-8): chain(F,x,top,y,3.4,IRON)
    F.put(on&(yy>=y+8)&(yy<y+15),9+1.5*np.cos(xx*.45),IRON,-.12);u=(xx-x0)%20;F.put(on&(yy>=y+10)&(yy<y+20-abs(u-10)*.9),11,IRON,-.06)
    F.put(on&(yy>=y-1)&(yy<y+9),14+(abs(u-10)<9)*1.4,STONE,-.03-np.clip(yy-y-2,0,8)*.02+np.where(yy<y+1,.20,0)+np.where(abs(u-10)>9,-.14,0));F.put(on&(np.hypot(abs(u-10)-6,yy-y-4)<1.3),19,IRON,.14)
def mast(x,y0,y1):
    for s in(-1,1): column(F,x+s*7,2.6,y0,y1,IRON,5,(),-.06)
    z=box(x-7,y0,x+7,y1);v=(yy-y0)%28;F.put(z&((abs((xx-x+7)-v)<1.5)|(abs((x+7-xx)-(v-14))<1.5)|(abs((x+7-xx)-v+14)<1.5)),7,IRON,-.10);[F.put(box(x-11,y,x+11,y+5),12,IRON,.0) for y in range(int(y0),int(y1),84)]
# ================================================================ the wall itself, and the sun behind it
def outer_wall():
    begin('Outer Wall','rampart',201);wall(1.0,1.8);T=((118,58,64,280),(470,46,96,330),(566,72,30,230),(806,44,104,330),(1088,78,24,270))
    keep=np.zeros((H,W),bool)
    for c,r,t,f in T: keep|=(abs(xx-c)<r+8)&(yy>=t-20)
    curtain(176,keep);
    for c,r,t,f in T: tower(c,r,t,H,-.0 if r>50 else -.05,True,(t+66,) if r>50 else (t+44,))
    for x in(238,330,398,690,740,874,930,980,1210): slit(x,206,244,6,0) if x%4 else None
    shoe(934,26,214,252,'dark',0,10);swords(702,216,.7);pikes(250,410,176,54,7);pikes(860,1000,176,50,6);pikes(1180,1262,176,58,4);cracks(10,190,330)
    footing(((60,24,290,346,0),(1180,40,292,350,'skulls'),(620,44,296,346,'skulls')));slab(300,360,220,'pier',320);slab(760,820,220,'pier',320)
    debris((22,50,260,8),(500,520,220,6),(596,618,220,6),(690,716,260,8),(1236,1258,260,12),(866,880,260,5));haunch(20,180,1,1,1)
    for x in(276,404,716,864): ivy(F,x,262,30,None,DARK,.0)
    for p in((330,176),(700,176),(1220,176)): smoke(*p)
    crows((566,8,0),(470,74,0),(290,172,0),(906,172,0),(1088,2,0));D['cloths']=[[470,130,90,0],[806,140,96,1],[180,190,60,0]];D['ropes']=[[30,40,90,0]]
    lamp(640,120,420,.5);near(('grille',300,334,9),('rags',0,0,100,80),('chain',860,140,160),('grille',1010,330,10),('column',1500,350,-1),('briar',1500,120,-1));finish()
def watchfire():
    begin('Watchfire','rampart',202);wall(1.0,1.8);T=((70,54,40,300),(490,62,56,300),(604,50,20,300));keep=np.zeros((H,W),bool)
    for c,r,t,f in T: keep|=(abs(xx-c)<r+8)&(yy>=t-20)
    curtain(196,keep)
    for c,r,t,f in T: tower(c,r,t,H,0,True,(t+60,) if c!=490 else ())
    shoe(490,34,176,258,'dark',0,11);pikes(140,420,196,44,9);swords(330,234,.62);cracks(5,200,300)
    footing(((110,30,292,350,'skulls'),(270,40,296,352,66),(520,40,292,350,'skulls')));debris((182,198,260,8),(342,360,260,8),(22,44,260,8),(594,618,260,10));smoke(160,196);smoke(410,196)
    crows((604,-2,0),(170,192,0),(352,192,0));D['cloths']=[[70,120,84,0],[604,110,96,1]];lamp(320,150,380,.6);D['embers']=[[270,140,40],[270,140,24]]
    near(('grille',60,332,8),('rags',0,0,80,70),('column',560,352,1),('chain',596,120,140));finish()
# ================================================================ forty beds
def barracks():
    begin('Barracks','keep',203);wall(.8,1.7);xs=(28,150,278,406,540,742,856,976,1096)
    for i,cx in enumerate((214,472)): shoe(cx,36,108,176,'glass',.9)
    for cx in(799,916,1036): shoe(cx,32,108,170,'glass',.9)
    shoe(89,34,120,190,'dark',0,11,fig=66);shoe(342,34,120,190,'dark',0,11,fig=66);shoe(1200,30,84,118,'dark',0,9)
    band(B,20,1140,204,((3,4),(3,7),(3,4)))
    for x in(92,186,272,356,440,526,772,852,934,1016,1098,1180): bunk(x,260,70)
    for x in xs: shaft(x,7,96,260,cap=90)
    for a,b in zip(xs,xs[1:]):
        if b-a<150:
            m=(a+b)/2;d=horseshoe(m,(b-a)/2-9,96);z=(d>0)&(d<9)&(yy<96)&(yy>40);B.put(z,8,np.where((np.floor(np.arctan2(80-yy,xx-m)*7)%2)==0,STONE,WALL),-.16)
    swords(640,182,1.);swords(700,200,.6);swords(590,200,.6);cracks(8);footing(((640,46,52,110,'skulls'),(300,50,296,352,'skulls'),(980,50,296,352,'skulls'),(640,36,292,352,60)))
    slab(160,300,180,'pier',260);slab(360,480,120,'chain',40);slab(820,960,180,'pier',260);slab(1000,1120,120,'chain',40);corbels(24,556,40,24);corbels(726,1116,40,24);corbels(566,716,120,20);haunch(20,40,1,44,44);haunch(560,40,-1,1,1)
    debris((22,44,260,8),(1236,1262,260,12),(560,600,260,6));D['cloths']=[[406,104,80,0],[742,104,96,1],[976,104,70,0]];D['ropes']=[[250,40,60,0],[880,40,70,0]];crows((640,150,0),(590,254,0))
    near(('rags',120,0,130,92),('rags',860,0,110,84),('chain',620,120,130),('grille',480,334,9),('grille',1240,334,8));finish()
# ================================================================ machines
def siege_lift():
    begin('Siege Lift','foundry',204);wall(1.2,1.5)
    shoe(126,42,120,206,'open',1.);shoe(520,46,116,196,'open',1.);shoe(520,34,420,480,'open',.9);shoe(120,34,420,484,'open',.8);shoe(560,30,610,664,'open',.8);shoe(80,30,640,704,'open',.8);shoe(80,28,830,890,'open',.7)
    for x in(32,212,608): vpipe(x,11,40,980)
    vpipe(330,7,40,980,-.04);vpipe(346,4,40,980,-.04);vpipe(428,6,560,980,-.04)
    for y in(224,504,720,900): girder(y)
    for y,r in((262,9),(532,7),(752,8),(780,5)): pipe(20,620,y,r,-.03)
    gear(300,122,58,.5);gear(392,92,36,-.8,.1);gear(210,440,58,-.4);gear(296,478,36,.65,.12);gear(330,650,58,.45);gear(416,626,36,-.72,.08);gear(140,770,36,.6)
    furnace(500,60,980,908);swords(250,960,.8);crucible(384,876,.9,1);pour(416,884,970,2);B.put(box(398,966,434,980),14,IRON,-.02);B.put(box(401,966,431,969),16,GOLD,.15);cracks(10,60,980)
    footing(((520,44,296,352,'skulls'),(110,40,530,556,0),(510,50,712,770,'skulls')))
    for x0,x1,y in((280,380,320),(280,380,440)): pass
    mast(270,300,520);mast(250,560,980)
    deck(160,260,380,270);deck(280,380,320,270);deck(280,380,440,270);deck(280,380,560,250);deck(400,500,620,None,526);deck(260,360,680,250);deck(140,240,740,250);deck(260,360,800,250);deck(140,240,860,250);deck(260,360,920,250)
    haunch(620,40,-1,50,50);haunch(20,40,1,50,50);corbels(412,618,360,22);corbels(60,236,560,22);debris((410,430,260,6),(22,50,980,10),(590,618,980,8),(596,618,720,6),(20,44,520,8))
    D['ropes']=[[450,40,160,0],[170,40,130,0],[566,560,60,0],[60,580,40,0]];D['cloths']=[[90,264,70,0],[580,500,60,1]];smoke(500,900);D['drips']=[]
    near(('chain',90,330,340),('chain',560,620,280),('chain',578,560,220),('rags',480,0,120,80),('grille',340,1250,10),('pillar',14,0,14),('censer',90,940,260));finish()
def cinder_well():
    begin('Cinder Well','foundry',205);wall(1.2,1.5)
    # the well: rings of iron let into the wall, one within another
    for r in(214,168,122): q=abs(np.hypot(xx-320,yy-352)-r);B.put(q<9,9-q*.3,TRIM,-.05);B.put((q>=9)&(q<11),12,IRON,.05);an=np.arctan2(yy-352,xx-320);B.put((q<9)&(abs((an/np.pi*r/14)%1-.5)>.45),4,DARK,-.1)
    B.put(np.hypot(xx-320,yy-352)<111,1.5+smooth(H,W,7,7,4)*.4,DARK,.03)
    shoe(320,52,330,436,'open',1.1);shoe(120,40,120,206,'open',1.);shoe(520,44,120,206,'open',1.);shoe(80,28,470,540,'open',.8);shoe(556,28,470,540,'open',.8)
    for x in(34,206,434,606): vpipe(x,10,40,640)
    girder(228,20,620);girder(556,20,620);pipe(20,620,262,7,-.03);pipe(20,620,586,8,-.03)
    gear(200,330,58,.45);gear(286,284,36,-.72,.1);gear(446,390,58,-.45);gear(520,336,36,.72,.1);gear(320,92,58,.35)
    crucible(196,592,.8,1);crucible(440,592,.8,-1);pour(225,600,664,2);pour(411,600,664,2)
    for x in(200,440): glow(x,660,110,.10);lamp(x,652,190,1.9,'fire')
    D['embers']=[[200,650,56],[440,650,56]];cracks(8)
    footing(((60,24,282,310,0),(560,36,296,350,60),(66,30,650,712,'skulls'),(576,30,650,712,'skulls')));deck(120,240,420,None,236);slab(280,380,600,'gap')
    corbels(486,618,360,22);debris((22,44,620,8),(596,618,620,8),(490,506,260,6));D['ropes']=[[160,40,120,0],[560,40,140,0],[486,262,90,0]];D['cloths']=[[34,300,70,0],[606,300,80,1]];smoke(120,540);smoke(540,540)
    near(('chain',60,420,430),('chain',600,520,300),('chain',616,470,250),('grille',40,806,7),('grille',420,806,7),('rags',250,0,110,60));finish()
def iron_foundry():
    begin('Iron Foundry','foundry',206);wall(1.2,1.5)
    for cx in(112,1150): shoe(cx,46,116,200,'open',1.)
    shoe(508,40,116,196,'open',1.);shoe(910,44,116,196,'open',1.);shoe(1010,30,130,196,'open',.7)
    for x in(30,196,430,580,760,980,1064,1250): vpipe(x,10 if x not in(196,1064) else 6,40,300)
    girder(214,20,1260);pipe(20,1260,240,7,-.03);pipe(20,1260,60,8,-.04)
    gear(262,112,58,.5);gear(346,146,36,-.8,.1);gear(672,176,58,-.4);gear(838,96,36,.7);gear(1070,130,58,.42);gear(1230,210,36,-.6)
    crucible(330,206,1.,1);pour(366,216,300,3);crucible(994,206,1.,-1);pour(958,216,300,3)
    for x in(300,420,500,840,980): glow(x,300,100,.10)
    for x in(320,480,860,980): lamp(x,288,180,1.7,'fire')
    D['embers']=[[320,296,70],[480,296,60],[880,296,60],[1000,296,40]];cracks(8);swords(1112,240,.6);swords(74,240,.6)
    footing(((120,60,296,352,'skulls'),(670,60,296,346,'skulls'),(1160,60,296,352,'skulls')));slab(860,940,240,'pier',310);corbels(24,596,40,24);corbels(726,1256,40,24);corbels(606,716,100,20)
    haunch(20,40,1,50,50);haunch(1260,40,-1,50,50);debris((22,44,260,8),(1236,1258,260,8),(196,236,260,8),(566,580,260,5),(1046,1066,260,6));D['ropes']=[[150,40,60,0],[620,100,60,0],[700,100,40,0],[1196,40,70,0]];smoke(400,200);smoke(960,200)
    near(('chain',210,150,160),('chain',228,120,130),('chain',760,170,180),('grille',560,334,9),('rags',1240,0,120,86),('censer',1500,100,120));finish()
# ================================================================ the seat of it
def red_keep():
    begin('Red Keep','keep',207);wall(.7,1.8);cx=600
    shoe(cx,78,128,196,'glass',1.3,18);q=np.hypot(xx-cx,yy-94)
    for s,xw in((-1,(104,236,356)),(1,(844,964,1070))):
        for i,x in enumerate(xw): shoe(x,34 if i!=1 else 30,112,186,'glass' if i!=1 else 'dark',.9,12,fig=0 if i!=1 else 70)
    for x in(490,710): shoe(x,20,140,196,'dark',0,8,fig=56)
    shoe(1150,44,170,260,'dark',0,14);band(B,20,1260,212,((3,4),(3,7),(3,4)));arcade(24,470,15,224,258,());arcade(770,1092,11,224,258,());arcade(1204,1260,2,224,258,())
    xs=(28,170,298,424,776,900,1022,1210,1262)
    for x in xs: shaft(x,8,96,260,cap=88,flutes=5)
    # the throne nobody sits in, made of what was taken from the dead
    for j in range(19): a=-np.pi/2+(j-9)*.105;l=98-abs(j-9)*4.4;v=(np.cos(a),np.sin(a));seg(B,[(cx+v[0]*16,180+v[1]*16),(cx+v[0]*l,180+v[1]*l)],3.4,1.2,IRON,12+(j%2)*2,.0+(j%2)*.05);g=l-16-(j%3)*5;seg(B,[(cx+v[0]*g-v[1]*5,180+v[1]*g+v[0]*5),(cx+v[0]*g+v[1]*5,180+v[1]*g-v[0]*5)],1.5,1.5,GOLD,15,-.10)
    B.put(box(cx-27,132,cx+27,200),22,TRIM,-.10);B.put(box(cx-21,138,cx+21,176),15,CLOTH,-.02+.05*np.sin(xx*.8));B.put(box(cx-33,174,cx+33,182),29,TRIM,.05);B.put(box(cx-27,182,cx+27,200),24,CLOTH,-.10+.05*np.sin(xx*.6))
    for s in(-1,1): B.put(box(cx+s*31-5,154,cx+s*31+5,200),27,TRIM,-.04);B.put(np.hypot(xx-cx-s*31,yy-151)<6,30,GOLD,-.08)
    skull(B,cx,126,8.,.05)
    cracks(8);footing(((160,60,296,352,'skulls'),(600,50,258,346,78),(430,30,270,346,56),(770,30,270,346,56),(1100,60,296,352,'skulls')));slab(200,300,160,'pier',260);slab(900,1000,160,'pier',260)
    corbels(24,1256,40,24);haunch(20,40,1,54,54);haunch(1260,40,-1,54,54);debris((22,44,260,8),(1240,1258,260,6),(300,322,260,5),(900,920,260,5));D['cloths']=[[298,104,96,0],[900,104,96,1],[500,60,70,0],[700,60,70,1]];D['ropes']=[[134,40,60,0],[1100,40,80,0]];crows((566,206,0),(490,136,0))
    near(('rags',520,0,150,70),('grille',300,334,8),('grille',1100,334,9),('censer',160,100,110),('censer',1420,110,120),('column',800,356,1));finish()
def headless_general():
    begin('Headless General','keep',208);wall(.6,1.8);cx=320;cy=132;q=np.hypot(xx-cx,yy-cy);an=np.arctan2(yy-cy,xx-cx)
    # a wheel of swords, their points turned inward, and the fire of the city behind it
    r0=78;v=np.floor((an/np.pi)*14);z=(q>r0)&(q<r0+15);B.put(z,8,np.where(v%2==0,STONE,WALL),np.where(v%2==0,-.17,-.02));B.put((q>=r0+15)&(q<r0+18),11,TRIM,.06);B.put((q>r0-3)&(q<=r0),11,TRIM,.06);ins=q<=r0-3;g=.5+.5*np.cos(an*12);sec=np.floor(an/(2*np.pi/12)+.5)
    B.put(ins,2,np.where(q<30,GOLD,np.where(sec%2==0,RED,BLUE)),-.08+.16*np.clip(1-q/r0,0,1)+((sec*2.7)%1)*.08);B.put(ins&(abs(q-54)<1.4),5,DARK,.02);B.put(ins&(abs(q-30)<1.6),6,DARK,.02)
    for j in range(12): a=j*np.pi/6+np.pi/12;c,s=np.cos(a),np.sin(a);seg(B,[(cx+c*(r0-4),cy+s*(r0-4)),(cx+c*13,cy+s*13)],2.8,1.,IRON,9,.03);seg(B,[(cx+c*60-s*7,cy+s*60+c*7),(cx+c*60+s*7,cy+s*60-c*7)],1.7,1.7,GOLD,11,-.08)
    B.put(q<9,12-q*.3,IRON,.05);B.put(q<4,5,DARK,-.1);D['shafts'].append([cx-56,96,cx+56,96,-70,190,1.2]);lamp(cx,cy,260,1.9,'rose');glow(cx,cy,150,.13)
    for x in(84,556): shoe(x,38,120,210,'glass',.9)
    for x in(168,472): shoe(x,22,150,214,'dark',0,9,fig=60)
    band(B,20,620,226,((3,4),(3,7),(3,4)));arcade(24,616,18,238,258,())
    for x in(28,134,206,434,506,612): shaft(x,7,94,260,cap=86,flutes=4)
    cracks(5);footing(((90,44,294,350,'skulls'),(320,60,294,352,'skulls'),(550,44,294,350,'skulls')));corbels(24,316,40,22);corbels(384,616,40,22);haunch(20,40,1,54,54);haunch(620,40,-1,54,54);debris((22,44,260,8),(596,618,260,8))
    D['cloths']=[[206,104,84,0],[434,104,84,1]];D['embers']=[[320,250,280]];near(('rags',0,0,84,70),('rags',580,0,60,84),('grille',30,336,5),('grille',520,336,6));finish()
def gears():
    begin('Siege Lift','foundry',9)
    for r in(58,36):
        k.canvas(r*2+16,r*2+16)
        for n in 'H W xx yy'.split(): globals()[n]=getattr(k,n)
        P=Plate();c=r+7.5;q=np.hypot(xx-c,yy-c);a=np.arctan2(yy-c,xx-c);n=int(r*.42);tooth=np.cos(a*n)>.0;rim=(q<r)&(q>r*.76);P.put(rim|((q<r+6)&(q>r*.8)&tooth),8+np.minimum(3,abs(q-r*.76))+smooth(H,W,5,5,r)*.5,IRON,-.02);P.put((q>r*.84)&(q<r*.88),5,IRON,-.12);sp=6 if r>40 else 5
        P.put((q<r*.78)&(abs(np.sin(a*sp/2.))*q<r*.075+q*.03),10,IRON,.0);P.put(q<r*.24,13-abs(q-r*.12)*.2,IRON,.04);P.put(q<r*.08,4,DARK,-.1)
        for j in range(sp*2): x,y=c+np.cos(j*np.pi/sp+.3)*r*.93,c+np.sin(j*np.pi/sp+.3)*r*.93;P.put(np.hypot(xx-x,yy-y)<1.6,14,IRON,.12)
        P.save('gear_%d'%r)
ALL=[outer_wall,watchfire,barracks,siege_lift,cinder_well,iron_foundry,red_keep,headless_general,gears]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
