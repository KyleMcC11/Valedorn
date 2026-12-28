"""The Cathedral of Silence. python3 paint_silence.py [room ...]
Moonlit marble, bells without tongues, saints who hide their faces, and floors that have fallen into the crypts below."""
import sys,numpy as np,cv2,paintkit as k
from PIL import Image
from paintkit import *
from flat import mode,noise as smooth
k.MOODS['silence']={WALL:'070914 101628 1b253c 2b3954 465674 7185a1 aebccd',TRIM:'090b14 171c2c 2a3144 454f64 6d7a8d 9fabb5 dce1df',STONE:'0b0d16 1d2333 373f51 5c6675 8c969f c1c8c6 f3f3e6',DARK:'04060d 090d18 0f1523 172032 212b40 303c54 47556f',
 RED:'100a1c 23142f 3e214c 623672 8e5b98 bc90bf ead2e6',BLUE:'07101f 10233f 1c3f66 2f6391 5597bd 93c8dd def3f5',BONE:'131a2b 2f3b52 566680 8696a8 b4c2cb dde6e6 ffffff',CLOTH:'100710 280e1e 48162a 6d2235 94384a b96370 e0a6a4',WOOD:'0b0a10 1a171f 2d272f 463c42 64565a 867776 b0a49c',IRON:'07080e 11141d 1d222e 2f3644 4a5262 6f7888 a9b2bb'}
def begin(*a):
    k.begin(*a)
    for n in 'H W xx yy B F R D S'.split(): globals()[n]=getattr(k,n)
def dumb_bell(P,x,y,s,top,t=0.,tilt=0.):
    """a bell hung to be seen; there is nothing inside it to strike"""
    chain(P,x,top,y-2,3.4,IRON);X=(xx-x)-tilt*(yy-y);q=(yy-y)/(46*s);w=(13+7*np.clip(q,0,1)+15*np.clip(q,0,1)**4)*s;b=(q>-.06)&(q<1)&(abs(X)<w);P.put(b,10+np.sqrt(np.maximum(0,w*w-X*X))*.8,GOLD,t-.16);P.put((q>-.14)&(q<.08)&(abs(X)<10*s),12+np.sqrt(np.maximum(0,100*s*s-X*X))*.7,GOLD,t-.10)
    for a in(.16,.62,.80): P.put(b&(abs(q-a)<.022),14+w*.75,GOLD,t+.05)
    e=((X)/(35*s))**2+((yy-y-46*s)/(6.5*s))**2;P.put(e<1,24,GOLD,t+.10);P.put(e<.74,2,DARK,-.12)
    for j in(-1,0,1): P.put(b&(abs(X-j*13*s)<4*s)&(abs(q-.40)<.11),14+w*.8,GOLD,t+.10*(1-abs(j)))       # saints cast in the bronze, worn flat
def organ(cx,foot,n=13,w=9.5,t=0.):
    """an organ with its pipes stopped"""
    for j in range(n):
        u=j-(n-1)/2;x=cx+u*w;top=foot-150+abs(u)*11-(abs(u)>4)*(abs(u)-4)*22;column(B,x,w*.42,top,foot-34,IRON,8,(top+6,),t+.03-(j%2)*.03);B.put((abs(xx-x)<2.2)&(yy>foot-58)&(yy<foot-48),4,DARK,-.1);B.put((abs(xx-x)<w*.5)&(abs(yy-foot+70)<4),15,CLOTH,-.05)
    band(B,cx-n*w/2-5,cx+n*w/2+5,foot-36,((4,5),(3,2),(24,0),(5,4)),WOOD,9,t);[B.put(arch(cx+q*18,6,foot-22,foot-8,1.3)<0,3,DARK,-.05) for q in range(-3,4)]
def drift(x0,x1,y,h,P=None):
    """snow lying where the roof is gone"""
    P=P or F;u=np.clip((xx-x0)/(x1-x0),0,1);e=h*np.sin(u*np.pi)**.6*(.7+.3*np.sin(xx*.06+x0))
    base=y if not np.isscalar(y) else np.full(W,y);q=yy-base[None,:];P.put((xx>x0)&(xx<x1)&(q>-e)&(q<2+smooth(H,W,3,30,int(x0))*2+e*.5),15-q*.12+smooth(H,W,7,5,int(x1))*.6,BONE,-.01)
def fallen(cx,y,r,l,a=0.,P=None,t=-.05):
    """the drum of a pillar lying where it came down"""
    P=P or B;c,s=np.cos(a),np.sin(a);p=(xx-cx)*c+(yy-y)*s;q=-(xx-cx)*s+(yy-y)*c;z=(abs(p)<l)&(abs(q)<r);P.put(z,6+np.sqrt(np.maximum(0,r*r-q*q))*.8+1.1*np.cos(np.arcsin(np.clip(q/r,-1,1))*7),TRIM,t);e=((p+l)/(r*.42))**2+(q/r)**2;P.put(e<1,16,TRIM,t+.10);P.put((e<.5)&(e>.42),12,TRIM,-.1)
