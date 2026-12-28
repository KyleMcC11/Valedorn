"""The Cradle of Sin. python3 paint_cradle.py [room ...]
What is left when the wall between the realms gives way: pieces of every region adrift in the dark, held up by her red thread."""
import sys,numpy as np,cv2,paintkit as k
from PIL import Image
from paintkit import *
from flat import mode,noise as smooth
k.MOODS['cradle']={WALL:'0e0713 1f1023 341a35 4f2a4a 754363 a26b83 d8a9ae',TRIM:'100a14 231725 3b283c 5a4257 83657a b0929d e6cfcb',STONE:'130a12 2b1826 47293a 6b4352 976a70 c59d94 f5dcc4',DARK:'07030a 0f0713 190c1d 251329 361d38 4c2b4a 6a4060',
 RED:'1a0610 3d0c1c 6b1426 9e2434 cf4a48 ee8566 ffd0a0',BLUE:'0b0f20 172444 24416a 3a6890 649ab4 9fcad0 e2f2ea',BONE:'1f1420 43303c 6d525a 98797a c3a69c e4cfbd fff4e0',CLOTH:'14040b 300915 541022 821a2e b03240 d8605c f7a894',WOOD:'10080d 24131a 3d222a 5a363a 7d5350 a67a6c d3ac94',IRON:'0a070d 17111c 28202e 3f3444 5e5060 867685 bdacb4',LEAF:'150c0f 30201c 523a2a 7c5c3a a78551 d0b173 f6e2ac'}
def begin(*a):
    k.begin(*a)
    for n in 'H W xx yy B F R D S'.split(): globals()[n]=getattr(k,n)
def thread(x0,y0,x1,y1,sag=0.): D.setdefault('threads',[]).append([x0,y0,x1,y1,sag])
def keel(x0,x1,y,h,seed=1,lean=0.):
    """the broken underside of a piece of the kingdom, torn out by the roots"""
    c=(x0+x1)/2+lean*h;w=(x1-x0)/2;n=smooth(H,W,24,900,seed)[0]*.13+smooth(H,W,7,900,seed+1)[0]*.05;u=np.clip(abs(np.arange(W)-(x0+x1)/2)/w,0,1);d=h*np.clip(1-u**1.7+n,0.04,1.3)*(np.arange(W)>=x0)*(np.arange(W)<x1)
    z=(yy>=y-2)&(yy<y+d[None,:])&(d[None,:]>0);i,g=rubble(seed+9,27,19);tv=np.random.default_rng(seed).normal(size=i.max()+2)*.05;q=(yy-y)/np.maximum(d[None,:],1);B.put(z,8*(1-u[None,:]**2)+np.minimum(g,3.2)*1.35,STONE,tv[i]-.16-np.clip(q,0,1)*.14+np.where(g<1,-.13,0));B.t[z&(((xx-x0)/(x1-x0))<.18)]+=.05
    for j in range(int((x1-x0)/46)): x=R.uniform(x0+12,x1-12);roots(B,x,y+d[int(x)]-8,2,R.uniform(24,70),WOOD,2.2,1.,-.05)
    for j in range(5):          # crumbs that have not finished falling
        x=R.uniform(x0+w*.3,x1-w*.3);yq=y+h+R.uniform(10,70);s=R.uniform(3,9);e=abs(xx-x)/s+abs(yy-yq)/(s*.8)+smooth(H,W,3,3,seed+3)*.15;B.put(e<1,s*(1-e)+4,STONE,-.12)
def patch(x0,x1,y0,y1,seed,big=1.,t=0.):
    """a wall that ends where the tearing stopped"""
    e=smooth(H,W,16,16,seed)*13+np.round(smooth(H,W,7,7,seed+1)*2)*4;z=(xx>x0+e)&(xx<x1-e)&(yy>y0+e*1.2)&(yy<y1);h,m=courses(seed,big=big);B.put(z,h,WALL,m*1.1-.12+t);rim=z&((xx<x0+e+4)|(xx>x1-e-4)|(yy<y0+e*1.2+4));B.put(rim,6,STONE,.06+t);return z
def spire(cx,foot,h,r,down=False,t=-.02):
    """a tower of the citadel; some of them point the wrong way now"""
    s=-1 if down else 1;q=(foot-yy)*s;hh,m=courses(k.SEED+int(cx),11,17,15,30);a=abs(xx-cx);P=np.sqrt(np.maximum(0,r*r-(xx-cx)**2));b=(a<r)&(q>0)&(q<h*.66);B.put(b,6+P*.8+hh*.9,WALL,m*.9+t)
    for u in(.18,.42): B.put(b&(a<3)&(abs(q-h*u)<11),2,GOLD,-.08);B.put(b&(a>=3)&(a<6)&(abs(q-h*u)<14),10+P*.8,TRIM,t);lamp(cx,foot-s*h*u,44,.8,'fire')
    for y in(.0,.32,.62): B.put((a<r+4)&(abs(q-h*y-4)<3.5),14+P*.8,TRIM,t+.05)
    w=(r+7)*(1-(q-h*.66)/(h*.34));c=(q>=h*.66)&(q<h)&(a<w);B.put(c,8+np.sqrt(np.maximum(0,w*w-(xx-cx)**2))*.7+((q%8)<1.6)*-2,WOOD,t-.05);seg(B,[(cx,foot-s*h),(cx,foot-s*(h+16))],1.3,.6,IRON,9,.05)
def stalks(x0,x1,y,h):
    for _ in range(int((x1-x0)/3.4)):
        x=R.uniform(x0,x1);l=h*R.uniform(.55,1.1);b=R.uniform(-.1,.32);p=[(x+b*l*u*u,y-l*u) for u in np.linspace(0,1,6)];seg(B,p,1.,.6,LEAF,7,R.uniform(-.12,.05));a,c=p[-1]
        for u in range(4): seg(B,[(a+b*u*3,c-u*2.6),(a+b*u*3+(2.4 if u%2 else -2.2),c-u*2.6-3)],1.2,.5,LEAF,9,.08)
