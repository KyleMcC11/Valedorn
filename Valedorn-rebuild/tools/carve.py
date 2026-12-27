"""The chisel used by make_layers.py and make_citadel.py. Carves the scenery planes from height maps: arcades, crypt vaults, trees, spires and foreground shapes.
Usage: python3 make_layers.py <art folder>"""
import sys,numpy as np,cv2
from PIL import Image
OUT=sys.argv[1];R=np.random.default_rng(11)
def hexes(s): return np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.float32)
RAMP=dict(chapel=hexes('1a1319 2c2028 43303a 5e444a 7d5d5c 9f7c70 c4a28a'),
 sanctuary=hexes('15151a 23232a 36353c 4e4b4e 6c6661 8f8674 b8aa8b'),
 roots=hexes('1a1c1a 292b26 3b3c32 52503f 6d6850 8d8562 b3a77c'),
 cathedral=hexes('171b29 252c3f 3a4459 556177 75828f 9ca7a8 c9ccbf'),
 front=hexes('070609 070609 0b090e 0f0c13 141019'))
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
LEAF=dict(red=hexes('3a0f18 5e1820 86262a ad3f35 cf6a4a'))
sys.path.insert(0,__file__.rsplit('/',1)[0] if '/' in __file__ else '.')
from flat import mode
def carve(name,h,m,ramp,tone=0,gain=1,k=.8,leaf=None,lc='red'):
    """light from the upper left, settled into a few flat tones with crisp edges"""
    h=h.astype(np.float32);H,W=h.shape;s=cv2.GaussianBlur(np.pad(h,8,mode='edge'),(0,0),.8)[8:-8,8:-8]
    gx=cv2.Sobel(s,cv2.CV_32F,1,0)/8;gy=cv2.Sobel(s,cv2.CV_32F,0,1)/8;n=np.dstack([-gx*1.1,-gy*1.1,np.ones_like(gx)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=n@np.array([-.62,-.5,.6],np.float32);t=.05+k*L*gain+np.round(tone*7)/7 if not np.isscalar(tone) else .05+k*L*gain+tone
    r=RAMP[ramp];i=np.clip(np.round(t*(len(r)-1)),0,len(r)-1).astype(int);i=np.where(m,i,0);i=mode(i,3,2,m)
    lit=m&~np.roll(m,1,0);i=np.where(lit,np.minimum(i+2,len(r)-1),i);rgb=r[i]
    if leaf is not None: leaf=mode(leaf,3,2,leaf>0)*(leaf>0)
    if leaf is not None and ramp!='front': p=LEAF[lc];rgb=np.where(leaf[...,None]>0,p[np.clip(leaf-1,0,4)],rgb)
    Image.fromarray(np.dstack([rgb,m*255]).astype(np.uint8)).save(f'{OUT}/{name}.png')
    Image.fromarray(np.dstack([(n*[1,-1,1]*.5+.5)*255,m*255]).astype(np.uint8)).save(f'{OUT}/{name}_n.png')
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
    """a crown: solid clumps with ragged edges, dark beneath and lit on top"""
    H,W=h.shape;sy=sy or sx*.5
    for _ in range(max(6,n//26)):
        cx,cy=x+R.normal()*sx*.75,y+R.normal()*sy*.8;r=R.uniform(6,13);tone=int(np.clip(2.4-(cy-y)/sy*.9+R.normal()*.5,1,4))
        for dy in range(int(-r),int(r)+1):
            for dx in range(int(-r*1.5),int(r*1.5)+1):
                d=(dx/1.5)**2+dy*dy+R.uniform(-1,1)*r*3.2
                if d<r*r and 0<=int(cy+dy)<H:
                    X=int(cx+dx)%W;Y=int(cy+dy);L[Y,X]=np.clip(tone+(1 if dy<-r*.35 else (-1 if dy>r*.4 else 0)),1,5);m[Y,X]=True;h[Y,X]=6
def blank(H,W): return np.zeros((H,W),np.float32),np.zeros((H,W),bool)

