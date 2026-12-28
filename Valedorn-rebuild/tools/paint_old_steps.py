"""Old Steps, painted whole: a bell tower whose spiral stair has half fallen. Nothing here is a repeated tile.
Two plates the size of the room (what stands behind you, and what you stand on) and the dusk outside.
python3 paint_old_steps.py <art folder>"""
import sys,numpy as np,cv2
from PIL import Image
from flat import mode,noise as smooth
O=sys.argv[1]+'/';W,H=640,1080;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);R=np.random.default_rng(17)
hx=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.float32)
RAMPS=[hx(s) for s in(
 '0a0a12 12131f 1c1f30 2a2f45 3d445d 5a6179 878b9b',      # 0 the far wall: cold slate
 '0c0b13 191826 2a283a 3f3b50 5a5467 7f7684 aca0a3',      # 1 mouldings and tracery
 '100c12 272129 443b42 6a5d5c 93836f c0ac87 f4e2b6',      # 2 what holds you: warm, worn limestone
 '08070c 0e0d14 15131c 1d1a25 28232e 352e39 463c44',      # 3 stone lost in the dark
 '16060c 34101a 5b1a24 8a2a2e b8463a dc7850 f7c08a',      # 4 old red glass
 '071019 0e2233 173a50 24596f 3c8092 6fb0b4 bfe2d6',      # 5 old blue glass
 '1a100a 3a2412 68441f 9a6d2e cc9b48 eecb7a fff2c4')]     # 6 gilding