def where_two_stand():
    begin('Where Two Stand','cradle',501)
    # ---- i: a door, and nothing on either side of it
    keel(4,360,336,150,11);patch(150,350,96,282,31);window(250,34,150,232,.5,.4,1.35,10,True,.6,-.25)
    for x in(176,324): shaft(x,8,120,282,-.03,6,112)
    thread(60,0,60,282);thread(340,0,340,300);thread(24,0,110,284,6)
    # ---- ii: the parish, with its bell and half its graves
    keel(460,800,336,170,17);patch(476,790,40,242,37,1.,.0);rose(632,112,44,.45,.8)
    for x in(520,744): niche(x,19,150,226,62,.0)
    for x in(486,572,692,780): shaft(x,8,66,242,-.02,6,58)
    rib(572,60,632,34,2.3,3,-.02);rib(692,60,632,34,2.3,3,-.02)
    for x in(470,560,706,796): thread(x,0,x+R.uniform(-14,14),246)
    # ---- iii: a corner of the citadel that is still on guard
    keel(1000,1280,256,130,23,.1);spire(1050,180,140,26);spire(1236,180,172,22);patch(1070,1220,84,182,41);horse=arch(1146,24,130,182,1.2);surround(horse,1146,24,130,182,9);B.cut(horse<=0)
    for x in(1096,1196): B.put((abs(xx-x)<9+np.sin(yy*.2))&(yy>112)&(yy<112+48+4*np.sin(xx*.9)),12+np.sin(xx*.6)*1.4,CLOTH,-.02);B.put(box(x-12,109,x+12,112),14,GOLD,.0)
    spire(1160,404,150,24,True,-.08);thread(1010,0,1010,184);thread(1270,0,1270,184);thread(1146,0,1160,470)
    # ---- iv: one field, unreaped
    keel(560,900,576,110,29);stalks(570,680,500,42);stalks(770,896,500,36);seg(B,[(846,502),(842,440),(852,398)],4,2.4,WOOD,9,-.02);seg(B,[(822,430),(874,420)],2.2,1.8,WOOD,10,.0);B.put((abs(xx-848)<13-abs(yy-440)*.1)&(yy>424)&(yy<470+4*np.sin(xx*.8)),13+np.sin(xx*.7),CLOTH,-.08);B.put(np.hypot(xx-850,(yy-404)*.9)<8,15,BONE,-.06)
    thread(570,0,570,500);thread(890,0,890,500);thread(720,336,730,500)
    # ---- v: a stair that used to be in somebody's house
    keel(960,1180,496,90,35);patch(990,1150,352,442,47);niche(1070,18,390,430,0,.0);thread(970,256,970,440);thread(1170,256,1170,440)
    # ---- vi: the crypts, and the way down to her
    patch(1420,1908,120,402,53,1.,-.02)
    for x,h in((1478,64),(1596,64)): niche(x,24,300,388,h+22,.0)
    names_=((1660,1748,226,372),);h,m=courses(k.SEED+3)
    for x0,x1,y0,y1 in names_:
        B.put(box(x0-5,y0-5,x1+5,y1+5),8,TRIM,.02);B.put(box(x0,y0,x1,y1),5,TRIM,-.10)
        for y in range(y0+6,y1-5,9): B.put(box(x0+6,y,x1-6,y+4)&(((np.floor(xx)*7+y*13)%23)<17)&(((np.floor(xx)+np.floor(yy)*2)%4)<2.2),3,DARK,.02)
    d=arch(1830,44,300,401,1.2);surround(d,1830,44,300,401,12,.04);ins=d<=0;B.put(ins,0,DARK,-.16);[B.put(ins&(yy>=401-j*13)&(yy<414-j*13)&(abs(xx-1830)<44-j*5),3-j*.3,DARK,.24-j*.045) for j in range(5,-1,-1)]
    for s in(-1,1): mourner(B,1830+s*68,401,84,TRIM,.02,9)
    for x in(1440,1540,1640,1766,1894): shaft(x,9,190,402,-.02,6,182)
    for a,b in((1440,1540),(1540,1640),(1640,1766),(1766,1894)): rib(a,184,(a+b)/2,146,2.3,3,-.03);rib(b,184,(a+b)/2,146,2.3,3,-.03)
    rose(1590,226,30,.3,.6)
    thread(1420,0,1410,400);thread(1500,0,1500,150);thread(1880,0,1880,130);thread(1700,0,1690,150)
    # ---- what holds you
    footing(((1500,60,470,560,'skulls'),(1720,60,470,560,'skulls'),(1600,60,600,690,'skulls'),(1820,60,600,690,'skulls')))
    for x0,x1,y in((360,440,360),(460,540,420),(1320,1400,260),(1300,1380,340),(1440,1600,100),(1660,1780,120)): slab(x0,x1,y,'gap')
    for a,b,y in((360,440,360),(460,540,420),(1320,1400,260),(1300,1380,340),(1440,1600,100),(1660,1780,120)):      # every ledge hangs by two threads
        for x in(a+8,b-8): thread(x,0 if y!=340 else 272,x,y)
    keel(1796,1910,160,60,57);debris((330,356,280,8),(462,490,240,8),(760,798,240,8),(1000,1030,180,7),(860,898,500,9),(1402,1440,400,9),(960,990,440,6))
    for x,y,n in((20,344,60),(340,344,60),(470,344,70),(790,344,60),(1010,262,50),(1270,262,50),(1404,460,80)): roots(F,x,y,3,n,WOOD,2.6,1.,-.06)
    # ---- the floor of the world: needles, and the thread they have not used yet
    for x in range(30,1400,46): seg(B,[(x+R.uniform(-9,9),700),(x+R.uniform(-60,60),700-R.uniform(50,130))],2.4,.7,IRON,6,-.05)
    for _ in range(26):
        x=R.uniform(30,1380);p=[(x,694)]
        for j in range(16): p.append((p[-1][0]+R.uniform(4,13),694-abs(np.sin(j*.7+x))*R.uniform(8,34)))
        seg(B,p,1.2,1.,CLOTH,9,.02)
    D['snow']=[];D['embers']=[[640,690,300],[1180,690,260]];D['cloths']=[[572,80,110,1],[692,80,100,0],[1540,206,110,1],[1766,206,120,0]]
    crows((632,40,0),(1146,86,0),(870,418,0))
    [lamp(x,y,r,e,q) for x,y,r,e,q in((250,200,240,.9,'sky'),(632,160,300,1.,'sky'),(1146,120,260,.9,'sky'),(730,440,240,.8,'sky'),(1070,390,200,.7,'sky'),(1590,280,280,.9,'sky'),(1840,360,160,.8,'fire'),(220,260,130,.8,'fire'),(700,690,420,.8,'fire'),(1200,690,380,.8,'fire'))]
    glow(632,140,120,.05);glow(1830,380,70,.06)
    near(('chain',420,240,260),('roots',980,60,4,80),('chain',1380,430,440),('rags',0,0,70,90));finish()
