"""The Starving Kingdom: its sky, windmills, farmsteads, earth and the things left standing in the fields.
The living see it withered. The dead remember it golden. python3 make_wheat.py <v0.9.1 folder> <art folder>"""
import sys
SRC=sys.argv[1];sys.argv=[sys.argv[0],sys.argv[2]]
from make_vistas import *
import make_vistas as V
from make_ground import ground
import make_ground
O=OUT+'/'
make_ground.O=O
EARTH='120e0b 2a2017 463522 66502f 8d713f b7965a e2c88c'
ground('wheat',EARTH,'0d0a09 191310',63);shelf('shelf_wheat','140d0a 2d1d14 4b3220 6d4a2d 94683d bf9156 e6c288',71)
RAMP['wood']=hexes('140e0b 281a12 40291a 5f3f27 835a37 ab7f50 dcb880')
# a post of rough timber with a brace
h,m=blank(120,46);yy,xx=yx(120,46);a=abs(xx-22.5);put(h,m,a<5,4-a*.5+np.sin(yy*.21+xx)*.5);put(h,m,(abs(abs(xx-22.5)-(30-yy)*.62)<2.6)&(yy<30)&(yy>2),4);put(h,m,(a<20)&(yy<4),6);put(h,m,(a<6.5)&(abs(yy-84)<2),7);carve_out('post_wheat',h,m,'wood',-.12*np.ones((120,46),np.float32))

# ---- the sky, from the painting
lands=np.array(Image.open(f'{SRC}/lands.png').convert('RGB')).astype(np.float32)
import cv2
p=lands[418+3:418+415,418+3:418+415];p=cv2.resize(p,(836,836),interpolation=cv2.INTER_CUBIC)[70:540]
def poster(a,tones,gamma=1.):
    q=a.astype(np.uint8);q=cv2.pyrMeanShiftFiltering(q,5,12,maxLevel=1);q=cv2.bilateralFilter(q,7,24,5);L=q.astype(np.float32)@np.array([.35,.5,.15],np.float32);lo,hi=np.percentile(L,[2,98.5]);u=np.clip((L-lo)/(hi-lo),0,1)**gamma;R=hexes(tones);t=mode((u*(len(R)-1)+.5).astype(int),3,1);return R[t]
save(O+'bg_wheat_living',poster(p,'2a2420 3a3129 4d4132 63533c 7b6848 95805a b09c74 cdbd96',1.05));save(O+'bg_wheat_dead',poster(p,'4a3428 6b4a2e 8e6533 b0813a cd9f48 e3bd62 f2d88a fdf0bd',.85))