class Plate:
    def __init__(s): s.h=np.zeros((H,W),np.float32);s.m=np.full((H,W),-1,int);s.t=np.zeros((H,W),np.float32)
    def put(s,a,h,mat,t=0.):
        a=a&(yy>=0);s.h[a]=np.broadcast_to(h,s.h.shape)[a];s.m[a]=np.broadcast_to(mat,s.m.shape)[a];s.t[a]=np.broadcast_to(t,s.t.shape)[a]
    def cut(s,a): s.m[a]=-1;s.h[a]=0;s.t[a]=0
    def save(s,name,light=None,solid=None):
        m=s.m>=0;g=cv2.GaussianBlur(np.where(m,s.h,-4),(0,0),.75);gx=cv2.Sobel(g,cv2.CV_32F,1,0)/8;gy=cv2.Sobel(g,cv2.CV_32F,0,1)/8;n=np.dstack([-gx*1.15,-gy*1.15,np.ones_like(gx)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
        t=.06+.78*(n@np.array([.5,-.58,.6],np.float32))+s.t+(light if light is not None else 0)
        i=np.clip(np.round(t*6),0,6).astype(int);i=mode(i,3,1,m);out=np.stack(RAMPS)[np.maximum(s.m,0),i]
        Image.fromarray(np.dstack([out,m*255]).astype(np.uint8)).save(O+name+'.png');Image.fromarray(np.dstack([(n*[1,-1,1]*.5+.5)*255,m*255]).astype(np.uint8)).save(O+name+'_n.png');return i
def courses(seed,lo=13,hi=21,wl=20,wh=44,big=1.):
    """old masonry: no two blocks alike, corners knocked off, some sunk and some proud of the wall"""
    r=np.random.default_rng(seed);h=np.zeros((H,W),np.float32);t=np.zeros((H,W),np.float32);y=0
    wob=smooth(H,W,9,9,seed)*.9;wb2=smooth(H,W,4,4,seed+1)*.7
    while y<H:
        q=int(r.integers(lo,hi)*big);x=-int(r.integers(0,30))
        while x<W:
            l=int(r.integers(wl,wh)*big);a=slice(max(0,y-2),min(H,y+q+2)),slice(max(0,x-2),min(W,x+l+2))
            X,Y=xx[a]+wob[a],yy[a]+wb2[a];d=np.minimum.reduce([X-x,x+l-X,Y-y,y+q-Y]);cor=np.minimum(X-x,x+l-X)+np.minimum(Y-y,y+q-Y);d=np.minimum(d,cor*.75-1.5);z=d>.2
            v=r.normal()*.045;sink=r.choice([0,0,0,0,-1.2,.9]);h[a]=np.where(z,1.2+np.minimum(d,2.2)*1.05+sink,h[a]);t[a]=np.where(z,v,t[a]);x+=l
        y+=q
    return h,t+np.where(h<.6,-.13,0)
def rubble(seed,cw,ch):
    """fitted stones of every size, for floors and broken edges"""
    r=np.random.default_rng(seed);pts=[];y=0;k=0
    while y<H+ch:
        x=(k%2)*cw/2
        while x<W+cw: pts.append((x+r.uniform(-.3,.3)*cw,y+r.uniform(-.24,.24)*ch,r.uniform(.85,1.2)));x+=cw*r.uniform(.8,1.25)
        y+=ch*r.uniform(.85,1.1);k+=1
    best=np.full((H,W),1e9,np.float32);sec=best.copy();idx=np.zeros((H,W),int);wx=xx+smooth(H,W,5,5,seed)*1.4;wy=yy+smooth(H,W,5,5,seed+3)*1.2
    for i,(px,py,s) in enumerate(pts):
        a=slice(max(0,int(py-ch*2.4)),max(0,int(py+ch*2.4))),slice(max(0,int(px-cw*2.4)),max(0,int(px+cw*2.4)))
        if best[a].size==0: continue
        u,v=abs(wx[a]-px)/cw,abs(wy[a]-py)/ch;d=(np.maximum(u,v)*.6+np.hypot(u,v)*.4)/s;b,c=best[a],sec[a];n=d<b;sec[a]=np.where(n,b,np.minimum(c,d));idx[a]=np.where(n,i,idx[a]);best[a]=np.where(n,d,b)
    return idx,(sec-best)*min(cw,ch)
def arch(cx,half,spring,foot,k=1.35):
    """how far outside a pointed opening each point lies"""
    rad=half*k;off=rad-half;a=abs(xx-cx);d=np.where(yy<spring,np.hypot(a+off,yy-spring)-rad,a-half);return np.maximum(d,yy-foot)
def seg(P,pts,r0,r1,mat,dep=0.,t=0.):
    n=len(pts)-1
    for i in range(n):
        (x0,y0),(x1,y1)=pts[i],pts[i+1];r=r0+(r1-r0)*i/max(1,n);q=int(r+3);a=slice(max(0,int(min(y0,y1)-q)),max(0,int(max(y0,y1)+q+1))),slice(max(0,int(min(x0,x1)-q)),max(0,int(max(x0,x1)+q+1)))
        if P.h[a].size==0: continue
        dx,dy=x1-x0,y1-y0;l=dx*dx+dy*dy+1e-6;u=np.clip(((xx[a]-x0)*dx+(yy[a]-y0)*dy)/l,0,1);d2=(xx[a]-x0-u*dx)**2+(yy[a]-y0-u*dy)**2;z=d2<=r*r;P.h[a]=np.where(z,dep+np.sqrt(np.maximum(0,r*r-d2)),P.h[a]);P.m[a]=np.where(z,mat,P.m[a]);P.t[a]=np.where(z,t,P.t[a])
def box(x0,y0,x1,y1): return (xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
def band(P,x0,x1,y,prof,mat=1,z0=6.,t=0.):
    """a run of moulding; prof is a list of (height in pixels, how far it stands out)"""
    for p,z in prof: P.put(box(x0-z*.7,y,x1+z*.7,y+p),z0+z,mat,t);y+=p
def column(P,cx,r,y0,y1,mat=1,z=4.,rings=(),t=0.):
    a=abs(xx-cx);P.put((a<r)&(yy>=y0)&(yy<y1),z+np.sqrt(np.maximum(0,r*r-(xx-cx)**2)),mat,t)
    for y in rings: P.put((a<r+2)&(abs(yy-y)<2),z+r+2-(abs(yy-y)),mat,t+.05);P.put((a<r+1)&(abs(yy-y-4)<1.2),z+r,mat,t)
stain=np.clip(smooth(H,W,3,34,91)*.5+smooth(H,W,14,50,92)*.6,-1.2,1.6)

# ================================================================ behind you
B=Plate();mh,mt=courses(5);B.put(xx>=0,mh,0,mt*1.1-.13-np.clip(stain,0,2)*.05)
# old lime plaster still clings in sheets, smooth and paler; where it broke away its edge casts a line of shadow
ps=smooth(H,W,40,30,140)+smooth(H,W,9,8,141)*.34+smooth(H,W,3,3,142)*.1-np.clip((yy-700)/500.,0,1)*.5;pl=ps>.42;B.put(pl,3.6+np.minimum((ps-.42)*14,2.2)+smooth(H,W,7,5,143)*.22,0,-.035+np.round(smooth(H,W,16,26,144)*2)*.028);B.put((ps>.33)&(ps<=.42),.4,0,-.24)
fr=pl&(abs(smooth(H,W,14,14,150))<.028)&(ps>.6);B.put(fr,2.2,0,-.16)
deepw=smooth(H,W,26,20,160)+smooth(H,W,6,5,161)*.3;B.t+=np.round(np.clip(deepw,-1.5,1.5)*2)*.02;hol=(deepw>1.75)&~pl;B.put(hol,0,3,-.05)
sm,sn=courses(8,9,14,14,30)
def window(cx,half,spring,foot,trace=True,ruin=0.,glass=0,k=1.35,lip=11):
    d=arch(cx,half,spring,foot,k);o=np.maximum(0,d)
    ang=np.arctan2(spring-yy,xx-cx);w=(d>0)&(d<lip+9)&(yy<foot+3);cutj=abs((np.where(yy<spring,ang/np.pi*(9+half//7),(yy-spring)/15.)%1)-.5)>.45
    B.put(w,np.where(cutj,2.5,6.5-abs(d-lip*.5-5)*.12),1,np.where(yy<spring,((np.floor(ang/np.pi*(9+half//7))*7.7)%1-.5)*.1,-.02)-.05)
    for a0,b0,z in((lip+7,lip+10,10.),(0,2.5,9.),(4,7,7.5)): B.put((d>=a0)&(d<b0)&(yy<foot+2),z-abs(d-(a0+b0)/2),1,.05)
    gone=smooth(H,W,6,6,int(cx+foot))*9+(ruin*60 if ruin else -999)-np.hypot(xx-cx-half*.35,(yy-spring+half*.35)*.9)
    if trace:
        bw=max(2.4,half*.062);ins=d<=0;L=half/2.;lan=np.full((H,W),99.,np.float32)
        for s in(-1,1): lan=np.minimum(lan,arch(cx+s*L,L-bw*.75,spring+half*.12,foot,1.3))
        cy=spring-half*.52;rr=half*.40;q=np.hypot(xx-cx,yy-cy);an=np.arctan2(yy-cy,xx-cx);pet=np.hypot(q-rr*.52,q*(((an/(np.pi/2)+.5)%1-.5)*np.pi/2)*.95)-rr*.36
        eye=np.maximum.reduce([-(lan-bw),-(q-rr-bw),d+bw]);hole=np.minimum.reduce([lan,np.where(q<rr,pet,99),eye]);bar=ins&(hole>0)
        z=bar&~(gone>0);B.cut(ins);B.put(z,3.+np.minimum(hole,bw*.7)*1.6,1,.0)
        for y in (range(int(spring+half*.5),int(foot),max(16,int(half*.5))) if not ruin and half>20 else ()): B.put(ins&(abs(yy-y)<1.1)&~bar,3,1,.02)
        if glass:
            pane=smooth(H,W,8,8,int(cx))+.25;c=(np.floor((xx-cx)/6.+yy/9.)+np.floor((xx-cx)/6.-yy/9.));g=ins&~bar&(pane>glass);lead=(abs(((xx-cx)/6.+yy/9.)%1-.5)>.44)|(abs(((xx-cx)/6.-yy/9.)%1-.5)>.44)
            B.put(g,2.,np.where((c%3)==0,5,4) if False else 4,.12);z=g&((c%3)==0);B.m[z]=5;z=g&((c%7)==1);B.m[z]=6;B.t[g]=-.10+((c*1.7)%1)[g]*.20;B.put(g&lead,2,3,.0)
    else: B.cut(d<=0)
    B.put(box(cx-half-lip-7,foot,cx+half+lip+7,foot+4),11,1,.12);B.put(box(cx-half-lip-4,foot+4,cx+half+lip+4,foot+9),7,1,-.03)
    return d
# vaulting ribs that spring from the shafts and are lost above
def rib(x0,y0,x1,y1,sag,r=3.4,t=-.02):
    p=[(x0+(x1-x0)*u,y0+(y1-y0)*(1-(1-u)**sag)) for u in np.linspace(0,1,26)];seg(B,p,r+1.6,r+1.6,1,3,t-.12);seg(B,p,r*.6,r*.6,1,6.5,t+.04)
window(290,112,150,258,True,1.15);window(530,60,130,258,True,0.,.9)
band(B,140,640,270,((3,4),(3,7),(3,5),(4,2)));frz=box(140,283,640,297);B.put(frz,4.+1.8*np.cos(((xx%18)-9)*.5)*((yy>285)&(yy<295)),1,-.08)
# the turning wall behind the stair: narrow lights, one to each landing
SLITS=[(200,356,404),(345,416,464),(200,596,644),(345,656,704),(200,836,884)]
for cx,a,b in SLITS:
    d=arch(cx,11,a+16,b,1.5);B.put((d>0)&(d<9)&(yy<b+2),7-abs(d-4.5)*.6,1,.0);B.put((d>9)&(d<11)&(yy<b),4,0,-.12);B.cut(d<=0);B.put(box(cx-23,b,cx+23,b+4),10,1,.1);B.put(box(cx-20,b+4,cx+20,b+8),6,1,-.04);B.put((d<=0)&(abs(xx-cx)<.8),4,1,0)
    for s in(-1,1): column(B,cx+s*17,2.4,a+12,b,1,5,(a+14,),-.02)
for y in(516,756,980): band(B,140,400,y,((2,2),(3,5),(3,2)),t=-.05)
# half of the stair is still there, climbing away round the back of the pillar
def flight(y0):
    n=11
    for i in range(n):
        a0,a1=np.pi*(1-i/n),np.pi*(1-(i+1)/n);y=y0+60*(i+.5)/n;x0,x1=270+np.cos(a0)*104,270+np.cos(a1)*104;deep=np.sin((a0+a1)/2);lift=deep*13
        xa,xb=min(x0,x1),max(x0,x1);top=y-lift+2
        sof=top+11+15*np.clip(1-abs((xx-270)/104.),0,1)**.6;z=(xx>=xa-1)&(xx<xb+1)&(yy>=top)&(yy<sof);B.put(z,6.+(yy<top+4)*3-(yy>top+8)*1.6,1,-.06-.05*deep+(yy<top+2)*.2-(yy>top+8)*.09);B.put((abs(xx-xb)<1.)&(yy>=top)&(yy<top+8),4,1,-.24)
for k in range(6): flight(300+120*k)
# broken stubs in the wall where the front half tore away
for k in range(5):
    for j in range(4):
        x=154+j*7;y=372+120*k+j*3.4;B.put(box(x-4,y,x+5,y+7),7+j,1,-.08)
# ---- the chamber on the right: a rose of red and blue glass
cx,cy,r0=531,454,63;q=np.hypot(xx-cx,yy-cy);an=np.arctan2(yy-cy,xx-cx)
for a0,b0,z,t in((r0+13,r0+16,9,.08),(r0+2,r0+13,5.5,-.03),(r0-2,r0+2,10,.1)): B.put((q>=a0)&(q<b0),z-abs(q-(a0+b0)/2)*.3,1,t)
B.put((q>r0+2)&(q<r0+13)&(abs((an/np.pi*13)%1-.5)>.45),3,1,-.12);n=12;sec=(an/(2*np.pi/n)+.5)%1-.5;off=abs(sec)*2*np.pi/n*q
p1=np.hypot(q-r0*.73,off)-r0*.185;p2=np.hypot(q-r0*.37,abs((an/(2*np.pi/6))%1-.5)*2*np.pi/6*q)-r0*.15;hole=np.minimum.reduce([p1,p2,q-r0*.13,np.hypot(q-r0*.93,abs((an/(2*np.pi/n))%1-.5)*2*np.pi/n*q)-r0*.05]);ins=q<r0-2
B.put(ins,4+np.minimum(np.maximum(hole,0),3)*1.6,1,.02);g=ins&(hole<=0);lost=smooth(H,W,9,9,77)+.02*(xx-cx)+.012*(cy-yy);c=np.floor(an/(2*np.pi/n)+.5)
B.put(g,2,np.where((c%2)==0,4,5),-.13+np.clip(-hole,0,6)*.022+((an*7.3+q*.11)%1>.62)*.12);z=g&(p2<=0);B.m[z]=4;B.t[z]+=.10;z=g&(q<r0*.13);B.m[z]=6;B.t[z]=.12;B.put(g&(abs(hole+3)<.6)&(p1<=0),2,3,.1);B.cut(g&(lost>.75))
band(B,404,640,540,((3,4),(3,7),(4,3)))
for k in range(8):       # a blind arcade under it, each bay with a carved mourner worn nearly smooth
    x=424+k*29.;d=arch(x,10,572,640,1.35);B.put((d>-1.6)&(d<2.6)&(yy<641),8-abs(d-.5),1,.02);z=d<-1.6;B.put(z,1.,3,.04)
    if k in(1,2,4,6): B.put(((abs(xx-x)<3.2+np.clip(yy-592,0,60)*.09)&(yy>590)&(yy<640)),4+np.sin(xx*1.3)*.6,0,-.02);B.put(np.hypot(xx-x,yy-585)<4.2,6,0,.0)
    column(B,x+14.5,2.,572,640,1,6,(574,),0)
band(B,404,640,641,((3,6),(16,3)))
# ---- the foot of the tower: old tombs, an altar of skulls, cold air
for x,wd in((192,34),):
    d=arch(x,wd,948,1016,1.2);B.put((d>0)&(d<9),8-abs(d-4)*.7,1,-.03);B.put(d<=0,0,3,-.03)
    for r in range(3):
        y=962+r*20;B.put((d<=-2)&(abs(yy-y-9)<1.8),6,1,-.02)
        for j in range(6):
            sx=x-26+j*10.4+R.uniform(-1.5,1.5);sy=y+2+R.uniform(-1,1);q=((xx-sx)/4.4)**2+((yy-sy)/4.6)**2;B.put((q<1)&(d<-1),5-q*3,0,.12)
            for e in(-1.7,1.7): B.put((np.hypot(xx-sx-e,yy-sy-.4)<1.25),2,3,-.1)
            B.put((abs(xx-sx)<2.6)&(abs(yy-sy-4.5)<1.3),4,0,.02)
for x in(350,):
    d=arch(x,24,966,1018,1.3);B.put((d>0)&(d<7),7-abs(d-3.5)*.7,1,-.04);B.put(d<=0,0,3,-.05)
    B.put(((abs(xx-x)<7+np.clip(yy-985,0,40)*.2)&(yy>978)&(yy<1018)),5+np.sin(xx*.9+yy*.05)*1.2,0,-.02);B.put(np.hypot(xx-x,yy-972)<6,8,0,.02);B.put(np.hypot(xx-x,yy-971)<3.4,5,3,.05)
for k in range(5):       # the low passage: ribs on short columns
    x=428+k*48;d=arch(x+24,20,970,1020,1.05);B.put((d>-1)&(d<5)&(yy>935),7-abs(d-2)*.8,1,-.05);B.put((d<=-1)&(yy>935),.5,3,.02);column(B,x,4,966,1020,1,6,(968,1010),-.04)
# great shafts running the whole height tie it all together
for x,r,top in((151,6,0),(396,7,290),(414,4,290),(624,6,0),(436,5,0)):
    column(B,x,r,top,1020,1,6,[y for y in range(top+58,1020,120)],-.05)
for x in(151,436,624): B.put((abs(xx-x)<9+np.clip(1020-yy,0,30)*0)&(yy>996)&(yy<1020),14,1,-.05)
for a,b in(((151,150),(206,34)),((436,150),(372,34)),((436,150),(486,44)),((624,150),(578,44))): rib(*a,*b,2.2)
rib(440,560,486,372,2.4);rib(624,560,580,372,2.4)
# age: cracks, and stones that have dropped out
for _ in range(16):
    x,y=R.uniform(150,630),R.uniform(300,1000);a=R.uniform(.9,2.2);p=[(x,y)]
    for _ in range(int(R.integers(9,26))): a+=R.normal()*.42;x+=np.cos(a)*3;y+=np.sin(a)*3;p.append((x,y))
    keep=[(int(np.clip(u,0,W-1)),int(np.clip(v,0,H-1))) for u,v in p];z=[q for q in keep if B.m[q[1],q[0]]==0]
    if len(z)>3: seg(B,z,.7,.5,3,-1.5,-.12)
# light: the dusk comes in from the right and above, and dies on the way down
L=np.zeros((H,W),np.float32);gl=lambda x,y,r,k:k*np.exp(-(((xx-x)/r)**2+((yy-y)/(r*1.1))**2))
L+=.13*np.clip(1-yy/520.,0,1)-.09*np.clip((yy-560)/420.,0,1);L+=gl(290,190,170,.10)+gl(531,470,120,.13)+gl(530,170,110,.08)
for cx,a,b in SLITS: L+=gl(cx,(a+b)/2,46,.12)
L-=.10*np.exp(-((xx-140)/34.)**2)+.055*np.exp(-((xx-270)/60.)**2)*(yy>300);L+=gl(530,1000,90,.09)+gl(192,1000,60,.05)
Bi=B.save('room_old_steps_back',L)

# ================================================================ what you stand on
ROWS=[l.strip() for l in open(O+'../data/rooms.txt').read().split('@ Old Steps')[1].split('\n')[1:55]]
G=np.array([[c=='#' for c in r] for r in ROWS]);S=np.kron(G,np.ones((20,20),bool));F=Plate()
pad=np.pad(S,40,mode='edge');dist=cv2.distanceTransform(pad.astype(np.uint8),cv2.DIST_L2,5)[40:-40,40:-40]
up=np.zeros((H,W),np.float32);run=np.zeros(W)      # how far beneath a floor
for y in range(H): run=np.where(S[y],run+1,0);up[y]=run
up=np.where(np.cumsum(~S,0)>0,up,99)
idx,gap=rubble(31,25,15);n=idx.max()+1;cnt=np.maximum(1,np.bincount(idx[S],minlength=n));md=np.bincount(idx[S],dist[S],minlength=n)/cnt;mu=np.bincount(idx[S],up[S],minlength=n)/cnt
rv=np.random.default_rng(4).random(n);tv=np.random.default_rng(6).normal(size=n)*.05
face=S&((md<13)|((md<27)&(rv<.62))|((md<44)&(rv<.22)))[idx]
bh,bt=courses(12,17,26,30,62,1.2);F.put(S,bh*.6,3,bt*.8-.06-np.clip(dist-30,0,60)*.0022)
# inside the thick of the wall, half seen: buried arches and a row of the walled-up dead
for x,y0 in((62,300),(62,520),(62,740),(530,770)):
    d=arch(x,30 if x<100 else 46,y0,y0+96,1.3);z=S&(d>0)&(d<8)&(dist>34);F.put(z,5-abs(d-4)*.6,3,.05);F.put(S&(d<=0)&(dist>34),0,3,-.12)
    F.put(S&(d<-4)&(dist>38)&(abs(xx-x)<8+np.clip(yy-y0-14,0,80)*.1)&(yy>y0+8),3+np.sin(xx*.8)*1.1,3,.0);F.put(S&(np.hypot(xx-x,yy-y0)<8)&(dist>38),5,3,.03)
edge=np.minimum(gap,3.2);F.put(face,1.5+edge*1.35,2,(tv[idx]-.10-np.clip(dist-6,0,40)*.0075+np.where(gap<1.,-.16,0)))
# worn floors: broad slabs, the top edge polished by feet
fi,fg=rubble(44,34,13);z=S&(up<=15)&(up>0)&(yy>40);z&=~((up>10)&(np.random.default_rng(3).random(fi.max()+1)<.42)[fi])
F.put(z,4+np.minimum(fg,2.6)*1.3,2,(np.random.default_rng(8).normal(size=fi.max()+1)*.05)[fi]+.03-np.clip(up-5,0,20)*.012+np.where(fg<.9,-.17,0)+np.where(up<=2,.20,0))
rim=np.zeros((H,W),bool);lips=(~S)&(np.roll(S,-1,0)|np.roll(S,-2,0))&(yy<H-3)&(yy>45);wear=np.random.default_rng(12).random(fi.max()+1)
z=lips&((wear[np.roll(fi,-3,0)]>.35)|np.roll(S,-1,0));F.put(z,6,2,.24)
# ragged undersides and torn ends
for x in range(0,W,1):
    ys=np.nonzero(S[:-1,x]&~S[1:,x])[0]
    for y in ys:
        if y<30: continue
        e=int(max(0,3+3.4*np.sin(x*.23+y)+2.6*np.sin(x*.61)));F.m[y+1:y+1+e,x]=2;F.h[y+1:y+1+e,x]=3-np.arange(e)*.5;F.t[y+1:y+1+e,x]=-.24
# ---- the pillar the stair winds round, cut like rope
def pillar(cx,r,y0,y1):
    e=y0+9*np.sin(xx*.5)+smooth(H,W,4,4,61)*7;a=(xx-cx)/r;z=(abs(a)<1)&(yy>e)&(yy<y1);u=np.arcsin(np.clip(a,-1,1));F.put(z,8+np.sqrt(np.maximum(0,1-a*a))*r+1.9*np.cos(u*5.2+yy*.105),2,-.09+.05*np.cos(u*5.2+yy*.105)-.10*np.clip(-a,0,1)-np.clip(stain,0,2)*.05+np.where(yy<e+3,.12,0))
    for k in range(12): y=300+60*k+30;F.put((abs(xx-cx)<r+2.5)&(abs(yy-y)<3),10+r-abs(yy-y)*.8,2,-.08);F.put((abs(xx-cx)<r+1.5)&(abs(yy-y-5)<1.4),8+r,2,-.16)
def landing(way,y,part):
    """way -1: to the left of the pillar. A slab on a carved bracket that grows out of the shaft"""
    x0,x1=(160,260) if way<0 else (280,380);inn=x1 if way<0 else x0;u=np.clip((inn-xx)*(-way)*-1/100. if False else (abs(xx-inn))/100.,0,1);on=(xx>=x0-(14 if way>0 else 0))&(xx<x1+(14 if way<0 else 0))&((xx-inn)*way>-14);side=np.where((xx-inn)*way<0,0,u)
    r=np.random.default_rng(y);jag=np.interp(yy[:,0],np.arange(y-10,y+80,4),np.cumsum(r.normal(size=23))*1.1+r.uniform(-1,1,23));out=100-np.clip(yy-y-3,0,40)*.55-np.abs(jag)[:,None]*(yy>y+3)
    # the bracket: a quarter arch with a hollow in it and a leaf where it meets the shaft
    dep=16+58*(1-np.sqrt(np.clip(1-(1-side)**2,0,1)))**.9;b=on&(side*100<out-3)&(yy>=y+12)&(yy<y+dep);F.put(b,10-side*3,2,-.20-np.clip(yy-y-20,0,60)*.0016);rimb=b&(yy>y+dep-6);F.put(rimb,15-abs(yy-y-dep+3)*1.1,2,-.07)
    hx0=inn+way*22;hole=np.hypot(xx-hx0,(yy-y-27)*1.05)-8.5;tre=np.minimum.reduce([np.hypot(xx-hx0-way*3.4,yy-y-24)-4.2,np.hypot(xx-hx0+way*3,yy-y-24)-4.2,np.hypot(xx-hx0,yy-y-30)-4.2]);F.put(b&(hole<0),14-abs(hole+1.5),2,-.10);z=(tre<0)&b;F.put(z,2,3,-.05)
    for j in range(3): F.put(on&(np.hypot(xx-inn-way*(3+j*4.5),(yy-y-50+j*9)*.8)<5.5-j),16-j,2,-.09+.02*j)
    # corbel table
    for j in range(8): X=x0+7+j*12.4;F.put(on&(abs(X-xx)<3.6)&(yy>=y+12)&(yy<y+19-abs(X-xx)*.5)&(abs(X-inn)<out-6),14,2,-.05)
    if part==0: return
    s=on&(side*100<out)&(yy>=y-2)&(yy<y+13);F.put(s,12+np.minimum(np.roll(fg,int(y),1),2.6)*1.3-np.where(yy>y+9,1.5,0),2,.02+(np.random.default_rng(y).normal(size=fi.max()+1)*.05)[np.roll(fi,int(y),1)]-np.clip(yy-y-4,0,20)*.014+np.where(np.roll(fg,int(y),1)<.9,-.18,0)+np.where(yy<y+1,.22,0))
    F.put(on&(side*100<out-1)&(yy>=y+9)&(yy<y+12),17,2,-.02)
    chip=s&(yy<y)&(np.random.default_rng(y+1).random(fi.max()+1)<.35)[np.roll(fi,int(y),1)];F.cut(chip)
for p in(0,1):
    for k in range(6): landing(-1,300+120*k,p);landing(1,360+120*k,p)
    if p==0: pillar(270,17,206,1000);band(F,252,288,984,((4,2),(5,6),(4,3),(8,8),(16,11)),2,16,-.07)
# brackets under the balcony and in the corners of the galleries
def haunch(x,y,way,w,h):
    u=(xx-x)*way/w;z=(u>=0)&(u<1)&(yy>=y)&(yy<y+h*(1-np.sqrt(np.clip(1-(1-u)**2,0,1))))&~S;F.put(z,6-u*2,2,-.22);F.put(z&(yy>y+h*(1-np.sqrt(np.clip(1-(1-u)**2,0,1)))-5),10,2,-.10)
haunch(620,360,-1,60,64);haunch(140,40,1,64,70);haunch(400,940,1,44,40);haunch(620,40,-1,50,58)
z=(~S)&box(441,360,620,366);F.put(z,9,2,-.13)
for j in range(9): X=452+j*19;F.put((abs(xx-X)<5)&(yy>=360)&(yy<376-abs(xx-X)*.8)&~S,12-abs(xx-X)*.5,2,-.11)
# fallen stone in the corners
for x0,x1,y,k in((142,176,1020,26),(300,398,1020,20),(560,618,660,18),(446,470,300,8)):
    for _ in range(k):
        x=R.uniform(x0,x1);s=R.uniform(2.2,6.);q=np.hypot((xx-x)/1.3,yy-(y-s*.55))+smooth(H,W,3,3,int(x)*3)*.7;F.put((q<s)&(yy<y),6+s-q,2,R.uniform(-.16,-.02))
for x0,y in((420,300),(380,660)):      # the hatch over each ladder: old boards on two bearers, let into the stone
    on=(xx>=x0-3)&(xx<x0+22);F.put(on&(yy>=y+6)&(yy<y+11),9,2,-.16);F.put(on&(yy>=y-1)&(yy<y+7),13+((xx-x0)%7<6)*1.5,2,-.04+np.where((xx-x0)%7<1,-.16,0)+np.where(yy<y+1,.16,0))
LF=-.05*np.clip((yy-420)/500.,0,1)+gl(531,650,130,.05)+gl(500,300,170,.05)-.03
F.save('room_old_steps_front',LF)

# ================================================================ close to the eye: seen black against everything, sliding faster than the room
H0=H;H=1332;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);N=Plate()
def chain(P,x,y0,y1,s=4.):
    y=y0;k=0
    while y<y1:
        q=((xx-x)/(s*.8 if k%2==0 else s*.38))**2+((yy-y)/(s*1.15))**2;P.put((q<1)&((q>.32) if k%2==0 else True),5+3*(1-q),3,.10);y+=s*1.55;k+=1
# a rib of the fallen vault leans across the top corner
d=arch(470,150,196,330,1.25);z=(d>0)&(d<26)&(xx>520)&(yy<250+smooth(H,W,6,6,7)*8);N.put(z,10-abs(d-13)*.55,3,.05);N.put(z&((abs(d-4)<1.6)|(abs(d-21)<1.6)),13,3,.16)
# a thurible on its chain
for x,y in((476,640),(168,985)):
    chain(N,x,y-300 if x>300 else y-210,y,4.2);q=np.hypot((xx-x)/15.,(yy-y-20)/13.);N.put(q<1,14*np.sqrt(np.maximum(0,1-q*q)),3,.12);u=abs(xx-x);N.put((yy>y+2)&(yy<y+12)&(u<(yy-y)*1.1),9,3,.2);N.put((q<1)&(((xx-x)/5.)%1<.45)&(abs(yy-y-20)<5),1,3,-.2);N.put((abs(yy-y-20)<1.6)&(u<16),15,3,.22);N.put((yy>=y+31)&(yy<y+40)&(u<4-(yy-y-31)*.4),8,3,.1)
# at the foot: iron, and one drum of a fallen column
q=((xx-606)*.94+(yy-1318)*.34);p=(-(xx-606)*.34+(yy-1318)*.94);z=(abs(q)<62+smooth(H,W,3,5,33)*2)&(abs(p)<21);N.put(z,4+np.sqrt(np.maximum(0,441-p*p))*.8+1.2*np.cos(np.arcsin(np.clip(p/21.,-1,1))*9),3,.03);N.put(z&(abs(q+44)<4),24-abs(p)*.4,3,.10)
for k in range(9):
    x=236+k*21;N.put((abs(xx-x)<1.8)&(yy>1290-(k%2)*7),8-abs(xx-x),3,.12);N.put((abs(xx-x)<np.clip((yy-1276+(k%2)*7)*.42,0,4))&(yy<1291-(k%2)*7),9,3,.18)
N.put((abs(yy-1306)<1.8)&(xx>230)&(xx<410),10,3,.14)
r=np.random.default_rng(71)
for x0,y0 in((640,560),(640,800),(140,1332)):          # dead briar
    for _ in range(4):
        x,y=float(x0),y0+r.uniform(-30,30);a=np.pi*(1 if x0>300 else 0)-r.uniform(.2,1.);p=[(x,y)]
        for _ in range(int(r.integers(12,26))): a+=r.normal()*.24;x+=np.cos(a)*5;y+=np.sin(a)*5+.8;p.append((x,min(H-1.,max(0,y))))
        seg(N,p,2.6,.8,3,4,.12)
        for u,v in p[::3]: b=r.uniform(0,6.3);seg(N,[(u,v),(np.clip(u+np.cos(b)*6,0,W-1),np.clip(v+np.sin(b)*6,0,H-1))],1.2,.4,3,4,.14)
N.save('room_old_steps_near');H=H0;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)

# ================================================================ the dusk outside
from flat import hexes,save
def dusk(tones,seed):
    h,w=470,836;y=np.linspace(0,1,h)[:,None];x=np.linspace(0,1,w)[None,:];Rr=hexes(tones);k=len(Rr)
    v=smooth(h,w,60,8,seed)*.5+smooth(h,w,24,4,seed+1)*.34+smooth(h,w,10,2.4,seed+2)*.2+smooth(h,w,5,1.4,seed+3)*.08;bank=np.clip(v-.15,0,2)
    sun=np.exp(-(((x-.70)/.34)**2+((y-.56)/.30)**2));u=.20+y*.40+sun*.42-bank*(.17-.05*sun)+np.clip(-v,0,1)*.05
    lit=np.clip(np.roll(v,5,0)-v,-.4,.4)*.55*(v>0);t=mode(np.clip((u+lit)*(k-1)+.5,0,k-1).astype(int),3,1);return Rr[t]
save(O+'bg_oldsteps_living',dusk('2f2740 46364f 63465c 845763 a56c68 c4866f dba37a ebbf8a f6d9a2 fdedc4',52))
save(O+'bg_oldsteps_dead',dusk('0c1a26 122a3a 1a3d50 255366 356c7d 4c8794 6ba2a8 90bcba b7d5cc def0e4',52))
# the drowned city seen through the windows: two ranks of roofs and spires, lit from the right
def city(name,seed,tones,base,big,w=640,far=0):
    h=355;Y,X=np.mgrid[0:h,0:w].astype(np.float32);r=np.random.default_rng(seed);C=[np.array([int(c[i:i+2],16) for i in(0,2,4)]) for c in tones.split()];out=np.zeros((h,w,4),np.uint8)
    def fill(m,c): out[m,:3]=C[c];out[m,3]=255
    def body(x,wd,top):
        m=(abs(X-x)<wd)&(Y>=top);fill(m,1);fill(m&(X-x>wd*.35),2);fill(m&(X-x>wd-1.5),3);fill(m&(X-x<-wd*.55),0)
        for y in range(int(top+9),h,26): fill(m&(abs(Y-y)<1),0);fill(m&(abs(Y-y-1.5)<.6),3 if big else 2)
        for y in range(int(top+14),h,26):
            for k in ([-.4,.3] if wd>9 else [0]): u=X-x-k*wd;fill(m&(abs(u)<max(1.2,wd*.12))&(Y>y+abs(u))&(Y<y+13),0)
    def spire(x,wd,top,tall):
        m=(Y>=top-tall)&(Y<top+1)&(abs(X-x)<wd*np.clip((Y-top+tall)/tall,0,1)**1.15+.6);fill(m,1);fill(m&(X-x>0),2);fill(m&(X-x>wd*.55*np.clip((Y-top+tall)/tall,0,1)),3);fill((abs(X-x)<.8)&(Y>=top-tall-8)&(Y<top-tall+1),1);fill((abs(X-x)<3)&(abs(Y-top+tall+5)<.8),1)
        for q in range(4,int(tall),7): e=wd*(q/tall)**1.15;fill((np.hypot(X-x-e,Y-top+tall-q)<1.4),3);fill((np.hypot(X-x+e,Y-top+tall-q)<1.4),1)
    x=-10
    while x<w+20:
        wd=r.uniform(8,24)*(1.2 if big else .8);t=base+r.uniform(0,34);body(x,wd,t);k=r.random()
        if k<.4: spire(x,wd*.9,t,wd*1.6)
        elif k<.7: m=(Y>=t-wd*.7)&(Y<t+1)&(abs(X-x)<(Y-t+wd*.7)*1.5);fill(m,1);fill(m&(X>x),2)
        else:
            for q in range(int(x-wd),int(x+wd),6): fill((abs(X-q-1.5)<1.6)&(Y>=t-4)&(Y<t+1),1)
        x+=wd*r.uniform(1.,1.7)
    if big:     # one ruined minster, its nave open to the sky
        for x,wd,t,sp in[(x+o,wd,t,sp) for o in((0,) if w<700 else (120,820)) for x,wd,t,sp in((236,15,46,44),(276,15,58,0),(512,11,50,46))]: body(x,wd,t);[spire(x+q*wd,3.2,t,18) for q in(-1,1)];(spire(x,wd*.8,t,sp) if sp else None)
        for o in((0,) if w<700 else (120,820)):
            m=(X>291+o)&(X<395+o)&(Y>100+smooth(h,w,4,6,3)*2);fill(m,1)
            for q in range(7):
                a=306+o+q*15;d=np.maximum(np.where(Y<126,np.hypot(abs(X-a)+3,Y-126)-8.5,abs(X-a)-5.5),Y-165);out[(d<0)&m]=0;fill((d>=0)&(d<1.6)&m&(X>a),3)
                fill((abs(X-a-7.5)<2)&(Y>82+(q*7%5)*3)&(Y<h),1);fill((abs(X-a-8.8)<.8)&(Y>84+(q*7%5)*3),3)
    else:       # the long aqueduct
        top=base+18-X*.05;m=(Y>top)&(Y<top+70);fill(m,1);fill((abs(Y-top)<1.2),3);u=(X%34)-17;d=np.where(Y<top+26,np.hypot(u,Y-top-26)-12,abs(u)-12);out[(d<0)&m]=0;fill((d>=0)&(d<1.4)&m&(u<0),3)
    Image.fromarray(out).save(O+name+'.png');Image.fromarray(np.dstack([np.full((h,w),128,np.uint8),np.full((h,w),128,np.uint8),np.full((h,w),255,np.uint8),out[...,3]])).save(O+name+'_n.png')
city('van_steps_far',5,'6d4a5c 7d5564 95656a c08872',30,False);city('van_steps_mid',9,'33263c 443146 5d3f50 a36a5e',84,True)
city('van_war_far',35,'7e3330 90403a a6503e d58a52',26,False,1100);city('van_war_mid',49,'2c121b 401a24 5e2a2a 9c4832',80,True,1100)
city('van_parish_far',15,'6d4a5c 7d5564 95656a c08872',26,False,1100);city('van_parish_mid',29,'33263c 443146 5d3f50 a36a5e',80,True,1100)
save(O+'bg_parish_living',dusk('332842 4a3750 684659 875662 a86a67 c78a70 deab7d edc592 f7dfab fef1ca',61));save(O+'bg_parish_dead',dusk('0c1a26 122a3a 1a3d50 255366 356c7d 4c8794 6ba2a8 90bcba b7d5cc def0e4',61))
print('old steps painted')