def crib(P,x,foot,w,h,t=0.,z=10,hood=True,cloth=None,star=False):
    """a cradle on rockers, with a carved head and turned bars"""
    a=w/2.;top=foot-h;rail=foot-h*.62
    for s in(-1,1): seg(P,[(x+s*a*.72,foot-h*.10),(x+s*a*.80,foot-h*.30)],w*.035,w*.03,WOOD,z,t-.04)
    seg(P,[(x+u*a*1.18,foot-3-abs(u)**2.2*h*.13) for u in np.linspace(-1,1,21)],w*.034+.6,w*.034+.6,WOOD,z+3,t+.03);seg(P,[(x+u*a*1.18,foot-3-abs(u)**2.2*h*.13-w*.02) for u in np.linspace(-1,1,21)],.8,.8,GOLD,z+7,t-.05) if w>60 else None
    b=box(x-a,rail,x+a,foot-h*.16)&(abs(xx-x)<a-(yy-rail)*.16);P.put(b,z-4,DARK,-.03)
    n=max(4,int(w/11))
    for j in range(n+1): u=j/n*2-1;X=x+u*a*.94;seg(P,[(X,rail),(X-u*h*.06,foot-h*.18)],max(.9,w*.018),max(.8,w*.014),WOOD,z+1,t+.04);w>60 and seg(P,[(X-u*h*.03,rail+h*.2),(X-u*h*.03,rail+h*.24)],w*.026,w*.026,GOLD,z+3,t-.06)
    if cloth is not None:
        d=(abs(xx-x+a*.25)<a*.52)&(yy>rail-h*.05)&(yy<rail+h*(.26+.05*0)+np.sin(xx*.35)*h*.04+np.sin(xx*.9)*1.4);P.put(d,z+6+np.sin(xx*.55)*1.3,cloth,t+.02)
    for y,q in((rail,w*.03),(foot-h*.17,w*.028)): seg(P,[(x-a*(1 if y==rail else .9),y),(x+a*(1 if y==rail else .9),y)],q+.7,q+.7,WOOD,z+4,t+.08)
    if hood:
        d=np.hypot((xx-x-a*.80)/(a*.40),(yy-rail)/(rail-top));H_=(d<1)&(yy<=rail)&(xx>x+a*.28);P.put(H_,z+2+6*np.sqrt(np.maximum(0,1-d*d)),WOOD,t-.03);P.put(H_&(d>.84),z+9,GOLD if w>60 else WOOD,t+.02);P.put(H_&(d<.70),z+1,DARK,-.05)
        if star: q=np.hypot(xx-x-a*.80,yy-(rail-(rail-top)*.42));P.put((abs(q-w*.045)<1.3),z+11,GOLD,.05)
    for s in(-1,1): seg(P,[(x+s*a,rail+h*.04),(x+s*a,rail-h*.14)],w*.03+.5,w*.022+.4,WOOD,z+6,t+.05);P.put(np.hypot(xx-x-s*a,yy-rail+h*.18)<w*.032+1,z+9,GOLD,t)
def mobile(x,y,r=17,n=5,seed=0):
    """something to look up at: a ring, and what she found to hang from it"""
    thread(x,0,x,y-9);seg(B,[(x,y-9),(x-r,y)],.6,.6,CLOTH,9,.1);seg(B,[(x,y-9),(x+r,y)],.6,.6,CLOTH,9,.1);e=np.hypot((xx-x)/r,(yy-y)/(r*.26));B.put((e<1.06)&(e>.86),12,GOLD,.02);q=np.random.default_rng(seed)
    for j in range(n):
        X=x+(j/(n-1.)*2-1)*r*.9;l=q.uniform(9,26);seg(B,[(X,y+1),(X,y+l)],.5,.5,CLOTH,9,.06);k_=(j+seed)%4
        if k_==0: skull(B,X,y+l+4,3.4,.06)
        elif k_==1: B.put(np.hypot(xx-X,yy-y-l-4)<4,12-np.hypot(xx-X,yy-y-l-4),GOLD,.02);B.put(np.hypot(xx-X-1.8,yy-y-l-3.4)<3.2,8,WALL,-.1)
        elif k_==2: seg(B,[(X-3,y+l+2),(X+3,y+l+7)],1.2,1.2,BONE,12,.05);seg(B,[(X+3,y+l+2),(X-3,y+l+7)],1.2,1.2,BONE,12,.05)
        else: u=abs(xx-X)+abs(yy-y-l-5)*.7;B.put(u<4.4,14-u,RED,.02)