def the_silent_nave():
    begin('The Silent Nave','silence',401);wall(.35,1.7,.0);G=np.array([640-(np.argmax(~S[::-1,x])-80) if False else H-np.argmax(~S[::-1,x]) for x in range(W)],np.float32);up=yy<345
    XS=[24,186,348,506,664,822,980,1138,1296,1454,1612,1890]
    # ---- the nave: tall lights, and where they stand empty, the night
    for i,x in enumerate((105,267,427,585,743,901,1059,1217,1375)):
        if i==0: deep(x,40,170,300,-.02,1.2,True,9);continue
        window(x,48,132,236,.62 if i in(1,7,8) else (.3 if i in(4,) else None),.0 if i in(1,4,7,8) else .5,1.35,11,True,.9 if i in(2,3,5,6) else .5,-.28)
    for x in XS[:-1]: shaft(x,10,92,300,.0,6,84)
    for a,b in zip(XS[:-2],XS[1:-1]): arcade(a+16,b-16,5,252,300,tuple(q for q in range(5) if (q*7+int(a))%3==0),-.04)
    band(B,20,1700,240,((3,3),(5,1),(3,4)),TRIM,6)
    vault(XS[:-1],86,34,-.01)
    # three places where the roof has come down
    for x0,x1,y in((400,660,78),(770,1100,96)):
        e=y*np.sqrt(np.clip(1-((xx-(x0+x1)/2)/((x1-x0)/2))**2,0,1))+smooth(H,W,10,900,int(x0))*9+np.round(smooth(H,W,6,900,int(x1))*2)*6;z=(yy<e)&(xx>x0)&(xx<x1);B.cut(z);r=(yy>=e)&(yy<e+4)&(xx>x0)&(xx<x1)&(B.m>=0);B.put(r,12,BONE,.08)
    # ---- the choir: an organ with stopped mouths, a rose gone dark, and an angel that will not look
    rose(1745,112,62,.5,.45);organ(1530,262,15,9);statue(1745,240,118,None,-.17)
    band(B,1664,1826,206,((4,6),(5,2),(26,0),(5,5)),TRIM,14,.02);[B.put((lambda d:(d<0))(arch(1680+j*22,7,222,234,1.3)),6,DARK,.05) for j in range(7)];B.put(box(1690,240,1800,241),20,TRIM,.1)
    for x in(1646,1846): niche(x,17,130,216,70,.02)
    for x,y,s,tl in((500,150,1.15,.10),(585,96,.8,0),(846,120,1.2,-.08),(1290,120,.75,0),(1420,104,.62,0)): dumb_bell(B,x,y,s,20,.02,tl)
    # ---- beneath: the crypts it was built to cover
    h,m=courses(k.SEED+44,12,19,22,46);B.put(yy>=345,h,WALL,m-.14)
    for x,hf in((120,64),(278,64),(1190,70),(1350,70),(1510,70),(1670,70)): deep(x,hf,470,642,-.02,1.05,True,10)
    for x in(200,1270,1430,1590): column(B,x,17,430,640,TRIM,8,(),-.04,0);capital(B,x,17,424,TRIM,-.02);base(B,x,17,640,TRIM,-.04)
    for x in(44,356,1110,1750): column(B,x,12,430,642,TRIM,7,(),-.05,0);capital(B,x,12,424,TRIM,-.03);base(B,x,12,642,TRIM,-.05)
    for a,b in((44,200),(200,356),(1110,1270),(1270,1430),(1430,1590),(1590,1750)): rib(a,424,(a+b)/2,366,2.4,4,-.05);rib(b,424,(a+b)/2,366,2.4,4,-.05)
    ossuary(388,600,420,5,17,-.08);ossuary(640,850,404,6,17,-.08)
    for x,f in((440,60),(520,64),(692,66),(772,60)): niche(x,20,555,618,f,-.02)
    effigy(1350,641,96,-.02);effigy(1670,641,96,-.02);effigy(278,641,90,-.02)
    fallen(560,628,17,46,-.10);fallen(690,636,13,34,.16);fallen(872,622,16,40,.30)
    # the stair that goes on down
    d=arch(1790,40,540,641,1.2);surround(d,1790,40,540,641,12,.04);ins=d<=0
    B.put(ins,0,DARK,-.16);[B.put(ins&(yy>=641-j*13)&(yy<641-j*13+13)&(abs(xx-1790)<40-j*5),3-j*.3,DARK,.20-j*.045) for j in range(5,-1,-1)];[B.put(ins&(abs(yy-641+j*13)<1.2)&(abs(xx-1790)<40-j*5),6,DARK,.32-j*.06) for j in range(6)]
    for s in(-1,1): mourner(B,1790+s*66,641,86,TRIM,.02,9)
    skull(B,1790,484,7,.05);ossuary(1836,1896,440,8,17,-.08)
    # ---- the stone that holds
    footing(((150,60,316,344,0),(1300,50,310,344,'skulls'),(1500,50,310,344,'skulls'),(1720,60,290,344,0),(200,60,662,712,'skulls'),(860,60,650,712,'skulls'),(1300,60,662,712,'skulls'),(1600,60,662,712,'skulls')))
    # two broken pillars are the only way back up
    slab(920,1000,360,'pier',606);slab(1020,1100,420,'pier',632);slab(920,1000,480,'pier',606);slab(1020,1100,540,'pier',636)
    # the island of floor stands on the one vault that did not fall
    for x in(660,760): column(B,x,15,360,612,TRIM,9,(470,),-.02,5);capital(B,x,15,360,TRIM,.0);base(B,x,15,612,TRIM,-.02)
    corbels(24,436,360,23);corbels(1064,1896,360,23);corbels(624,796,360,21)
    drift(400,640,G,11);drift(850,1010,G,10)
    top=np.full(W,300.);drift(360,438,top,5);drift(622,796,top,6);drift(1062,1150,top,5);drift(1790,1870,np.full(W,240.),3)
    debris((400,470,640,10),(560,640,640,10),(800,870,640,8),(1000,1060,640,8),(300,430,300,8),(1064,1120,300,8),(630,680,300,5));cracks(12);cracks(8,380,630)
    for x,y,n in((438,320,40),(622,318,50),(800,320,60),(1062,322,46)): roots(F,x,y,3,n+30,WOOD,2.4,1.,-.06)
    D['snow']=[[440,640,0,610],[820,1080,0,600],[430,650,0,610]]
    D['shafts']+=[[450,20,610,20,-90,610,1.3],[820,20,1040,20,-110,590,1.3]]
    D['ropes']=[[1180,40,120,0],[330,40,90,0],[700,362,80,0],[1150,362,60,0],[1600,40,60,0]];D['cloths']=[[186,120,110,0],[1296,120,110,1],[1612,110,120,0],[1454,120,90,0]]
    crows((445,92,0),(645,70,0),(1090,96,0),(1500,122,0),(985,358,1),(1745,60,0))
    [lamp(x,y,r,e,q) for x,y,r,e,q in((530,300,260,.7,'sky'),(930,300,280,.7,'sky'),(530,560,230,.9,'sky'),(930,540,240,.9,'sky'),(105,250,140,.7,'fire'),(1700,230,200,.7,'fire'),(1790,600,130,.7,'sky'),(1350,600,170,.6,'fire'),(1670,600,150,.5,'fire'),(160,600,200,.7,'fire'),(720,560,170,.6,'sky'))]
    glow(530,560,120,.08);glow(930,540,120,.08);glow(1745,150,110,.03)
    near(('chain',240,150,260),('censer',1000,90,240),('rags',1500,0,90,80),('chain',2290,120,130),('rags',1960,0,70,60),('grille',330,760,8),('grille',1500,760,9),('chain',1760,560,260),('roots',900,0,4,90));finish()
