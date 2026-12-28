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
ALL=[the_silent_nave,door,beyond]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