def what_she_kept():
    begin('What She Kept','cradle',523);patch(-30,1310,24,284,61,1.,-.01);patch(90,430,70,284,63,1.4,.0)
    for x in(560,1000): window(x,40,112,226,.7,.0,1.35,11,True,.9,-.24)
    window(690,26,120,226,.35,.35,1.35,9,True,.6,-.24);rose(880,120,38,.5,.8)
    for x in(140,440,632,760,940,1068,1250): shaft(x,10,66,280,-.01,6,56)
    for a,b in((140,440),(440,632),(632,760),(760,940),(940,1068),(1068,1250)): m=(a+b)/2;rib(a,60,m,22,2.3,3,-.03);rib(b,60,m,22,2.3,3,-.03)
    for x in(200,380): niche(x,20,120,190,54,.0)
    # ---- the cradles. None of them has been slept in
    for i,(x,w,c) in enumerate(((186,50,CLOTH),(262,42,BLUE),(326,54,BONE),(398,44,CLOTH),(500,56,BLUE),(584,44,CLOTH),(662,52,LEAF),(812,46,CLOTH),(884,58,BONE),(964,44,BLUE),(1130,48,CLOTH),(1196,54,LEAF))): crib(B,x,280,w,w*.92,-.04+.02*(i%3),9,True,c)
    for i,(x,y) in enumerate(((236,104),(330,96),(500,92),(612,86),(812,70),(944,88),(1130,96),(1196,118))): mobile(x,y,16+i%3*2,5,i)
    # ---- a shelf of what else she kept: shoes, a wooden horse, a row of cups
    for x0,x1,y in((1092,1232,190),(766,850,212)):
        B.put(box(x0,y,x1,y+5),22,WOOD,.04)
        for x in(x0+12,x1-12): seg(B,[(x,y+5),(x,y+18)],2.4,1.2,WOOD,14,-.05)
        for j,x in enumerate(range(x0+10,x1-8,15)):
            if j%3==0: seg(B,[(x-4,y-2),(x+3,y-2)],2.2,2.4,CLOTH,24,.0);seg(B,[(x-3,y-3),(x-3,y-8)],2.,2.,CLOTH,24,.02)
            elif j%3==1: B.put(box(x-4,y-9,x+4,y),25-abs(xx-x),GOLD,-.05);seg(B,[(x+4,y-7),(x+7,y-5),(x+4,y-3)],.8,.8,GOLD,24,-.05)
            else: seg(B,[(x-5,y-7),(x+4,y-7)],2.6,2.6,WOOD,25,.05);[seg(B,[(x+q,y-6),(x+q,y-1)],1.,1.,WOOD,24,.0) for q in(-5,-2,2,4)];seg(B,[(x+4,y-8),(x+7,y-13),(x+10,y-11)],1.8,1.4,WOOD,25,.07)
    footing(((160,60,300,352,'skulls'),(420,60,300,352,'skulls'),(700,70,300,352,'skulls'),(980,60,300,352,'skulls'),(1200,50,300,352,'skulls')))
    for x0,x1,y in((340,460,200),(500,640,140),(720,840,200)):
        slab(x0,x1,y,'gap')
        for x in(x0+8,x1-8): thread(x,0,x,y)
    debris((60,130,280,7),(700,744,280,6),(1240,1262,280,5));cracks(8)
    for x,y in((30,0),(116,0),(468,0),(742,0),(1040,0),(1262,0)): thread(x,y,x+R.uniform(-10,10),276)
    D['cloths']=[[440,84,120,1],[760,84,110,0],[1068,84,120,1]];D['embers']=[[880,280,160]]
    [lamp(x,y,r,e,q) for x,y,r,e,q in((560,190,180,.9,'sky'),(1000,190,180,.9,'sky'),(880,130,160,.8,'sky'),(200,240,140,.8,'fire'),(500,250,130,.8,'fire'),(900,250,130,.7,'fire'),(1130,240,150,.8,'fire'),(330,170,160,.6,'sky'))]
    near(('rags',0,0,80,70),('chain',610,190,200),('rags',1420,0,90,80),('roots',1000,0,3,70));finish()
def the_empty_nursery():
    begin('The Empty Nursery','cradle',557);patch(-30,1310,40,284,71,1.,-.02);patch(500,1000,60,284,73,1.3,.0)
    # papered once, in stripes, by somebody who was sure
    z=(yy>70)&(yy<282)&(xx>520)&(xx<980)&(smooth(H,W,18,18,75)<.55)&(B.m==WALL);B.put(z,6.5+smooth(H,W,6,6,76)*.3,CLOTH,-.13+.07*((np.floor(xx/11)%2)<1));B.put(z&((((xx/22)%1-.25)**2*484+(((yy+np.floor(xx/22)*13)/26)%1-.5)**2*676)<7),7.5,GOLD,-.06)
    window(622,40,120,226,.4,.5,1.35,10,True,.9,-.24);window(864,40,120,226,.4,.35,1.35,10,True,.9,-.24);rose(1140,124,46,.5,.7);window(360,30,130,226,.35,.6,1.35,9,True,.6,-.24)
    for x in(250,470,742,1000,1256): shaft(x,10,76,280,-.02,6,64)
    for a,b in((250,470),(470,742),(742,1000),(1000,1256)): m=(a+b)/2;rib(a,74,m,32,2.3,3,-.03);rib(b,74,m,32,2.3,3,-.03)
    # one cradle tipped on its side, and a chair drawn up to where it stood
    for i,(x,w,c) in enumerate(((318,46,BLUE),(560,54,CLOTH),(1060,60,BONE),(1200,44,LEAF))): crib(B,x,280,w,w*.92,-.04+.02*(i%3),9,True,c)
    for q in(-13,13): seg(B,[(812+q,280),(812+q,238)],2.4,2.,WOOD,20,.0)
    seg(B,[(797,240),(827,240)],3.4,3.4,WOOD,24,.06);[seg(B,[(799+q*6.5,238),(798+q*7,186)],1.6,1.4,WOOD,18,.0) for q in range(5)];seg(B,[(794,186),(830,186)],2.6,2.6,WOOD,20,.08);B.put((abs(xx-812)<15)&(yy>226)&(yy<256+5*np.sin(xx*.5)),27+np.sin(xx*.6)*1.3,CLOTH,-.02)
    # a horse on rockers
    seg(B,[(662+u*30,278-abs(u)**2*9) for u in np.linspace(-1,1,15)],2.2,2.2,WOOD,18,.03);[seg(B,[(662+q,272-abs(q)*.1),(662+q*.6,246)],2.4,2.8,WOOD,17,.0) for q in(-18,18)];seg(B,[(644,244),(678,242)],7.,6.4,WOOD,19,.03);seg(B,[(676,240),(688,222),(698,224)],4.6,3.,WOOD,20,.05);seg(B,[(672,232),(684,214)],1.8,1.2,LEAF,22,.05)
    for i,(x,y) in enumerate(((420,96),(560,90),(700,86),(812,92),(940,100),(1060,112))): mobile(x,y,16+i%3*2,5,i+1)
    footing(((80,60,150,300,'skulls'),(210,30,220,330,0),(420,60,300,352,'skulls'),(700,70,300,352,'skulls'),(980,60,300,352,'skulls'),(1190,50,300,352,'skulls')))
    for x0,x1,y in((880,1000,200),(1060,1160,140)):
        slab(x0,x1,y,'gap')
        for x in(x0+8,x1-8): thread(x,0,x,y)
    debris((262,290,280,8),(720,742,280,5),(1236,1260,280,6),(182,198,200,6));cracks(8)
    for x,y in((60,0),(180,0),(300,0),(742,0),(1000,0),(1256,0)): thread(x,y,x+R.uniform(-10,10),276 if x>250 else 120)
    D['cloths']=[[470,96,120,1],[742,96,110,0],[1000,96,120,1]];D['embers']=[[640,280,160]];D['snow']=[]
    [lamp(x,y,r,e,q) for x,y,r,e,q in((622,190,190,.9,'sky'),(864,190,190,.9,'sky'),(360,190,150,.7,'sky'),(1140,130,170,.8,'sky'),(80,100,150,.8,'fire'),(320,250,130,.8,'fire'),(560,250,140,.7,'fire'),(1080,240,150,.8,'fire'))];glow(742,180,120,.04)
    near(('rags',0,0,70,60),('chain',520,180,200),('roots',1100,0,3,70),('rags',1430,0,80,80));finish()