# ================================================================ the way down
def names(x0,x1,y0,y1,gap=9,t=0.,worn=.12):
    """a tablet cut with the names of the dead, line under line"""
    B.put(box(x0-5,y0-5,x1+5,y1+5),8,TRIM,t+.02);B.put(box(x0-5,y0-5,x1+5,y0-3),11,TRIM,t+.10);B.put(box(x0,y0,x1,y1),5,TRIM,t-.10)
    y=y0+6
    while y<y1-5:
        x=x0+5+R.uniform(0,5)
        while x<x1-9:
            l=min(R.uniform(8,24),x1-5-x);z=box(x,y,x+l,y+4)
            if R.random()>worn: g=((np.floor(xx/1.)+np.floor(yy)*2+np.floor(xx/3.)*int(x))%4)<2.2;B.put(z&g,3,DARK,.02+t);B.put(box(x,y+4,x+l,y+5)&(np.floor(xx)%3>0),6,TRIM,t+.08)
            x+=l+R.uniform(4,7)
        y+=gap
def tallow(x0,x1,y,n,hi=30,P=None):
    """candles burnt down and lit again on the stubs of the last, for three hundred years"""
    P=P or B;u=(xx-x0)/(x1-x0);m=np.sin(np.clip(u,0,1)*np.pi)**.5*hi*.42*(.7+.3*np.sin(xx*.23)+.2*np.sin(xx*.71));P.put((u>0)&(u<1)&(yy>y-m)&(yy<y),10+np.sin(xx*.9)*1.2,BONE,-.16-np.clip((yy-y+m)*.004,0,.1))
    for k in range(n):
        x=x0+(x1-x0)*(k+.5)/n+R.uniform(-3,3);q=np.sin(np.clip((x-x0)/(x1-x0),0,1)*np.pi)**.5;h=hi*(.45+.6*R.random())*max(.35,q);w=R.uniform(1.6,2.8);P.put((abs(xx-x)<w)&(yy>y-h)&(yy<y),14+w-abs(xx-x),BONE,-.06);P.put((abs(xx-x-w*.6)<.8)&(yy>y-h)&(yy<y-h+R.uniform(5,14)),17,BONE,.04)
        if R.random()<.62: D['flames'].append([float(round(x)),float(round(y-h-1)),float(round(y-h+2))])