# ---- far fields: ridges of wheat with windmills and broken farm walls on them
RAMP['husk']=hexes('2a231d 3a3026 4e4031 65543d 7f6b4c 9d8862 c4b086')
def fields(name,ramp,seed,base,amp,mills,barns=(),fences=True,H=360,W=1500,s=1.,foot=0):
    K.R=np.random.default_rng(seed);h,m=blank(H,W);yy,xx=yx(H,W);r=K.R;tone=np.zeros((H,W),np.float32)
    x=np.arange(W);top=base+amp*(np.sin(x*2*np.pi*2/W+seed)*.6+np.sin(x*2*np.pi*3/W+seed*2)*.4)
    def mill(cx,k,turn,gone):
        b=float(np.interp(cx,x,top))+10;a=dist(xx,cx,W);t=b-104*k;w=np.interp(yy,[t,b],[17*k,29*k]);z=(abs(a)<w)&(yy>t)&(yy<b)
        g,tn=bricks(H,W,max(6,int(9*k)));put(h,m,z,np.sqrt(np.maximum(0,w*w-a*a))*.32-g*.9+3);tone[z]=(tn*.8)[z]-.04
        z=(abs(a)<(yy-(t-26*k))*.86)&(yy>t-26*k)&(yy<=t+2);put(h,m,z,9-abs(a)*.12+np.sin(yy*1.2)*.8);tone[z]=-.12;put(h,m,(abs(a)<22*k)&(abs(yy-t-2)<2*k),11)
        d=(abs(a)<6*k)&(yy>b-26*k)&(yy<b);h[d]=1;tone[d]=-.6;d=(abs(a-4*k)<3.4*k)&(abs(yy-t-34*k)<5*k);h[d]=1;tone[d]=-.6
        hx,hy=cx-4*k,t-4*k
        for q in range(4):
            an=turn+q*np.pi/2;L=(74 if q!=gone else 34)*k;c,sn=np.cos(an),np.sin(an);pts=[(hx+c*i,hy+sn*i) for i in np.arange(0,L,1)];stroke(h,m,pts,2.2*k,1.3*k,dep=14)
            for i in np.arange(14*k,L-4*k,6*k):
                if r.random()<.2: continue
                l=13*k*(1 if r.random()>.2 else .5);stroke(h,m,[(hx+c*i-sn*j,hy+sn*i+c*j) for j in np.arange(0,l,1)],.9*k,.7*k,dep=13)
                if r.random()<.42: stroke(h,m,[(hx+c*(i+f)-sn*j,hy+sn*(i+f)+c*j) for j in np.arange(1,l,1) for f in np.arange(0,5*k,1)],1,1,dep=12)
            for j in(6.5*k,13*k): stroke(h,m,[(hx+c*i-sn*j,hy+sn*i+c*j) for i in np.arange(14*k,L-4*k,1)],.8*k,.7*k,dep=13)
        stroke(h,m,[(hx,hy)],5*k,5*k,dep=16)
    def barn(cx,k,seed2):
        b=float(np.interp(cx,x,top))+8;a=dist(xx,cx,W);w=52*k;t=b-40*k;g,tn=bricks(H,W,8);z=(abs(a)<w)&(yy>t)&(yy<b);jag=smooth(H,W,5,4,seed2)*9*k;z&=~((a>w*.2)&(yy<t+16*k+jag));put(h,m,z,4-g*1.4);tone[z]=tn[z]-.06
        gab=(yy<=t)&(abs(a+w*.5)<(yy-(t-40*k))*.72)&(yy>t-40*k);put(h,m,gab,4-g*1.4);tone[gab]=tn[gab]-.03
        for q in range(7): X=-w*.5+q*w*.24;stroke(h,m,[(cx+X+j*.75,t-38*k+j+q*2.4*k) for j in np.arange(0,(40-q*3)*k,1)],1.6*k,1.6*k,dep=8)
        for X in(-.62,-.2,.45): d=(abs(a-X*w)<6*k)&(yy>b-(27 if X<0 else 18)*k)&(yy<b-(9*k if X!=-.2 else 0));h[d]=0;tone[d]=-.6
    for q in mills: mill(*q)
    for i,q in enumerate(barns): barn(*q,seed+40+i)
    # the crop itself, in rolling furrows with a ragged edge of ears
    e=top+np.interp(x,np.arange(0,W,2),r.uniform(-4*s,3*s,len(np.arange(0,W,2))));z=yy>e[None,:];fur=np.sin((yy-top[None,:])*.32/s+np.sin(xx*.02)*2);put(h,m,z,3+fur*1.1);tone[z]=(-.02+fur*.05+smooth(H,W,3,7,seed+3)*.05-np.clip((yy-top[None,:])/170.,0,.32))[z]
    for _ in range(int(1500*s)):   # stalks and ears catch the light
        X=int(r.integers(0,W));Y=float(top[X])+r.exponential(34)*s;l=r.uniform(5,12)*s;lean=r.uniform(-.1,.5)
        if Y+2<H: stroke(h,m,[(X+lean*j,Y-j) for j in np.arange(0,l,1)],.7,.6,dep=6+r.uniform(0,4));stroke(h,m,[(X+lean*l+j*.4,Y-l-j) for j in range(int(4*s))],1.1,.6,dep=11)
    if fences:
        for cx in np.arange(40,W,150):
            for q in range(4):
                X=cx+q*22+r.uniform(-3,3)
                if r.random()<.25: continue
                Y=float(np.interp(X%W,x,top));lean=r.uniform(-.2,.2);stroke(h,m,[(X+lean*j,Y+6-j) for j in range(int(26*s))],2*s,1.6*s,dep=9)
                if q<3 and r.random()>.25:
                    for u in(10,19): stroke(h,m,[(X+j,Y+6-u*s+j*r.uniform(-.12,.12)) for j in range(22)],1.3*s,1.2*s,dep=8)
    carve_out(name,h,m,ramp,tone+.02)