def the_red_loom():
    begin('The Red Loom','cradle',563)
    # ---- the frame: two beams as long as a ship, and the warp still on it
    patch(-20,190,30,284,81,1.,.0);patch(1000,1310,40,284,83,1.1,.0)
    for y,r in((66,9),(232,8)): seg(B,[(210,y+4),(1000,y-4)],r+1.6,r+1.6,WOOD,10,-.12);seg(B,[(210,y+4),(1000,y-4)],r,r,WOOD,12,.0);[B.put((abs(xx-x)<3)&(abs(yy-y)<r+2),20,IRON,.02) for x in range(230,1000,96)]
    for x in(224,612,990): seg(B,[(x,20),(x,330)],9,9,WOOD,14,-.02);seg(B,[(x-2,20),(x-2,330)],2.4,2.4,WOOD,20,.08)
    for j in range(92):
        x=236+j*8.2
        if (j*7)%23<3 or abs(x-612)<12: continue
        l=1. if (j*5)%11 else R.uniform(.3,.7);seg(B,[(x,72),(x+R.uniform(-1.5,1.5),72+(154*l))],.8,.7,CLOTH,8,-.02+.05*(j%3==0));l<1 and seg(B,[(x,72+154*l),(x+R.uniform(-9,9),72+154*l+22)],.7,.4,CLOTH,8,.03)
    # what she had woven before she stopped: the kingdom, small, in red
    zz=(xx>250)&(xx<590)&(yy>150+smooth(H,W,20,900,85)*14)&(yy<224);B.put(zz,10+np.sin(xx*.77)*.6+np.sin(yy*1.1)*.4,CLOTH,-.10)
    for x,h_,w in((290,40,7),(320,58,9),(352,36,6),(410,30,12),(470,50,8),(500,64,10),(540,38,7)): B.put(zz&(abs(xx-x)<w)&(yy>222-h_),11,GOLD,-.10);B.put(zz&(abs(xx-x)<(yy-(212-h_))*.5)&(yy>212-h_)&(yy<=222-h_),11,GOLD,-.04)
    B.put(zz&(yy>214),11,GOLD,-.14)
    # her shuttle, and spools as big as barrels
    seg(B,[(700,214),(790,206)],6,1.4,BONE,22,.02);seg(B,[(700,214),(640,220)],6,1.4,BONE,22,.02)
    for x,y in((60,280),(104,280),(82,244),(1210,280),(1168,280)): B.put((abs(xx-x)<16)&(yy>y-30)&(yy<y-4),12+np.sqrt(np.maximum(0,256-(xx-x)**2))*.6+np.sin(yy*1.6)*.7,CLOTH,.0);[B.put((abs(xx-x)<20)&(yy>=y+a)&(yy<y+a+5),20,WOOD,.05) for a in(-35,-5)]
    for i,x in enumerate((30,150,1040,1240)): column(B,x,11,60,280,TRIM,8,(170,),-.03,0);capital(B,x,11,58,TRIM,-.02)
    niche(1120,24,130,230,84,.0);rose(1190,108,28,.5,.6)
    # ---- the islands that are left of the floor
    footing(((80,60,300,352,'skulls'),(410,34,280,352,0),(700,38,240,352,'skulls'),(1140,90,300,352,'skulls')))
    for x in range(186,1010,21): seg(B,[(x+R.uniform(-7,7),344),(x+R.uniform(-24,24),344-R.uniform(24,70))],1.9,.6,IRON,6,-.05)
    for _ in range(14):
        x=R.uniform(190,980);p=[(x,338)]
        for j in range(12): p.append((p[-1][0]+R.uniform(4,11),338-abs(np.sin(j*.8+x))*R.uniform(6,22)))
        seg(B,p,1.2,1.,CLOTH,9,.02)
    for x0,x1,y in((360,460,260),(660,760,220)):
        for x in(x0+10,x1-10): thread(x,0,x,y)
    for x,y,n in((182,300,50),(1018,300,50),(366,290,40),(754,260,60)): roots(F,x,y,3,n,WOOD,2.2,1.,-.06)
    debris((130,166,280,7),(1024,1046,280,6),(1230,1262,280,6));cracks(6)
    for j,x in enumerate(range(260,980,60)): thread(x,0,x+(40 if j%2 else -30),66)
    D['embers']=[[420,330,220],[840,330,220]];D['cloths']=[[30,90,110,1],[1040,90,120,0]];D['snow']=[]
    [lamp(x,y,r,e,q) for x,y,r,e,q in((420,160,280,.9,'sky'),(800,150,280,.9,'sky'),(90,230,160,.9,'fire'),(1130,220,190,.9,'fire'),(560,320,300,.7,'fire'),(880,320,260,.7,'fire'))];glow(420,190,130,.05)
    near(('chain',240,120,160),('roots',760,0,4,80),('rags',1420,0,90,80));finish()
