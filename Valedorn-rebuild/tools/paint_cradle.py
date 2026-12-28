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
    for x0,x1,y in((360,440,360),(460,540,420),(1320,1400,260),(1300,1380,340),(1440,1600,100)): slab(x0,x1,y,'gap')
    for a,b,y in((360,440,360),(460,540,420),(1320,1400,260),(1300,1380,340),(1440,1600,100)):      # every ledge hangs by two threads
        for x in(a+8,b-8): thread(x,0 if y!=340 else 272,x,y)
    debris((330,356,280,8),(462,490,240,8),(760,798,240,8),(1000,1030,180,7),(860,898,500,9),(1402,1440,400,9),(960,990,440,6))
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
# ================================================================ the sky, and who is in it
def beyond():
    O=k.ART;hexes=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.uint8)
    def sky(name,tones,fig,ray,seed):
        h,w=470,836;Y,X=np.mgrid[0:h,0:w].astype(np.float32);C=hexes(tones);n=len(C);cx,cy=w*.56,h*.36;q=np.hypot(X-cx,Y-cy);an=np.arctan2(Y-cy,X-cx);r0=92
        v=smooth(h,w,70,12,seed)*.5+smooth(h,w,26,6,seed+1)*.32+smooth(h,w,9,3,seed+2)*.18;swirl=np.sin(an*3+q*.028+v*1.6)*.10;u=.10+np.exp(-((q-r0)/120)**2)*.50*(q>r0-4)+v*.09+swirl+Y/h*.10;t=np.clip(u*(n-1)+.5,0,n-2).astype(int);O_=C[mode(t,3,1)]
        st=(np.random.default_rng(seed).random((h,w))<.0010)&(q>200);O_[st]=C[-2]
        # her halo is the eclipse: a ring of fire, and a wheel of thin blades
        T=hexes(ray);O_[(q<r0+3)]=T[3];O_[(q<r0-1)]=T[2];O_[q<r0-5]=C[0]
        m=36;j=np.round(an/(2*np.pi/m));off=abs(an-j*2*np.pi/m)*q;l=np.where(j%3==0,172,np.where(j%3==1,140,126));z=(q>r0+7)&(q<l);wd=np.clip((l-q)/26,.5,1.7);O_[z&(off<wd)]=T[2];O_[z&(off<wd*.45)]=T[3];O_[(abs(q-r0-16)<1.1)]=T[1];O_[(abs(q-l)<2.2)&(off<2.2)]=T[3]
        # and she is bent over it as over a crib
        E=hexes(fig);hx_,hy=cx-6,cy+4;hood=((X-hx_)/45)**2+((Y-hy)/58)**2;sh=48+np.clip(Y-hy-34,0,999)*1.05+22*np.exp(-((Y-hy-70)/30)**2);body=(Y>hy+16)&(abs(X-hx_)<sh);fold=np.sin((X-hx_)*.10*(1-np.clip((Y-hy)/900,0,.5))+np.sin(Y*.018)*1.3)+smooth(h,w,30,8,seed+7)*.25
        a=(hood<1)|body;ti=np.clip(1.2+fold*.9+(X-hx_>0)*-.35,0,2).astype(int);O_[a]=E[ti][a];edge=a&~(cv2.erode(a.astype(np.uint8),np.ones((3,3),np.uint8))>0)&(Y<hy+170);O_[edge]=E[4]
        face=((X-hx_+4)/24)**2+((Y-hy-12)/36)**2;O_[face<1]=E[0];sk=((X-hx_+5)/15)**2+((Y-hy-8)/19)**2;O_[(sk<1)]=E[3];O_[(sk<1)&(X>hx_-1)]=E[2]
        for s in(-1,1): e=((X-hx_+5-s*6.4)/4.3)**2+((Y-hy-9)/5.4)**2;O_[e<1]=E[0]
        jaw=((X-hx_+5)/8.5)**2+((Y-hy-27)/10)**2;O_[(jaw<1)&(Y>hy+24)]=E[2];O_[(jaw<1)&(Y>hy+24)&(Y<hy+27)]=E[0];O_[(abs(X-hx_+5)<1.4)&(abs(Y-hy-17)<3)]=E[0]
        for s in(-1,1):           # tears, or thread
            z=(abs(X-hx_+5-s*6.4)<.8)&(Y>hy+13)&(Y<hy+110+s*22);O_[z]=T[1]
        # two long hands, held out beneath the world
        for s in(-1,1):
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
ALL=[where_two_stand,beyond]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