def the_long_fall():
    begin('The Long Fall','silence',417);wall(.35,1.7,.0)
    # ---- the shaft was a tower once, and every floor of it has a use the next has forgotten
    window(330,58,150,262,.55,.5,1.35,11,True,1.,-.28);window(520,44,150,262,None,.8,1.35,11,True,.8,-.28);niche(80,18,170,262,72,.0)
    for x in(196,436,606): shaft(x,9,70,300,.0,6,62)
    vault([196,436,606],64,30,-.01);band(B,20,620,300,((3,3),(5,1),(3,4)),TRIM,6)
    names(396,592,330,424);names(52,150,366,500,9,-.02);deep(90,40,540,618,-.02,1.1,True,8);deep(500,46,574,700,-.03,1.1,True,8);organ(250,470,9,8,-.03)
    band(B,20,620,520,((4,5),(3,2),(5,4)),TRIM,6)
    for x in(330,606): column(B,x,14,520,900,TRIM,8,(690,),-.05,5);capital(B,x,14,520,TRIM,-.03)
    ossuary(360,580,750,5,17,-.08);ossuary(30,300,712,6,17,-.10);niche(90,24,880,960,72,-.04);niche(180,24,880,960,72,-.04);niche(270,20,890,960,0,-.04);statue(420,896,74,None,-.12)
    band(B,20,620,984,((4,5),(3,2),(5,4)),TRIM,6,-.03);rose(470,1080,58,.62,.35);deep(80,38,1050,1098,-.04,1.1,False,8)
    for x in(300,606): column(B,x,14,984,1380,TRIM,8,(1180,),-.07,0);capital(B,x,14,984,TRIM,-.05)
    names(36,220,1190,1340,9,-.05,.2);names(440,580,1174,1262,9,-.05,.2);deep(120,54,1420,1560,-.05,1.05,True,8);effigy(500,1379,90,-.06);ossuary(340,600,1474,7,17,-.12);niche(255,20,1240,1330,72,-.06)
    band(B,20,620,1610,((4,5),(3,2),(5,4)),TRIM,6,-.05)
    for x in(120,540): deep(x,46,1670,1758,-.06,1.05,True,8)
    for x in(40,200,460,600): column(B,x,11,1622,1758,TRIM,7,(),-.08,0)
    for x,y,s_,tl in((300,1010,.8,.05),(130,770,.55,-.04)): dumb_bell(B,x,y,s_,y-190,-.02,tl)
    # one chain, from the top of the tower to the bottom, that used to carry the great bell
    chain(B,330,20,1700,6.,IRON);dumb_bell(B,330,1696,1.0,1690,-.10,.42) if False else None
    footing(((90,50,294,336,0),(500,60,456,496,'skulls'),(140,60,634,676,'skulls'),(480,70,914,956,'skulls'),(120,50,1114,1156,0),(470,70,1394,1436,'skulls')))
    slab(220,320,380,'chain',24);slab(160,280,540,'pier',620);slab(340,440,720,'pier',900);slab(480,580,820,'pier',900);slab(180,280,1000,'pier',1100);slab(320,420,1200,'pier',1380);slab(460,560,1280,'pier',1380)
    slab(120,220,1480,'chain',1160);slab(220,320,1560,'chain',1160);slab(400,500,1660,'pier',1760);slab(240,400,1760,'gap')
    corbels(20,176,340,21);corbels(364,620,500,21);corbels(20,276,680,21);corbels(324,620,960,21);corbels(20,236,1160,21);corbels(284,620,1440,21)
    top=lambda v:np.full(W,float(v));drift(100,176,top(280),6);drift(370,430,top(440),6);drift(30,120,top(620),6)
    debris((120,176,280,8),(364,420,440,9),(180,276,620,8),(326,400,900,9),(150,236,1100,8),(286,360,1380,9),(30,110,1760,9),(420,600,1760,9));cracks(20)
    for x,y,n in((172,340,40),(372,500,60),(268,680,60),(334,960,70),(226,1160,60),(296,1440,80)): roots(F,x,y,4,n,WOOD,2.6,1.,-.06)
    D['snow']=[[200,620,0,900]];D['ropes']=[[440,502,120,0],[60,342,90,0],[210,682,120,0],[590,962,140,0],[60,1162,110,0],[420,1442,120,0]];D['cloths']=[[196,120,120,0],[606,560,150,0],[300,1020,130,1]]
    D['drips']=[[190,344,620],[300,684,1380],[590,1444,1760]]
    crows((520,250,0),(470,440,1),(90,618,0))
    [lamp(x,y,r,e,q) for x,y,r,e,q in((420,220,300,.9,'sky'),(330,560,260,.7,'sky'),(200,820,240,.55,'sky'),(440,1080,240,.7,'sky'),(150,1300,230,.5,'sky'),(330,1560,240,.6,'sky'),(60,250,120,.8,'fire'),(80,1070,170,1.,'fire'),(520,1400,170,.9,'fire'),(560,1720,190,1.,'fire'),(90,1720,170,.8,'fire'),(500,700,170,.6,'sky'))]
    near(('chain',90,420,400),('chain',590,760,300),('censer',60,860,240),('chain',596,1190,260),('roots',20,1160,5,120),('chain',60,1640,300));finish()
