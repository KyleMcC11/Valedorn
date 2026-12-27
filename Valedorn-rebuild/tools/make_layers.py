"""Carves the scenery planes from height maps: arcades, crypt vaults, trees, spires and foreground shapes.
Usage: python3 make_layers.py <art folder>"""
import sys,numpy as np,cv2
from PIL import Image
OUT=sys.argv[1];R=np.random.default_rng(11)
def hexes(s): return np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.float32)
RAMP=dict(chapel=hexes('120b14 1e131d 2c1c27 3d2832 51363c 684a4a 82625a a08470'),
 sanctuary=hexes('0f0e13 1a191f 28262c 38353b 4b474b 615c5b 7a736c 978e80'),
 roots=hexes('0f0d0c 1a1613 28211b 382f25 4a3f30 5f523d 78694e 948463'),
 cathedral=hexes('10121a 1b1f2a 292e3b 3a404e 4e5563 666c77 82868b a3a39f'),
 front=hexes('050308 08060c 0c0911 120d17 1a131e 251b28'))
def noise(h,w,s,wrap=True):
    n=R.normal(size=(h,w)).astype(np.float32);n=np.tile(n,(3,3));n=cv2.GaussianBlur(n,(0,0),s)[h:2*h,w:2*w];return n/n.std()
def bricks(h,w,ch=15):
    """courses of stone: groove depth and a tone for each block"""
    g=np.zeros((h,w),np.float32);t=np.zeros((h,w),np.float32);y=0
    while y<h:
        x=0;q=min(ch,h-y)
        while x<w:
            l=int(R.integers(20,40));l=w-x if w-x-l<16 else l;t[y:y+q,x:x+l]=R.uniform(-.09,.09);g[y:y+q,x:x+1]=1;x+=l
        g[y:y+1]=1;y+=q
    return g,t