fields('van_mills','husk',5,176,22,((210,.72,.5,2),(980,.52,.2,0),(1290,.44,.9,3)),((590,.62),),H=340,s=.7)
fields('van_farm','wood',9,300,8,((330,1.7,.62,1),),((930,1.7),),s=1.25,W=1400,H=520)

# ---- things in the fields. All of them are drawn facing right
def scare(h,m,y,x,t):
    stroke(h,m,[(26+np.sin(j*.05)*.8,86-j) for j in range(0,76)],2,1.8,False,2);stroke(h,m,[(4+j,31+j*.06) for j in range(44)],1.7,1.4,False,3)
    z=(abs(x-26)<8+(y-26)*.16)&(y>25)&(y<58+3*np.sin(x*1.3));put(h,m,z,6+np.sin(x*.9)*1.3);t[z]=-.14
    for s,x0 in((-1,14),(1,38)): z=(abs(x-x0)<7)&(y>26+abs(x-x0)*.1)&(y<46+5*np.sin(x*1.7+s));put(h,m,z,5+np.sin(x*1.1));t[z]=-.18
    q=((x-26)/7.)**2+((y-17)/8.)**2;put(h,m,q<1,9-q*3);t[q<1]=.06
    for X in(23,29): e=(abs(x-X)<1.6)&(abs(y-16)<1.8);h[e]=3;t[e]=-.8
    e=(abs(y-21.5-np.sin(x*2)*.7)<.8)&(abs(x-26)<4.4);t[e]=-.7
    put(h,m,(abs(y-10-abs(x-26)*.05)<1.6)&(abs(x-26)<14),12);z=(abs(x-26)<6-(10-y)*.3)&(y>1)&(y<10);put(h,m,z,11);t[z]=-.1
    for X in(3,5,8,44,47,49): stroke(h,m,[(X+(j*.25 if X>26 else -j*.25),31+j) for j in range(8)],.8,.6,False,4)
thing('scarecrow',88,54,'130d0a 2a1d13 47321f 6b4c2c 93703f c09c5e e8d09a',scare)
def stook(h,m,y,x,t):
    r=np.random.default_rng(3)
    for i in range(70): u=r.uniform(-1,1);b=24+u*19;stroke(h,m,[(b-u*13*np.sin(min(1,j/30.)*1.57)+u*(max(0,j-27))*.8,43-j) for j in range(int(r.uniform(34,42)))],1.1,.9,False,5-abs(u)*4+r.uniform(0,2))
    z=(abs(y-17)<2)&(abs(x-24)<8);put(h,m,z,10);t[z]=-.3
thing('stook',45,49,'1a120b 35240f 5a3f1a 846029 b08a3f d8b663 f6e3a0',stook)
def cart(h,m,y,x,t):
    z=(y>24)&(y<42)&(x>16+(y-24)*.3)&(x<88-(y-24)*.3);put(h,m,z,4+((y%6)<1)*-2.);t[z]=-.05
    for X in range(18,90,10): stroke(h,m,[(X+j*.12,42-j) for j in range(27)],1.5,1.3,False,6)
    stroke(h,m,[(86+j,40+j*.45) for j in range(36)],2,1.6,False,5);stroke(h,m,[(12+j,24) for j in range(80)],1.8,1.8,False,7)
    for cx,cy,r0 in((40,46,17),(106,62,0)):
        if not r0: continue
        d=np.sqrt((x-cx)**2+(y-cy)**2);put(h,m,abs(d-r0)<2.2,10)
        for a in np.arange(0,np.pi*2,np.pi/4): stroke(h,m,[(cx+np.cos(a)*j,cy+np.sin(a)*j) for j in range(r0)],1.2,1.2,False,8)
        put(h,m,d<4,13)