def the_named_dead():
    begin('The Named Dead','silence',433);wall(.35,1.7,-.02)
    # ---- the gallery: every name in Valedorn
    for i,x in enumerate(range(150,1400,156)):
        if i in(2,6): niche(x,26,130,262,104,.0)
        elif i==4: statue(x,298,128,None,-.05)
        else: names(x-52,x+52,92,262,9,.0,.5 if i==0 else .1)
    for x in range(72,1480,156): shaft(x,10,70,300,.0,6,62)
    vault(list(range(72,1480,156)),66,26,-.02);band(B,20,1430,282,((3,3),(5,1),(3,4)),TRIM,6)
    deep(1610,64,150,298,-.03,1.1,True,10);deep(1820,44,180,298,-.03,1.1,True,8)
    for x in(1450,1736,1890): column(B,x,13,40,300,TRIM,8,(),-.04,0);capital(B,x,13,62,TRIM,-.02);base(B,x,13,300,TRIM,-.04)
    # ---- the chambers: beds of stone, three deep
    for i,x in enumerate(range(120,1900,178)):
        if i%3==1: deep(x,60,460,640,-.05,1.05,True,10)
        elif i%3==2:
            for y in(452,520,588):
                B.put(box(x-62,y-40,x+62,y+4),0,DARK,.02);B.put(box(x-66,y+4,x+66,y+10),10,TRIM,.04);u=(xx-x+52)/104;bh=np.interp(u,[0,.05,.14,.2,.45,.8,.95,1],[0,7,9,5,8,5,7,0]);B.put((u>0)&(u<1)&(yy>y+4-bh)&(yy<y+4),6+np.sin(xx*.8+yy*.3),CLOTH if (i+y)%4==0 else BONE,-.20)
            names(x-50,x+50,618,636,8,-.05)
        else: ossuary(x-64,x+64,424,4,17,-.10);names(x-58,x+58,506,626,9,-.04,.15)
    for x in range(31,1910,178): column(B,x,14,400,640,TRIM,8,(),-.06,0);capital(B,x,14,394,TRIM,-.04);base(B,x,14,640,TRIM,-.06)
    for x in range(31,1730,178): rib(x,394,x+89,364,2.4,4,-.06);rib(x+178,394,x+89,364,2.4,4,-.06)
    footing(((500,60,314,344,'skulls'),(1220,50,314,344,'skulls'),(900,40,314,344,0),(1700,60,314,344,'skulls'),(300,70,660,712,'skulls'),(700,70,660,712,'skulls'),(1500,70,660,712,'skulls'),(1760,60,660,712,0)))
    slab(1480,1580,60,'chain',40);slab(1680,1780,140,'chain',40);slab(1440,1540,220,'chain',40)
    slab(300,400,400,'chain',360);slab(160,260,480,'chain',360);slab(280,380,560,'pier',640)
    corbels(24,176,360,23);corbels(284,1896,360,23)
    debris((640,716,300,9),(904,960,300,8),(1060,1116,300,8),(1284,1340,300,8),(1090,1158,640,12),(1342,1410,640,12),(860,916,640,8),(1060,1100,640,6),(200,290,640,9));cracks(12);cracks(8,380,630)
    for x,y,n in((180,360,60),(282,360,50),(1540,40,50),(1670,40,50),(1000,360,60)): roots(F,x,y,4,n,WOOD,2.4,1.,-.06)
    D['snow']=[[1530,1660,40,300]];D['shafts']+=[[1540,40,1660,40,-50,280,1.0]];D['ropes']=[[620,40,70,0],[1180,40,80,0],[760,362,90,0],[1450,362,80,0]];D['cloths']=[[384,110,110,0],[852,110,110,1],[1164,110,120,0],[565,430,120,0],[1455,430,120,1]];D['drips']=[[980,362,640],[1240,362,560]]
    [lamp(x,y,r,e,q) for x,y,r,e,q in((1600,150,280,.8,'sky'),(1800,280,150,.9,'fire'),(1000,240,220,.5,'sky'),(500,240,220,.5,'sky'),(400,270,150,.8,'fire'),(90,250,150,.7,'fire'),(460,600,230,1.,'fire'),(90,600,170,.8,'fire'),(800,560,220,.5,'sky'),(1250,520,240,.6,'sky'),(1560,560,220,.5,'sky'),(1800,600,210,1.,'fire'))]
    glow(1600,150,120,.07);glow(460,600,90,.05)
    near(('chain',300,190,260),('censer',860,110,240),('arch',1250,300,130,150,-1) if False else ('chain',1240,150,240),('grille',600,760,9),('chain',1500,560,240),('roots',420,360,4,90),('grille',1700,760,8));finish()