def the_cradle():
    begin('The Cradle','cradle',541)
    # the ribs of the world, bent over one bed
    for s in(-1,1):
        for j,(x,y,h,w) in enumerate(((330,286,300,300),(330,286,262,236),(330,286,232,178))):
            p=[(x+s*w*np.cos(u)**.8,y-h*np.sin(u)) for u in np.linspace(0,1.40,30)];seg(B,p,11-j*1.6,4.2-j*.6,BONE,4+j*2,-.22+j*.05);seg(B,[(a+s*-2,b-1) for a,b in p],3.4-j*.5,1.4,BONE,9+j*2,-.12+j*.05)
    for x0,x1,q in((-20,74,71),(586,662,73)): patch(x0,x1,96,284,q,1.1,-.02)
    for x in(52,610): shaft(x,11,100,280,-.01,6,92)
    # the bed itself, twice the size it ever needed to be
    crib(B,330,281,186,150,.02,12,True,CLOTH,True)
    b=np.hypot((xx-296)/30,(yy-196)/9);B.put(b<1,27+4*np.sqrt(np.maximum(0,1-b*b)),BONE,-.17);[seg(B,[(280+j*14,189),(286+j*14,203)],.7,.7,BONE,30,-.28) for j in range(3)]
    for j,x in enumerate((120,176,232,284,330,376,428,484,540)): thread(x,0,330+(x-330)*.34,150+abs(x-330)*.10,6 if x<330 else -6)
    for j,(x,y) in enumerate(((176,92),(484,88))): mobile(x,y,19,5,j+2)
    footing(((110,60,296,352,'skulls'),(330,90,296,352,'skulls'),(550,60,296,352,'skulls')));debris((74,110,280,6),(560,586,280,5));cracks(6)
    for i,(x,l) in enumerate(((96,60),(212,40),(452,44),(560,64))):      # thread, spilled across the floor
        p=[(x-l/2+l*u,281-abs(np.sin(u*9+i))*3) for u in np.linspace(0,1,14)];seg(F,p,1.1,1.1,CLOTH,14,.02)
    D['embers']=[[330,270,200]];D['cloths']=[[52,120,110,1],[610,120,110,0]]
    [lamp(x,y,r,e,q) for x,y,r,e,q in((330,170,260,1.1,'sky'),(330,214,130,.9,'fire'),(70,256,130,.9,'fire'),(576,256,130,.9,'fire'))];glow(330,190,110,.07)
    near(('rags',0,0,70,60),('rags',600,0,60,74));finish()
# ================================================================ the hill, for the endings
def dawn():
    """a hill, a tree, and the morning. One picture before the sun is up and one after"""
    h,w=230,520;Y,X=np.mgrid[0:h,0:w].astype(np.float32);hexes=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.uint8)
    hill=lambda c,a,s,seed,am=3.:c+a*((X-s)/w)**2*4+smooth(4,w,46,1,seed)[0][None,:]*am
    for name,sky,ray,far,mid,near_,bark,leaf in(('living','5a4a78 8a5f86 bf7a80 e59a72 f7bf76 fde09a fff3c8','fffbe6','c08078 a8686c','7a5a64 946a62 d09866','2a2030 3d2c38 6a4a40 c88a50','1c121c 33212a 6a4236 d08a50','2a2834 4a3e40 86603f d59a4c ffe09a'),('dead','0f1230 1a1f48 2b3166 454a86 6c6aa0 9c90b4 c8b4c4','f4ead8','3a3f70 30345f','232850 2c3262 4a5088','0d0f22 141833 222a50 4a588c','080a18 10142a 222848 5a6498','0f1428 1a2342 2c3a64 5470a0 a8c4dc')):
        C=hexes(sky);sx,sy=318,136 if name=='living' else 158;n=len(C);v=smooth(h,w,60,7,3)*.5+smooth(h,w,20,4,4)*.3;q=np.hypot((X-sx)/1.5,Y-sy);u=np.clip((Y/150.)*.55+np.exp(-(q/70)**2)*.62+v*.07,0,1);d=(((np.floor(X)+np.floor(Y)*2)%4)+.5)/4-.5;O_=C[np.clip(np.round(mode(np.clip(np.round(u*(n-1)*2),0,2*n-2).astype(int),3,1)/2.+d*.35),0,n-1).astype(int)]
        an=np.arctan2(Y-sy,X-sx);O_[(np.sin(an*17+1)>.80+q/700)&(q>30)&(q<165)&(((X+Y*2)%4)<np.where(q<70,2,1))&((q<115)|(Y%2<1))&(Y<sy)&(name=='living')]=C[-1]
        sun=np.hypot(X-sx,Y-sy);O_[sun<25 if name=='living' else (np.hypot(X-150,Y-44)<13)&~(np.hypot(X-155,Y-41)<11)]=hexes(ray)[0]
        if name=='dead': O_[(np.random.default_rng(5).random((h,w))<.0022)&(Y<110)]=C[-1]
        fr=hexes(far);y0=hill(132,-8,120,11,5);O_[Y>y0]=fr[0];O_[Y>y0+7]=fr[1]
        for tx,th in((60,26),(74,40),(84,30),(98,22),(430,20),(444,32),(456,24)):       # the kingdom, very small, still standing
            z=(abs(X-tx)<3.4)&(Y>y0-th)&(Y<y0+3);O_[z]=fr[1];O_[(abs(X-tx)<(Y-(y0-th-9))*.42)&(Y>y0-th-9)&(Y<=y0-th)]=fr[1]
        M=hexes(mid);y1=hill(152,-14,430,13,4);O_[Y>y1]=M[1];O_[(Y>y1)&(Y<y1+2)]=M[2];O_[Y>y1+9]=M[0]
        N=hexes(near_);y2=186-34*np.exp(-((X-352)/120)**2)+smooth(4,w,30,1,17)[0][None,:]*1.4;g=Y>y2;t=np.clip(2-(Y-y2)/9+smooth(h,w,5,3,18)*.6,0,2).astype(int);O_[g]=N[t][g];O_[g&(Y<y2+1.6)]=N[3]
        r=np.random.default_rng(9)
        for x in range(4,w-4,2):
            b=int(y2[0,x] if y2.shape[0]==1 else y2[int(0),x]);l=int(r.integers(1,6));O_[max(0,b-l):b+1,x]=N[3 if r.random()<.45 else 1]
        # the tree
        Bk=hexes(bark);Lf=hexes(leaf);tm=np.zeros((h,w),np.float32);tips=[];r=np.random.default_rng(21)
        def limb(x0,y0,x1,y1,a,b):
            dx,dy=x1-x0,y1-y0;u=np.clip(((X-x0)*dx+(Y-y0)*dy)/(dx*dx+dy*dy+1e-6),0,1);e=np.hypot(X-x0-u*dx,Y-y0-u*dy);rr=a+(b-a)*u;z=e<rr;side=((X-x0-u*dx)*-1 if sx<x0 else (X-x0-u*dx))/np.maximum(rr,.5);O_[z]=Bk[np.clip(1.2+side*1.7,0,3).astype(int)][z]
        def grow(x,y,a,l,b,k_):
            for i in range(3): a+=r.normal()*.13;x1,y1=x+np.cos(a)*l/3,y+np.sin(a)*l/3;limb(x,y,x1,y1,b,b*.86);x,y,b=x1,y1,b*.86
            if k_<=2: tips.append((x,y))
            if k_==0: return
            for s in(-1,1): grow(x,y,a+s*r.uniform(.32,.66),l*r.uniform(.66,.82),b*.72,k_-1)
        fx=366;fy=float(y2[0,fx]);grow(fx,fy+3,-np.pi/2-.10,34,6.6,5)
        for s in(-1,1,-.5): limb(fx+s*3,fy-6,fx+s*17,fy+4,3.6,1.)
        lum=np.zeros((h,w),np.float32);cov=np.zeros((h,w),bool);wob=smooth(h,w,3,3,31)*2.
        for x,y in tips:
            for _ in range(3): X0,Y0,R0=x+r.normal()*9,y+r.normal()*6-2,r.uniform(5,11);e=np.hypot(X-X0,(Y-Y0)*1.25)+wob;z=e<R0;s=1-e/R0;w_=((X0-X)/R0*.8+(Y-Y0)/R0*-.3 if sx<X0 else 0)+.25*s;lum=np.where(z&(~cov|(r.random()<.6)),w_,lum);cov|=z
        hole=smooth(h,w,3,4,33)>1.15;cov&=~hole;gl=np.clip(1.9+lum*2.1+smooth(h,w,2,2,35)*.55-np.clip((X-fx)/70,-.6,1)*.5,0,4).astype(int);O_[cov]=Lf[gl][cov]
        for _ in range(26): x,y=int(r.uniform(fx-90,fx+60)),int(r.uniform(60,190));O_[y:y+1,x:x+2]=Lf[3]        # it is letting go of a few
        Image.fromarray(O_).save(k.ART+'bg_dawn_%s.png'%name)
    print('dawn')