LEAF=dict(red=hexes('2a0b12 4a1219 6e1c22 93302c b54c3a'),moss=hexes('1a1a0e 2b2d15 41441f 5d5e2c 7c7a3c'))
def carve(name,h,m,ramp,tone=0,gain=1,k=.62,leaf=None,lc='red'):
    h=h.astype(np.float32);H,W=h.shape;s=cv2.GaussianBlur(np.pad(h,8,mode='edge'),(0,0),.7)[8:-8,8:-8]
    gx=cv2.Sobel(s,cv2.CV_32F,1,0)/8;gy=cv2.Sobel(s,cv2.CV_32F,0,1)/8
    n=np.dstack([-gx*1.1,-gy*1.1,np.ones_like(gx)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=n@np.array([-.5,-.55,.67],np.float32);hm=np.where(m,h,0);ao=(h-cv2.GaussianBlur(hm,(0,0),7)).clip(-6,3)
    t=.1+k*L*gain+ao*.022+tone+noise(H,W,5)*.028+R.normal(size=(H,W))*.018
    r=RAMP[ramp];b=np.array([[0,2],[3,1]])/4-.375;i=t*(len(r)-1)+np.tile(b,(H//2+1,W//2+1))[:H,:W]*.7
    rgb=r[np.clip(np.round(i),0,len(r)-1).astype(int)]
    e=m&~(cv2.erode(np.pad(m,1,mode='wrap').astype(np.uint8),np.ones((3,3),np.uint8))[1:-1,1:-1]>0);rgb[e]=r[0] if ramp!='front' else r[3]
    if leaf is not None and ramp!='front': p=LEAF[lc];rgb=np.where(leaf[...,None]>0,p[np.clip(leaf-1,0,4)],rgb)
    Image.fromarray(np.dstack([rgb,m*255]).astype(np.uint8)).save(f'{OUT}/{name}.png')
    Image.fromarray(np.dstack([(n*[1,-1,1]*.5+.5)*255,m*255]).astype(np.uint8)).save(f'{OUT}/{name}_n.png');print(name,W,H,round(float(m.mean()),2))
def shaft(h,m,cx,r,y0,y1,depth=0,wrap=True):
    W=h.shape[1]
    for x in range(int(cx-r),int(cx+r)+1):
        v=max(0,r*r-(x-cx)**2)**.5+depth;xx=x%W if wrap else x
        if 0<=xx<W: h[y0:y1,xx]=np.maximum(h[y0:y1,xx],v);m[y0:y1,xx]=True
def ring(h,m,cx,r,y,t,depth=0):
    for j in range(-t,t+1):
        if 0<=y+j<h.shape[0]: shaft(h,m,cx,r+(t*t-j*j)**.5*.9,y+j,y+j+1,depth+1)
def pier(h,m,cx,s,y0,y1,cap):
    for o,r,d in((-11*s,5*s,-1),(11*s,5*s,-1),(-5.5*s,6*s,2),(5.5*s,6*s,2),(0,6.5*s,5)): shaft(h,m,cx+o,max(1.6,r),y0,y1,d*s)
    for y,t,g in((cap,4,17),(cap+8,2,16),(cap-7,3,19),(y1-10,3,17),(y1-22,2,16),(cap+int((y1-cap)*.5),2,15)): ring(h,m,cx,g*s,y,max(1,round(t*s)),2*s)
def arcade(name,ramp,span,s,kind='point',H=360,mods=4,cap=170,trace=(),broken=(),light=0,stumps=False):
    W=span*mods;h=np.zeros((H,W),np.float32);m=np.zeros((H,W),bool);g,tn=bricks(H,W,max(8,int(15*s)));tone=np.zeros((H,W),np.float32)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for k in range(mods):
        c=k*span+span/2;half=span/2-15*s;rx=xx-c;hit=abs(rx)<=span/2
        if kind=='point': rad=half*1.35;off=rad-half;d=np.sqrt((abs(rx)+off)**2+np.minimum(0,yy-cap)**2)-rad
        else: d=np.sqrt(rx**2+(np.minimum(0,yy-cap)*1.25)**2)-half
        wall=hit&(d>0)&(yy<=cap+2)
        band=np.clip(d/(16*s),0,1);prof=5*s*abs(np.sin(band*np.pi*2.5))*(band<1)+np.where(band<1,(1-band)*-3*s+3*s,0)
        q=np.where(d<16*s,prof+1,2.4*s-g*1.6)
        # carved roundels in the spandrels
        for ox in(-span/2+30*s,span/2-30*s):
            z=np.sqrt((rx-ox)**2+(yy-(cap-half*1.12))**2);rr=11*s
            q=np.where((z<rr+3*s),np.where(z>rr-1.5*s,5*s,-3*s),q)
        h=np.where(wall,q,h);m|=wall;tone=np.where(wall&(d>=16*s),tn-.05,tone)
        cor=hit&(yy<14*s);h=np.where(cor,4*s+3*s*np.sin(yy/(14*s)*np.pi*2.2),h);m|=cor
        if k in trace:
            # a thin plate of stone fills the head of the arch, with lights and a rose cut through it
            ins=hit&(d<=1.5)&(yy>12*s);ty=cap-half*.72;rr=half*.33;bw=3.4*s
            rose=np.sqrt(rx**2+(yy-ty)**2);ang=np.arctan2(yy-ty,rx);petal=np.sqrt((rose-rr*.58)**2+(rose*(((ang/(np.pi/3)+.5)%1-.5)*np.pi/3))**2)-rr*.3
            hw=half/2-bw*.7;lan=np.full((H,W),99.,np.float32)
            for sx in(-1,1):
                lx=abs(rx-sx*half/2);rad2=hw*1.25;o2=rad2-hw;lan=np.minimum(lan,np.where(yy<cap+4*s,np.sqrt((lx+o2)**2+(yy-cap-4*s)**2)-rad2,lx-hw))
            hole=np.minimum(np.minimum(petal,rose-rr*.16),lan);side=np.maximum(np.minimum(abs(rose-rr)-0,99),0)
            eye=np.where((rose>rr+bw)&(yy<ty+rr)&(d<-bw*1.6)&(lan>bw),-(np.minimum.reduce([rose-rr-bw,-d-bw*1.6,lan-bw])),99);hole=np.minimum(hole,eye)
            pl=ins&(hole>0)&((yy<cap+4*s)|(lan>0));h=np.where(pl,1+2.6*s*np.minimum(1,hole/(1.6*s)),h);m|=pl
        if k in broken:
            # the crown has fallen
            jag=60*s+cv2.GaussianBlur(np.repeat(R.normal(size=(1,W//7+1)),7,1)[:, :W].astype(np.float32),(0,0),1.5)*24*s
            gone=hit&(abs(rx+span*.08)<span*.3+jag*.25*np.sin(yy*.13+k))&(yy<cap+4);h[gone]=0;m[gone]=False
    for k in range(mods):
        pier(h,m,k*span,s,int(14*s),H,cap)
    if stumps:   # only shattered piers are left standing, in heaps of their own stone
        lump=lambda st,a:np.interp(np.arange(W),np.arange(0,W+st,st),R.normal(size=len(np.arange(0,W+st,st)))*a)
        for k in range(mods):
            top=[70,205,128,238,96][k%5];x=(np.arange(W)-k*span+W/2)%W-W/2;near=(abs(x)<=span/2)[None,:]
            a=near&(yy<(top+lump(7,11))[None,:]);h[a]=0;m[a]=False
            a=near&(yy>(H-58-28*np.exp(-(x/55)**2)+lump(9,5))[None,:])&~m;h[a]=2+(noise(H,W,3)*1.5)[a];m|=a
    carve(name,h,m,ramp,tone+light)
def stroke(h,m,pts,r0,r1,wrap=True,dep=0):
    H,W=h.shape;n=len(pts)
    for i,(x,y) in enumerate(pts):
        r=r0+(r1-r0)*i/n;q=int(r)+1
        for dy in range(-q,q+1):
            for dx in range(-q,q+1):
                v=r*r-dx*dx-dy*dy
                if v>=0 and 0<=int(y+dy)<H:
                    X=int(x+dx)
                    if wrap: X%=W
                    elif not 0<=X<W: continue
                    z=v**.5+dep
                    if z>h[int(y+dy),X]: h[int(y+dy),X]=z
                    m[int(y+dy),X]=True
def limb(h,m,x,y,a,r,l,lv,curl=.05,taper=.45,grav=0,dep=0,fork=2):
    pts=[]
    for i in range(int(l)): a+=R.normal()*curl+grav;x+=np.cos(a);y+=np.sin(a);pts.append((x,y))
    stroke(h,m,pts,r,max(.7,r*taper),dep=dep)
    if lv:
        limb(h,m,*pts[-1],a+R.normal()*.25,max(.7,r*taper),l*R.uniform(.55,.75),lv-1,curl,taper,grav,dep,fork)
        for _ in range(fork):
            j=int(len(pts)*R.uniform(.45,.98));limb(h,m,*pts[j],a+R.choice([-1,1])*R.uniform(.35,.95),max(.7,r*R.uniform(.45,.65)),l*R.uniform(.5,.78),lv-1,curl,taper,grav,dep,fork)
def bark(h,m,a=1.2): H,W=h.shape;n=cv2.resize(R.normal(size=(H//9+1,W//2+1)).astype(np.float32),(W,H));return np.where(m,h+n*a,h)
def leaves(h,m,L,x,y,n,sx,sy=None):
    """a crown: many small leaf shapes, darker below and lighter above"""
    H,W=h.shape;sy=sy or sx*.5
    for _ in range(n):
        a,b=R.normal(),R.normal()
        if a*a+b*b>4: continue
        px,py=int(x+a*sx),int(y+b*sy);t=int(np.clip(3-b*1.1+R.normal()*.7,1,5))
        for dx,dy in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(1,1),(-1,1))[:R.integers(4,9)]:
            if 0<=py+dy<H: q=(px+dx)%W;L[py+dy,q]=max(1,t-(dy>0));m[py+dy,q]=True;h[py+dy,q]=max(h[py+dy,q],6)
def blank(H,W): return np.zeros((H,W),np.float32),np.zeros((H,W),bool)

# ---- architecture
arcade('lay_chapel_mid','chapel',300,1,trace=(2,),broken=(1,),cap=176)
arcade('lay_chapel_far','chapel',168,.55,mods=5,cap=150,trace=(0,2,4),broken=(3,))
arcade('lay_sanctuary_mid','sanctuary',280,1.05,'round',cap=168,broken=(2,))
arcade('lay_sanctuary_far','sanctuary',150,.55,'round',mods=5,cap=150)
arcade('lay_cathedral_mid','cathedral',320,1,cap=190,trace=(0,2))
arcade('lay_cathedral_far','cathedral',150,.5,mods=6,cap=140,trace=(0,1,3,4))
arcade('lay_ward_mid','roots',290,.95,cap=180,broken=(3,),trace=(1,))
arcade('lay_nave_mid','chapel',470,1.05,cap=196,mods=3,broken=(0,))
arcade('lay_ruin_mid','chapel',250,.95,cap=150,mods=5,broken=(0,1,2,3,4),stumps=True)
# ---- woodland
def wood(name,trees,W,crowns,n,sx,tone):
    h,m=blank(360,W);L=np.zeros((360,W),int)
    for x,r,a in trees:
        limb(h,m,x,372,-1.57+a,r,150,3,.03,.66,0)
        if r>12:
            for s in(-1,1): limb(h,m,x+s*r*.5,338,np.pi/2-s*1.15,r*.45,46,1,.05,.3)
    h=bark(h,m,1.4)
    for x,y,k in crowns: leaves(h,m,L,x,y,int(n*k),sx*k**.5,sx*.42*k**.5)
    carve(name,h,m,'roots',tone,leaf=L)
wood('lay_roots_mid',((130,19,.06),(560,25,-.05),(900,16,.1)),1100,((60,60,1),(150,26,1.3),(230,72,.8),(330,30,.6),(470,54,1.1),(560,20,1.6),(660,64,1.1),(760,34,.6),(850,70,.9),(930,28,1.3),(1030,60,.9)),420,44,.02)
wood('lay_roots_far',((60,8,.05),(200,6,-.08),(330,10,.04),(510,7,.1),(650,9,-.04),(800,6,.06)),900,tuple((x,int(R.integers(20,90)),R.uniform(.5,1.2)) for x in range(20,900,58)),260,34,.05)
# ---- a skyline of spires on broken ground
h,m=blank(300,1200);yy,xx=np.mgrid[0:300,0:1200];ground=238+14*np.sin(xx/1200*2*np.pi*3)+9*np.sin(xx/1200*2*np.pi*7+1)+np.convolve(R.normal(size=1212),np.ones(13)/13*3,'valid')[None,:]*3
m|=yy>ground;h=np.where(m,4+noise(300,1200,4)*1.6,h)
for x,w,H in((90,26,150),(128,14,98),(60,12,84),(360,18,120),(385,10,70),(610,34,196),(650,18,140),(572,16,122),(690,12,84),(930,22,138),(962,12,92),(1120,16,104)):
    top=250-H;a=(abs(xx-x)<w/2)&(yy>top)&(yy<262);g,_=bricks(300,1200,6);h=np.where(a,np.sqrt(np.maximum(0,(w/2)**2-(xx-x)**2))*.6+2-g*.6,h);m|=a
    cone=(yy<=top)&(yy>top-w*1.9)&(abs(xx-x)<(yy-(top-w*1.9))/3.8+.6);h=np.where(cone,3+(x-xx)*.25,h);m|=cone
    m[int(top-w*1.9)-7:int(top-w*1.9)+1,x]=True;m[int(top-w*1.9)-5,x-2:x+3]=True
    for yk in range(int(top)+9,246,20): h[yk:yk+8,x-1:x+2]=-5
carve('lay_spires',h,m,'cathedral',.0)
# ---- shapes that pass in front of the player
def chain(h,m,x,y0,y1,s=1):
    for y in range(y0,y1):
        k=(y//int(5*s))%2;w=int(3*s) if k else int(1*s);shaft(h,m,x,max(1,w),y,y+1)
h,m=blank(360,1400)      # columns and chains
def bigcol(x,s): 
    pier(h,m,x,s,0,360,64)
bigcol(180,1.6)
for x,l in((520,84),(548,52),(735,60),(1240,60),(1262,96)): chain(h,m,x,0,l,1.4)
yy,xx=np.mgrid[0:360,0:1400]
for x,y in((520,84),(1262,96)):   # censers
    a=((xx-x)/13.)**2+((yy-y-14)/15.)**2<1;h=np.where(a,9,h);m|=a;b=(abs(xx-x)<17)&(abs(yy-y-14)<2);m|=b;h=np.where(b,12,h)
a=(abs(xx-735)<20)&(yy>60)&(yy<114)&((xx-735)%8<2)|((abs(xx-735)<21)&((abs(yy-60)<3)|(abs(yy-114)<3)));m|=a;h=np.where(a,6,h)  # a cage
carve('fore_stone',h,m,'front',.1)
h,m=blank(360,1400);L=np.zeros((360,1400),int)      # branches above, thicket below
for x,a,r in((-10,.35,11),(330,.9,7),(700,2.7,10),(760,.5,7),(1150,2.4,9),(1390,2.9,8)): limb(h,m,x,-8,a,r,150,3,.05,.35,0)
for x in range(0,1400,7):
    l=int(R.integers(8,34) if R.random()>.25 else R.integers(30,56));limb(h,m,x,364,-1.57+R.normal()*.25,1.6,l,0,.03,.3)
for x in (40,120,360,430,640,720,900,1120,1200,1340): leaves(h,m,L,x,int(R.integers(0,40)),120,32,15)
for x in range(20,1400,170): limb(h,m,x,362,-1.1 if (x//170)%2 else -2.0,5,70,2,.09,.3)
carve('fore_wild',h,m,'front',.1)
h,m=blank(360,1400)      # an iron fence and rubble along the bottom
for x in range(0,1400,14):
    if (x//14)%23 in(5,6,14): continue
    t=316+(x*7%5);shaft(h,m,x,1.5,t,360);ring(h,m,x,2.6,t+3,2);m[t-6:t,x%1400]=True
for y in(328,346): m[y:y+3,:]|=(np.arange(1400)//14%23!=5)[None,:];h[y:y+3]=np.maximum(h[y:y+3],3)
for x,l in((90,120),(620,70),(655,150),(1100,100)): chain(h,m,x,0,l,1.4)
carve('fore_iron',h,m,'front',.1)
h,m=blank(360,1400)      # hanging roots
for x in range(10,1400,34):
    if R.random()>.3: limb(h,m,x,-6,1.57+R.normal()*.2,R.uniform(1.5,6),R.integers(30,130),1,.06,.2,0)
for x in range(0,1400,120): limb(h,m,x,366,-1.57+R.normal()*.4,4,R.integers(20,60),2,.08,.3)
carve('fore_roots',h,m,'front',.1)