def where_death_waits():
    begin('Where Death Waits','silence',449);wall(.35,1.8,-.02);cx,cy=330,146;q=np.hypot(xx-cx,yy-cy);an=np.arctan2(yy-cy,xx-cx)
    # ---- the last seal: a lock as tall as a house, and the thing is on the other side of it
    for a,b,z,m,t in((104,110,11,TRIM,.08),(88,104,7,TRIM,-.03),(84,88,10,TRIM,.06),(58,84,4,WALL,-.06),(54,58,10,GOLD,-.04),(26,54,5,IRON,.0),(23,26,10,GOLD,.0)): w=(q>=a)&(q<b);B.put(w,z-abs(q-(a+b)/2)*.12,m,t)
    B.put((q>88)&(q<104)&(abs((an/np.pi*18)%1-.5)>.45),3,TRIM,-.14);B.put((q>62)&(q<80)&(((an/np.pi*40)%1)<.55)&(abs(q-71)>2),2,DARK,.05)     # an inscription around the rim
    for j in range(12): a=j*np.pi/6;c,sn=np.cos(a),np.sin(a);seg(B,[(cx+c*(58 if j%3 else 52),cy+sn*(58 if j%3 else 52)),(cx+c*86,cy+sn*86)],2.6 if j%3==0 else 1.3,2.6 if j%3==0 else 1.3,GOLD if j%3==0 else IRON,9,-.02)
    for j,a in enumerate((-2.36,-.79,.79,2.36)):      # four hollows, one for each Horseman's fragment
        x,y=cx+np.cos(a)*40,cy+np.sin(a)*40;d=np.hypot(xx-x,yy-y);B.put(d<8,2,DARK,-.05);B.put((d>=8)&(d<10.5),10,GOLD,.04)
    B.put(q<23,3,DARK,-.08);B.put(np.hypot(xx-cx,yy-cy+5)<7,1,DARK,-.2);B.put((abs(xx-cx)<2.5+(yy-cy)*.32)&(yy>cy-2)&(yy<cy+15),1,DARK,-.2)
    for a in(.42,2.72,-.42,-2.72):    # chains across it, and where they are let into the wall
        x,y=cx+np.cos(a)*260,cy+np.sin(a)*190
        n=int(np.hypot(x-cx,y-cy)/7)
        for k in range(12,n): u=k/n;X,Y=cx+(x-cx)*u,cy+(y-cy)*u+np.sin((u-.3)*4.4)*5;p=(xx-X)*np.cos(a)+(yy-Y)*np.sin(a);v=-(xx-X)*np.sin(a)+(yy-Y)*np.cos(a);e=(p/5.2)**2+(v/(3.4 if k%2 else 1.4))**2;B.put((e<1)&((e>.35)|(k%2==0)),14,IRON,.08)
    for x in(82,578): window(x,34,110,232,None,.0,1.35,10,True,.9,-.24 if x<300 else .24)
    for x in(150,510): statue(x,278,128,None,-.05)
    for x in(28,200,460,612): shaft(x,10,66,278,.0,6,58)
    band(B,20,170,250,((3,3),(5,1),(3,4)),TRIM,5,-.02);band(B,490,620,250,((3,3),(5,1),(3,4)),TRIM,5,-.02)
    tallow(34,134,280,13,34);tallow(216,300,280,11,26);tallow(362,446,280,11,26);tallow(528,600,280,9,34)
    footing(((110,60,296,352,'skulls'),(330,80,296,352,'skulls'),(550,60,296,352,'skulls')));corbels(24,616,40,21);haunch(20,40,1,50,50);haunch(620,40,-1,50,50);cracks(6);debris((22,44,280,7),(590,612,280,5) if False else (440,470,280,4))
    D['snow']=[[40,140,40,280],[530,630,40,280]];D['cloths']=[[200,90,110,0],[460,90,110,1]];D['ropes']=[[260,40,50,0],[400,40,60,0]]
    [lamp(x,y,r,e,q_) for x,y,r,e,q_ in((330,150,230,1.,'sky'),(84,256,130,1.1,'fire'),(258,260,120,.9,'fire'),(404,260,120,.9,'fire'),(566,256,130,1.,'fire'))];glow(330,146,120,.06);[glow(x,262,60,.07) for x in(84,258,404,566)]
    near(('rags',0,0,84,70),('rags',580,0,60,84),('grille',30,336,5),('grille',520,336,6));finish()