thing('cart',66,126,'130d0a 2a1c13 452e1d 64442a 8a6240 b48a5c dfc08e',cart)
def carcass(h,m,y,x,t):
    stroke(h,m,[(18+j,20-np.sin(j/70*3.1)*8) for j in range(74)],2.4,1.6,False,5)
    for i in range(9): X=30+i*6.2;l=26-abs(i-3)*1.8;stroke(h,m,[(X+np.sin(j/l*3)*6,16+j) for j in np.arange(0,l,1)],1.7,.9,False,5+i%2)
    q=((x-11)/9.)**2+((y-24)/6.)**2;put(h,m,q<1,8-q*3);put(h,m,(((x-3)/6.)**2+((y-27)/3.5)**2)<1,6);e=((x-12)**2+(y-23)**2)<4;h[e]=1;t[e]=-.7
    for s in(0,5): stroke(h,m,[(13+s+j*.6,19-j*.9+(j*j)*.06) for j in range(13)],1.7,.7,False,6)
    for X in(34,82): stroke(h,m,[(X+j,41+np.sin(j)) for j in range(14)],1.6,1.4,False,3)
    t[m&(t==0)]=.06
thing('carcass',44,102,'16120f 2f2820 4e4433 72654a 9a8a66 c2b48c e8ddb8',carcass)
def fence(h,m,y,x,t):
    for i,(X,l) in enumerate(((8,-.05),(44,.08),(80,-.12),(112,.05))): stroke(h,m,[(X+l*j,41-j) for j in range(34 if i!=2 else 24)],2.6,2.2,False,6)
    for a,b,u,v in((4,60,17,20),(60,116,23,14),(6,48,29,28),(50,84,30,38)): stroke(h,m,[(a+j,u+(v-u)*j/(b-a)) for j in range(b-a)],1.8,1.6,False,5)
thing('fence',42,120,'130d0a 291b12 44301f 64482d 8a6844 b48f63 dcc094',fence)
def table(h,m,y,x,t):   # where Famine sits down to nothing
    z=(y>14)&(y<20);put(h,m,z&(x>3)&(x<317),8);t[z]=.1;z=(y>=20)&(y<24)&(x>8)&(x<312);put(h,m,z,4)
    d=18*np.abs(np.sin(x*np.pi/64));z=(y>=18)&(y<24+d)&(x>10)&(x<310);put(h,m,z,6+np.sin(x*.5)*1.5);t[z]=.02
    for X in(24,120,200,296): put(h,m,(abs(x-X)<6-2.5*np.cos((y-24)*.25))&(y>23)&(y<58),7)
    r=np.random.default_rng(5)
    for X in range(20,310,26):
        k=r.integers(0,3)
        if k==0: put(h,m,(((x-X)/9.)**2+((y-12)/2.5)**2)<1,10)
        elif k==1: put(h,m,(abs(x-X)<1.3)&(y>4)&(y<15),10);put(h,m,(((x-X)/4.)**2+((y-4)/4.)**2)<1,10)
        else: q=((x-X)/5.)**2+((y-9)/5.)**2;put(h,m,q<1,12-q*3);e=(abs(abs(x-X)-2)<1.1)&(abs(y-9)<1.3);t[e]=-.8;h[e]=4
thing('longtable',58,320,'140f0e 2b2320 463a33 66574a 8a7763 b5a184 e6d6b4',table)
# wheat close to the eye, kept to the edge of the picture
def fore(name,seed):
    H,W=360,1700;r=np.random.default_rng(seed);h,m=blank(H,W);K.R=r
    for c in(60,560,900,1400):
        for _ in range(34):
            X=c+r.normal()*62;l=int(r.uniform(16,52)*np.exp(-((X-c)/90)**2));lean=r.uniform(-.1,.45);pts=[(X+lean*j*j/40,364-j) for j in range(l)]
            if l<6: continue
            stroke(h,m,pts,1.1,.8);x1,y1=pts[-1]
            for j in range(9): stroke(h,m,[(x1+j*.55*lean*2,y1-j)],2.2-abs(j-4)*.25,1,dep=1)
    carve_out(name,h,m,'front',.1*np.ones((H,W),np.float32))
fore('fore_wheat',8)