# ================================================================ the sky, and who is in it
def beyond():
    O=k.ART;hexes=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.uint8)
    def sky(name,tones,fig,ray,seed,her=True):
        h,w=470,836;Y,X=np.mgrid[0:h,0:w].astype(np.float32);C=hexes(tones);n=len(C);cx,cy=w*.56,h*.36;q=np.hypot(X-cx,Y-cy);an=np.arctan2(Y-cy,X-cx);r0=92
        v=smooth(h,w,70,12,seed)*.5+smooth(h,w,26,6,seed+1)*.32+smooth(h,w,9,3,seed+2)*.18;swirl=np.sin(an*3+q*.028+v*1.6)*.10;u=.10+np.exp(-((q-r0)/120)**2)*.50*(q>r0-4)+v*.09+swirl+Y/h*.10;t=np.clip(u*(n-1)+.5,0,n-2).astype(int);O_=C[mode(t,3,1)]
        st=(np.random.default_rng(seed).random((h,w))<.0010)&(q>200);O_[st]=C[-2]
        # her halo is the eclipse: a ring of fire, and a wheel of thin blades
        T=hexes(ray);O_[(q<r0+3)]=T[3];O_[(q<r0-1)]=T[2];O_[q<r0-5]=C[0]
        m=36;j=np.round(an/(2*np.pi/m));off=abs(an-j*2*np.pi/m)*q;l=np.where(j%3==0,172,np.where(j%3==1,140,126));z=(q>r0+7)&(q<l);wd=np.clip((l-q)/26,.5,1.7);O_[z&(off<wd)]=T[2];O_[z&(off<wd*.45)]=T[3];O_[(abs(q-r0-16)<1.1)]=T[1];O_[(abs(q-l)<2.2)&(off<2.2)]=T[3]
        # and she is bent over it as over a crib
        E=hexes(fig);hx_,hy=cx-6,cy+4;hood=((X-hx_)/45)**2+((Y-hy)/58)**2;sh=48+np.clip(Y-hy-34,0,999)*1.05+22*np.exp(-((Y-hy-70)/30)**2);body=(Y>hy+16)&(abs(X-hx_)<sh);fold=np.sin((X-hx_)*.10*(1-np.clip((Y-hy)/900,0,.5))+np.sin(Y*.018)*1.3)+smooth(h,w,30,8,seed+7)*.25
        a=(hood<1)|body;ti=np.clip(1.2+fold*.9+(X-hx_>0)*-.35,0,2).astype(int);a&=her;O_[a]=E[ti][a];edge=a&~(cv2.erode(a.astype(np.uint8),np.ones((3,3),np.uint8))>0)&(Y<hy+170);O_[edge]=E[4]
        face=((X-hx_+4)/24)**2+((Y-hy-12)/36)**2;face=np.where(her,face,9);O_[face<1]=E[0];sk=((X-hx_+5)/15)**2+((Y-hy-8)/19)**2;sk=np.where(her,sk,9);O_[(sk<1)]=E[3];O_[(sk<1)&(X>hx_-1)]=E[2]
        for s in(-1,1): e=((X-hx_+5-s*6.4)/4.3)**2+((Y-hy-9)/5.4)**2;O_[(e<1)&her]=E[0]
        jaw=((X-hx_+5)/8.5)**2+((Y-hy-27)/10)**2;jaw=np.where(her,jaw,9);O_[(jaw<1)&(Y>hy+24)]=E[2];O_[(jaw<1)&(Y>hy+24)&(Y<hy+27)]=E[0];O_[(abs(X-hx_+5)<1.4)&(abs(Y-hy-17)<3)&her]=E[0]
        for s in(-1,1):           # tears, or thread
            z=(abs(X-hx_+5-s*6.4)<.8)&(Y>hy+13)&(Y<hy+110+s*22)&her;O_[z]=T[1]
        # two long hands, held out beneath the world
        for s in((-1,1) if her else ()):
            px,py=hx_+s*150,hy+196
            for f in range(5):
                ang=-np.pi/2+(f-2)*.24-s*.35;L_=(58,74,80,72,44)[f]
                for u_ in np.linspace(0,1,60): bx=px+(f-2)*10+np.cos(ang)*L_*u_+(-s)*14*u_*u_;by=py+np.sin(ang)*L_*u_;b=np.hypot(X-bx,Y-by)<4.2-2.6*u_;O_[b]=E[3 if f%2 else 2]
            pal=((X-px)/29)**2+((Y-py-12)/23)**2;O_[pal<1]=E[2]
        # mist closes over the rest of her
        k_=np.clip((Y-(hy+150)+smooth(h,w,60,14,seed+9)*26)/150,0,1);d=(((np.floor(X)+np.floor(Y)*2)%4)+.5)/4;fg=np.floor(k_*4+d*.0)/4;mist=C[np.clip((.34+v*.08)*(n-1),0,n-2).astype(int)];O_=(O_*(1-fg[...,None])+mist*fg[...,None]).astype(np.uint8)
        Image.fromarray(O_).save(O+name+'.png')
    sky('bg_cradle_living','0b0611 160a1b 250f27 3b1734 571f3f 7d2c48 a84a53 d27d6b f0b996 fff1da','07030b 120818 20102a 6a4552 a85a58','4a1626 9a3038 f0906a fff0cc',91)
    sky('bg_cradle_dead','8d857f a79e94 bfb6a9 d3cabb e2dac9 ede6d6 f5efe2 faf6ec fefcf6 ffffff','3a3038 5a4c52 776868 e9dcc6 fff6e4','a08878 b05048 c8463e fff4e4',91)
    sky('bg_cradle_empty_living','0b0611 160a1b 250f27 3b1734 571f3f 7d2c48 a84a53 d27d6b f0b996 fff1da','07030b 120818 20102a 6a4552 a85a58','4a1626 9a3038 f0906a fff0cc',91,False)
    sky('bg_cradle_empty_dead','8d857f a79e94 bfb6a9 d3cabb e2dac9 ede6d6 f5efe2 faf6ec fefcf6 ffffff','3a3038 5a4c52 776868 e9dcc6 fff6e4','a08878 b05048 c8463e fff4e4',91,False)
    def isles(name,seed,tones,w,n,big):
        h=355;Y,X=np.mgrid[0:h,0:w].astype(np.float32);r=np.random.default_rng(seed);C=hexes(tones);out=np.zeros((h,w,4),np.uint8);rough=smooth(h,w,6,6,seed)
        def fill(m,c): out[m,:3]=C[c];out[m,3]=255
        for i in range(n):
            x=(i+r.uniform(.2,.8))*w/n;y=r.uniform(70,235);s=r.uniform(26,60)*(1.5 if big else .9);dx=(X-x+w/2)%w-w/2
            fill((abs(dx)<.8)&(Y<y),1)                      # hung from above
            if r.random()<.6: fill((abs(dx-s*.6)<.6)&(Y<y),1)
            fill((abs(dx)<s*(1-np.clip((Y-y)/(s*1.1),0,1)**1.3)+rough*3)&(Y>=y)&(Y<y+s*1.1),0);fill((abs(dx)<s)&(abs(Y-y-1)<1.8),2)
            for _ in range(int(r.integers(2,5))):           # what was standing on it still is
                a=r.uniform(-.75,.75)*s;b=r.uniform(4,9)*(1.4 if big else 1);t=r.uniform(24,62)*(1.3 if big else .9);up=r.random()<.72;Yq=(y-Y) if up else (Y-y-s*.35);u=Yq/t;e=abs(dx-a);fill((u>0)&(u<.62)&(e<b),0);fill((u>0)&(u<.62)&(dx-a<-b*.3)&(e<b),1);fill((u>=.62)&(u<1)&(e<b*1.25*(1-(u-.62)/.38)),1);fill((u>.2)&(u<.34)&(e<b*.22),3 if r.random()<.6 else 1)
        if big:                                             # the ribs of the cradle itself
            for i in range(9):
                x0=(i+.5)*w/9
                for s_ in np.linspace(0,1,150): px=x0+np.sin(s_*2.3)*62;py=h-s_*300;q=np.hypot((X[max(0,int(py-9)):int(py+9)]-px+w/2)%w-w/2,Y[max(0,int(py-9)):int(py+9)]-py)<7.5*(1-s_*.8);sl=out[max(0,int(py-9)):int(py+9)];sl[q,:3]=C[1];sl[q,3]=255;q2=q&(((X[max(0,int(py-9)):int(py+9)]-px+w/2)%w-w/2)<-2.2*(1-s_));sl[q2,:3]=C[2]
        Image.fromarray(out).save(O+name+'.png');Image.fromarray(np.dstack([np.full((h,w),128,np.uint8)]*2+[np.full((h,w),255,np.uint8),out[...,3]])).save(O+name+'_n.png')
    isles('van_cradle_far',61,'3a1c38 4e2844 74404f d88a68',1200,11,False);isles('van_cradle_mid',67,'140a18 241228 4a2540 b8553f',1300,5,True);print('beyond')
ALL=[where_two_stand,what_she_kept,the_empty_nursery,the_red_loom,the_cradle,dawn,beyond]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