# ================================================================ off the way down
def choir_of_the_unsung():
    begin('Choir of the Unsung','silence',461);wall(.35,1.8,.0)
    # ---- a tall narrow room built for sixty voices
    rose(250,150,80,.55,.55);window(556,42,80,150,.5,.4,1.35,10,True,.7,-.25)
    for x in(36,452,604): shaft(x,9,90,300 if x!=604 else 158,.0,6,80)
    rib(36,88,250,34,2.3,4,-.03);rib(452,88,250,34,2.3,4,-.03)
    band(B,20,460,300,((4,5),(3,2),(5,4)),TRIM,7)
    # the stalls: three ranks of folding seats, and in each a singer who never stood up again
    for row,y in enumerate((372,446)):
        for j in range(7):
            x=62+j*60+row*10
            if x>470: continue
            d=arch(x,19,y-34,y+22,1.3);B.put(d<=0,3,DARK,-.04);B.put((d>0)&(d<4.4)&(yy<y+22),12,WOOD,.03);B.put(box(x-22,y+2,x+22,y+6),15,WOOD,.06)
            if (j*5+row*3)%4!=1: mourner(B,x,y+20,40,CLOTH if (j+row)%3 else TRIM,-.10,8);B.put((abs(xx-x)<5)&(abs(yy-y+7)<1.6),16,RED,.0)
        band(B,20,470,y+22,((3,4),(6,1),(3,3)),WOOD,14,.0)
    organ(540,560,11,9,-.02)
    for x,y,s_,tl in((120,120,.7,.05),(392,150,.6,-.06),(330,250,.5,0)): dumb_bell(B,x,y,s_,24,-.02,tl)
    niche(556,24,300,420,96,.0);names(500,612,440,456,9,-.04) if False else None
    # ---- below: where the music was kept
    for x in(280,360,440): deep(x,30,560,658,-.05,1.1,True,8)
    for x in(236,320,400,486): column(B,x,10,520,660,TRIM,8,(),-.05,0);capital(B,x,10,516,TRIM,-.04)
    footing(((110,60,560,700,'skulls'),(320,70,668,712,'skulls'),(560,40,600,700,'skulls'),(550,50,176,214,0)))
    slab(220,280,600,'chain',480);corbels(464,620,220,21)
    drift(20,130,np.full(W,540.),6);drift(480,560,np.full(W,160.),5)
    for x,y,n in((466,222,70),(560,222,50),(205,560,60)): roots(F,x,y,4,n,WOOD,2.4,1.,-.06)
    # leaves of music, let fall
    for _ in range(26): x,y=R.uniform(230,500),R.uniform(648,658);a=R.uniform(-.4,.4);seg(F,[(x-4,y-a*4),(x+4,y+a*4)],1.3,1.3,BONE,14,-.02)
    debris((222,240,660,7),(486,518,660,10),(20,44,540,7));cracks(10)
    D['snow']=[[60,460,30,640]];D['ropes']=[[200,40,150,0],[300,40,110,0],[600,222,90,0]];D['cloths']=[[36,120,130,0],[452,120,130,1]];crows((250,68,0),(470,158,1),(120,118,0))
    [lamp(x,y,r,e,q) for x,y,r,e,q in((250,160,280,1.,'sky'),(556,130,150,.9,'fire'),(120,400,220,.7,'fire'),(360,430,240,.7,'sky'),(360,600,220,.7,'sky'),(60,510,140,.9,'fire'),(570,540,170,.6,'fire'))];glow(250,150,110,.05);glow(556,120,70,.05)
    near(('chain',130,300,300),('censer',560,380,260),('chain',640,640,300),('rags',0,0,70,70));finish()
def the_last_bed():
    begin('The Last Bed','silence',467);wall(.35,1.8,-.02)
    window(222,40,104,190,.45,.45,1.35,10,True,.8,-.24)
    for x in(28,140,304,424): shaft(x,9,74,300,-.01,6,58)
    vault([28,140,304,424],72,28,-.02)
    names(44,124,110,250);niche(364,26,130,230,84,.0);band(B,20,440,266,((3,3),(5,1),(3,4)),TRIM,6)
    # ---- the crypt behind the gate: one bed, cut wide enough for two
    deep(540,74,150,300,-.03,1.05,False,10);effigy(520,300,92,.02);effigy(566,294,84,-.05)
    for q in(-1,1): e=np.hypot(xx-543-q*8,yy-190);B.put((e<14)&(e>10.5),20,GOLD,.05)
    footing(((110,60,308,352,'skulls'),(330,60,308,352,'skulls'),(540,60,308,352,0)));slab(300,380,140,'chain',30) if False else None
    corbels(302,378,180,19);cracks(6);debris((22,44,300,7),(396,438,300,8));tallow(462,496,300,6,26);tallow(594,618,300,5,22)
    for x,y,n in((306,182,40),(372,182,46)): roots(F,x,y,3,n,WOOD,2.,1.,-.06)
    D['ropes']=[[250,40,50,0]];D['cloths']=[[140,96,100,0],[424,96,110,1]];D['drips']=[[90,40,300]]
    [lamp(x,y,r,e,q) for x,y,r,e,q in((222,150,220,1.,'sky'),(80,200,160,.6,'sky'),(364,200,140,.6,'fire'),(540,220,170,1.1,'fire'),(480,270,90,.8,'fire'))];glow(540,210,80,.08)
    near(('chain',60,170,220),('grille',420,336,5),('rags',600,0,60,70));finish()
# ================================================================ the door in the Belfry, open
def door():
    A=np.array(Image.open(k.ART+'door.png').convert('RGBA'));h,w=A.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(float);a=A[...,3]>0;c=w/2-.5;lum=A[...,:3].mean(2);ys=np.nonzero(a.any(1))[0];y0=ys[0]
    from cv2 import distanceTransform
    d=distanceTransform(np.pad(a,((1,0),(1,1))).astype(np.uint8),cv2.DIST_L2,5)[1:,1:-1];ins=d>9;C=np.array([[int(q[i:i+2],16) for i in(0,2,4)] for q in '05070f 0a0f1d 121b30 1d2b48 2f4569 4d6b92 86a9c9 cfe2ee'.split()]);s=np.exp(-((X-c)/(w*.17))**2)*np.clip((Y-y0)/(h*.9),0,1)
    t=np.clip(s*5.2+((Y-h)%9<1.6)*(Y>h*.62)*1.4*np.exp(-((X-c)/(w*.30))**2),0,7).round().astype(int);A[ins,:3]=C[t][ins]
    for q in(-1,1):       # its two leaves stand folded back against the jambs
        z=ins&(abs(X-c-q*(w*.5-15))<5);A[z,:3]=C[2];z2=ins&(abs(X-c-q*(w*.5-20.5))<1);A[z2,:3]=C[5]
    Image.fromarray(A).save(k.ART+'door_open.png')
    import os,shutil
    if os.path.exists(k.ART+'door_n.png'): shutil.copy(k.ART+'door_n.png',k.ART+'door_open_n.png')
    print('door')
# ================================================================ sky and spires
def beyond():
    O=k.ART;hexes=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.uint8)
    def sky(tones,seed,at,disc_r,clear):
        h,w=470,836;y=np.linspace(0,1,h)[:,None];x=np.linspace(0,1,w)[None,:];C=hexes(tones);n=len(C);v=smooth(h,w,64,10,seed)*.5+smooth(h,w,24,5,seed+1)*.34+smooth(h,w,9,2.6,seed+2)*.2
        dd=np.hypot((x-at[0])*w,(y-at[1])*h);s=np.exp(-(dd/170)**2);bank=np.clip(v-clear,0,2);u=.08+y*.34+s*.34+bank*.16;lit=np.clip(np.roll(v,5,0)-v,-.4,.4)*.5*(v>clear);t=np.clip((u+lit)*(n-1)+.5,0,n-2).astype(int)
        z=(dd<disc_r+3)&(v<clear+.45);t=np.where(z,n-2,t);z=(dd<disc_r)&(v<clear+.3);cr=smooth(h,w,7,6,seed+5)>.75;t=np.where(z,np.where(cr,n-2,n-1),t);C2=C[mode(t,3,1)];st=(np.random.default_rng(seed).random((h,w))<.0011)&(v<clear)&(dd>90)&(y<.6);C2[st]=C[-2];return C2
    save=lambda n,a:Image.fromarray(a).save(O+n+'.png')
    save('bg_silence_living',sky('090d1b 0f1629 17213a 21304f 304467 466085 6583a6 91adc6 b4c9d8 d9e4ea',81,(.46,.34),40,.25));save('bg_silence_dead',sky('5b4a72 7d5c80 a26f86 c4868b dc9f90 ecba9b f6d2ac fbe4c2 fff1da fffaf0',81,(.46,.52),30,.45))
    def spires(name,seed,tones,base,n,w,big):
        h=355;Y,X=np.mgrid[0:h,0:w].astype(np.float32);r=np.random.default_rng(seed);C=hexes(tones);out=np.zeros((h,w,4),np.uint8)
        def fill(m,c): out[m,:3]=C[c];out[m,3]=255
        def spire(x,top,b,foot):
            u=(Y-top)/(foot-top);dx=(X-x+w/2)%w-w/2;m=(u>0)&(u<.42)&(abs(dx)<b*(u/.42)**1.15*.8);fill(m,1);fill(m&(dx<-b*.1),2);m=(u>=.42)&(u<=1)&(abs(dx)<b*.86);fill(m,0);fill(m&(dx<-b*.35),1)
            fill((abs(dx)<1)&(Y>top-9)&(Y<top+2),1);fill((abs(dx)<3.5)&(abs(Y-top+5)<.8),1)
            for q in(-1,1): e=dx-q*b*.92;v=(Y-(top+(foot-top)*.34))/(foot-top);fill((v>0)&(v<.08)&(abs(e)<v*b*2.2),1);fill((v>=.08)&(Y<foot)&(abs(e)<b*.17),0)
            for q in range(3): yy_=top+(foot-top)*(.50+q*.15);fill((abs(dx)<b*.16)&(Y>yy_)&(Y<yy_+(foot-top)*.09),2 if r.random()<.3 else 1)
            for q in range(5): v=.08+q*.07;fill((abs(Y-top-(foot-top)*v)<1.2)&(abs(dx)<b*(v/.42)**1.15*.8+2),2)
        for i in range(n):
            x=(i+r.uniform(.1,.9))*w/n;t=base-r.uniform(50,130)*(1.25 if big else .85);spire(x,t,r.uniform(9,17)*(1.35 if big else .9),h)
            if r.random()<.6:        # a flying buttress between them
                x1=x+w/n*.55;u=(X-x)/(x1-x);yc=base+4-26*np.sin(np.clip(u,0,1)*np.pi*.5);fill((u>0)&(u<1)&(abs(Y-yc)<2.6),1)
        roof=base+18+12*np.abs(((X/(w/(n*1.5)))%1)-.5)*2;fill((Y>roof)&(out[...,3]==0),0);fill((abs(Y-roof)<1.4),3)
        Image.fromarray(out).save(O+name+'.png');Image.fromarray(np.dstack([np.full((h,w),128,np.uint8)]*2+[np.full((h,w),255,np.uint8),out[...,3]])).save(O+name+'_n.png')
    spires('van_silence_far',31,'24324d 30415f 45597a 8298b2',170,13,1200,False);spires('van_silence_mid',57,'0b101e 131b2e 22304b 6d84a2',215,8,1300,True);print('beyond')
ALL=[the_silent_nave,the_long_fall,the_named_dead,where_death_waits,choir_of_the_unsung,the_last_bed,door,beyond]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
