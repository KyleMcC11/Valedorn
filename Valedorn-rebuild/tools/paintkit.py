"""The painting kit shared by every room that is painted whole. A room file calls begin(name, mood), draws, then finish().
Heights are in pixels towards the eye; tones come out of the light falling on them, in seven flat steps per material."""
import json,os,numpy as np,cv2
from PIL import Image
from flat import mode,noise as smooth
HERE=os.path.dirname(os.path.abspath(__file__));ART=HERE+'/../art/';OUT=HERE+'/../data/painted/'
hx=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.float32)
WALL,TRIM,STONE,DARK,RED,BLUE,GOLD,WOOD,LEAF,IRON,BONE,CLOTH=range(12)
BASE=['0a0a12 12131f 1c1f30 2a2f45 3d445d 5a6179 878b9b','0c0b13 191826 2a283a 3f3b50 5a5467 7f7684 aca0a3','100c12 272129 443b42 6a5d5c 93836f c0ac87 f4e2b6','08070c 0e0d14 15131c 1d1a25 28232e 352e39 463c44',
 '16060c 34101a 5b1a24 8a2a2e b8463a dc7850 f7c08a','071019 0e2233 173a50 24596f 3c8092 6fb0b4 bfe2d6','1a100a 3a2412 68441f 9a6d2e cc9b48 eecb7a fff2c4','0d0809 1e1312 35221c 523529 74503a 9b7350 c9a27a',
 '080c0d 101a19 1b2c27 2c4538 46664b 708b62 a8b98a','08080c 121219 1e1f29 30313d 4a4c57 6d7079 a2a3a6','150f12 2c2227 4b3d3c 74625a 9d8b77 c5b697 eadfc0','12060c 2a0d18 481523 6b2130 8f353c b4574f d98d74']
# each part of the parish keeps the same warm footing and changes the air around it
MOODS={'dusk':{},
 'crypt':{WALL:'070b0d 0e1517 172124 223033 334445 4e6160 7c8d86',TRIM:'090c0e 141a1c 222a2b 353f3d 4f5a54 748077 a5ab9b',DARK:'050709 0a0e10 101617 171f20 202a2a 2b3735 3a4844'},
 'ward':{WALL:'0b0c08 171910 26291a 3a3e27 545939 777c51 a4a677',TRIM:'0d0c0a 1c1a13 2f2c1f 48432e 676043 8d8460 bab18a',DARK:'070806 0e0f0a 151710 1e2016 292b1d 363826 474933',RED:'150f06 2f240e 564418 877027 b59e3e d9c768 f6efac',BLUE:'0a1008 19260f 2f431a 4c652a 748c42 a3b565 d9dd9e'},
 'roots':{WALL:'0a0d14 131a26 1f2a3a 2f3e51 45586b 65798a 929fa8',TRIM:'0c0d14 191c28 292e3d 3d4455 595f70 7e8390 adabb0'},
 'forge':{WALL:'0d090a 1a1213 2a1d1c 3f2c28 5a4037 7b5c4c a5836b',TRIM:'0c090b 1a1315 2b2022 423131 5e4742 826659 ad9079',DARK:'070506 0e0a0b 161011 1f1718 2a1f1f 382a28 4a3834'},
 'tower':{WALL:'0e0c16 1a1828 2a273f 403a57 5b5272 7f7290 ac9cad',TRIM:'110d15 211b29 362d3f 51445a 725f73 9a8391 c9adab'}}
class Plate:
    def __init__(s): s.h=np.zeros((H,W),np.float32);s.m=np.full((H,W),-1,int);s.t=np.zeros((H,W),np.float32)
    def put(s,a,h,mat,t=0.):
        s.h[a]=np.broadcast_to(h,s.h.shape)[a];s.m[a]=np.broadcast_to(mat,s.m.shape)[a];s.t[a]=np.broadcast_to(t,s.t.shape)[a]
    def cut(s,a): s.m[a]=-1;s.h[a]=0;s.t[a]=0
    def save(s,name,light=None):
        m=s.m>=0;g=cv2.GaussianBlur(np.where(m,s.h,-4),(0,0),.75);gx=cv2.Sobel(g,cv2.CV_32F,1,0)/8;gy=cv2.Sobel(g,cv2.CV_32F,0,1)/8;n=np.dstack([-gx*1.15,-gy*1.15,np.ones_like(gx)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
        t=.06+.78*(n@np.array([.5,-.58,.6],np.float32))+s.t+(light if light is not None else 0);i=np.clip(np.round(t*6),0,6).astype(int);i=mode(i,3,1,m);out=RAMPS[np.maximum(s.m,0),i]
        Image.fromarray(np.dstack([out,m*255]).astype(np.uint8)).save(ART+name+'.png');Image.fromarray(np.dstack([(n*[1,-1,1]*.5+.5)*255,m*255]).astype(np.uint8)).save(ART+name+'_n.png')
def canvas(w,h):
    global W,H,xx,yy
    W,H=w,h;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def begin(name,mood,seed):
    """reads the tiles of the room; they decide where stone must be"""
    global MOOD,NAME,KEY,ROWS,S,B,F,L,R,D,RAMPS,stain,SEED
    MOOD=mood;NAME,KEY,SEED=name,name.lower().replace(' ','_'),seed;R=np.random.default_rng(seed);RAMPS=np.stack([hx(MOODS[mood].get(i,BASE[i])) for i in range(len(BASE))])
    t=open(HERE+'/../data/rooms.txt').read().split('@ '+name+' |')[1].split('\n@ ')[0].split('\n')[1:];ROWS=[l.strip() for l in t if l.strip() and l[0]!='+'];canvas(len(ROWS[0])*20,len(ROWS)*20)
    S=np.kron(np.array([[c=='#' for c in r] for r in ROWS]),np.ones((20,20),bool))
    for y,r in enumerate(ROWS):           # gentle slopes, two tiles to a step
        for x,c in enumerate(r):
            if c in 'abyz': a,b={'a':(0,10),'b':(10,20),'y':(20,10),'z':(10,0)}[c];z=slice(y*20,y*20+20),slice(x*20,x*20+20);S[z]=yy[z]>=(y+1)*20-(a+(b-a)*(xx[z]-x*20+.5)/20)
    B,F=Plate(),Plate();L=np.zeros((H,W),np.float32);stain=np.clip(smooth(H,W,3,34,seed+91)*.5+smooth(H,W,14,50,seed+92)*.6,-1.2,1.6)
    D=dict(shafts=[],lamps=[],flames=[],crows=[],ropes=[],cloths=[],drips=[],embers=[])
def glow(x,y,r,k): global L;L+=k*np.exp(-(((xx-x)/r)**2+((yy-y)/(r*1.1))**2))
def lamp(x,y,r,e,kind='sky'): D['lamps'].append([x,y,r,e,kind])
# ---------------------------------------------------------------- stonework
def courses(seed,lo=13,hi=21,wl=20,wh=44,big=1.):
    r=np.random.default_rng(seed);h=np.zeros((H,W),np.float32);t=np.zeros((H,W),np.float32);y=0;wob=smooth(H,W,9,9,seed)*.9;wb2=smooth(H,W,4,4,seed+1)*.7
    while y<H:
        q=int(r.integers(lo,hi)*big);x=-int(r.integers(0,30))
        while x<W:
            l=int(r.integers(wl,wh)*big);a=slice(max(0,y-2),min(H,y+q+2)),slice(max(0,x-2),min(W,x+l+2));X,Y=xx[a]+wob[a],yy[a]+wb2[a];d=np.minimum.reduce([X-x,x+l-X,Y-y,y+q-Y]);cor=np.minimum(X-x,x+l-X)+np.minimum(Y-y,y+q-Y);d=np.minimum(d,cor*.75-1.5);z=d>.2
            v=r.normal()*.045;sink=r.choice([0,0,0,0,-1.2,.9]);h[a]=np.where(z,1.2+np.minimum(d,2.2)*1.05+sink,h[a]);t[a]=np.where(z,v,t[a]);x+=l
        y+=q
    return h,t+np.where(h<.6,-.13,0)
def rubble(seed,cw,ch):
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
def wall(plaster=.42,holes=1.75,t=0.,big=1.):
    """the wall behind: old courses, sheets of plaster still clinging, places where the face has fallen"""
    mh,mt=courses(SEED+5,big=big);B.put(xx>=0,mh,0,mt*1.1-.13-np.clip(stain,0,2)*.05+t);s=SEED
    ps=smooth(H,W,40,30,s+140)+smooth(H,W,9,8,s+141)*.34+smooth(H,W,3,3,s+142)*.1;pl=ps>plaster;B.put(pl,3.6+np.minimum((ps-plaster)*14,2.2)+smooth(H,W,7,5,s+143)*.22,0,-.035+t+np.round(smooth(H,W,16,26,s+144)*2)*.028);B.put((ps>plaster-.09)&(ps<=plaster),.4,0,-.24)
    B.put(pl&(abs(smooth(H,W,14,14,s+150))<.028)&(ps>plaster+.18),2.2,0,-.16);dp=smooth(H,W,26,20,s+160)+smooth(H,W,6,5,s+161)*.3;B.t+=np.round(np.clip(dp,-1.5,1.5)*2)*.02;B.put((dp>holes)&~pl,0,3,-.05)
def arch(cx,half,spring,foot,k=1.35):
    rad=half*k;off=rad-half;a=abs(xx-cx);return np.maximum(np.where(yy<spring,np.hypot(a+off,yy-spring)-rad,a-half),yy-foot)
def seg(P,pts,r0,r1,mat,dep=0.,t=0.,mask=None):
    """one unbroken stroke, thick at its start and thin at its end"""
    p=np.array(pts,np.float32);q=int(max(r0,r1)+3);a=slice(max(0,int(p[:,1].min()-q)),max(0,int(p[:,1].max()+q+1))),slice(max(0,int(p[:,0].min()-q)),max(0,int(p[:,0].max()+q+1)));n=len(p)-1
    if P.h[a].size==0: return
    X,Y=xx[a],yy[a];best=np.full(X.shape,-1.,np.float32)
    for i in range(n):
        (x0,y0),(x1,y1)=p[i],p[i+1];dx,dy=x1-x0,y1-y0;l=dx*dx+dy*dy+1e-6;u=np.clip(((X-x0)*dx+(Y-y0)*dy)/l,0,1);r=r0+(r1-r0)*(i+u)/max(1,n);best=np.maximum(best,r*r-(X-x0-u*dx)**2-(Y-y0-u*dy)**2)
    z=best>=0
    if mask is not None: z&=mask[a]
    P.h[a]=np.where(z,dep+np.sqrt(np.maximum(0,best)),P.h[a]);P.m[a]=np.where(z,mat,P.m[a]);P.t[a]=np.where(z,t,P.t[a])
def box(x0,y0,x1,y1): return (xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
def band(P,x0,x1,y,prof=((3,4),(3,7),(3,5),(4,2)),mat=1,z0=6.,t=0.):
    for p,z in prof: P.put(box(x0-z*.7,y,x1+z*.7,y+p),z0+z,mat,t);y+=p
def column(P,cx,r,y0,y1,mat=1,z=4.,rings=(),t=0.,flutes=0):
    a=abs(xx-cx);b=(a<r)&(yy>=y0)&(yy<y1);P.put(b,z+np.sqrt(np.maximum(0,r*r-(xx-cx)**2))+(1.1*np.cos(np.arcsin(np.clip((xx-cx)/r,-1,1))*flutes) if flutes else 0),mat,t)
    for y in rings: P.put((a<r+2)&(abs(yy-y)<2),z+r+2-(abs(yy-y)),mat,t+.05);P.put((a<r+1)&(abs(yy-y-4)<1.2),z+r,mat,t)
def capital(P,cx,r,y,mat=1,t=0.,h=18):
    """a carved head to a column: leaves curling out under a square slab"""
    for j in range(2):
        for k in range(-2,3): x=cx+k*r*.55;u=(yy-(y+6+j*6));P.put((abs(xx-x-k*.12*u*-1)<3.4-np.clip(u*.22,0,3))&(u>=0)&(u<9)&(abs(xx-cx)<r+7-u*.35-j*2),12-abs(xx-x)*.9+r*.5,mat,t+.02-j*.05)
    P.put((abs(xx-cx)<r+9)&(yy>=y)&(yy<y+4),14+r*.5,mat,t+.08);P.put((abs(xx-cx)<r+6)&(yy>=y+4)&(yy<y+7),11+r*.5,mat,t-.04)
def base(P,cx,r,y,mat=1,t=0.): band(P,cx-r-3,cx+r+3,y-17,((3,2),(3,5),(2,3),(9,8)),mat,r*.6+4,t)
def shaft(cx,r,top,foot,t=-.03,flutes=0,cap=None,P=None):
    P=P or B;column(P,cx,r,top,foot,1,6,[y for y in range(int(top)+70,int(foot)-30,96)] if cap is None else (),t,flutes);base(P,cx,r,foot,1,t)
    if cap is not None: capital(P,cx,r,cap,1,t)
def rib(x0,y0,x1,y1,sag=2.2,r=3.4,t=-.02): p=[(x0+(x1-x0)*u,y0+(y1-y0)*(1-(1-u)**sag)) for u in np.linspace(0,1,26)];seg(B,p,r+1.6,r+1.6,1,3,t-.12);seg(B,p,r*.6,r*.6,1,6.5,t+.04)
def vault(xs,y,top=40,t=-.02):
    """ribs spring from each shaft to meet above the middle of the bay"""
    for a,b in zip(xs,xs[1:]): m=(a+b)/2;rib(a,y,m,top,2.3,3.2,t);rib(b,y,m,top,2.3,3.2,t);rib(a,y,a+(b-a)*.24,top,1.8,2.2,t-.03);rib(b,y,b-(b-a)*.24,top,1.8,2.2,t-.03);P=np.hypot(xx-m,yy-top-3);B.put(P<8,12-P,1,t+.06);B.put(P<3.5,15,1,t+.1)
def surround(d,cx,half,spring,foot,lip,t=0.):
    ang=np.arctan2(spring-yy,xx-cx);q=max(4,int(9+half//7));w=(d>0)&(d<lip+9)&(yy<foot+3);cj=abs((np.where(yy<spring,ang/np.pi*q,(yy-spring)/15.)%1)-.5)>.45;B.put(w,np.where(cj,2.5,6.5-abs(d-lip*.5-5)*.12),1,t+np.where(yy<spring,((np.floor(ang/np.pi*q)*7.7)%1-.5)*.1,-.02)-.05)
    for a0,b0,z in((lip+7,lip+10,10.),(0,2.5,9.),(4,7,7.5)): B.put((d>=a0)&(d<b0)&(yy<foot+2),z-abs(d-(a0+b0)/2),1,t+.05)
def window(cx,half,spring,foot,glass=None,ruin=0.,k=1.35,lip=11,saints=True,light=1.,lean=-.3,sill=True):
    """glass None: open to the sky. 0..1: how much of it has been lost"""
    d=arch(cx,half,spring,foot,k);surround(d,cx,half,spring,foot,lip);top=spring-half*np.sqrt(max(.1,2*k-1))
    gone=smooth(H,W,6,6,int(cx+foot))*9+(ruin*60 if ruin else -999)-np.hypot(xx-cx-half*.35,(yy-spring+half*.35)*.9);bw=max(2.4,half*.062);ins=d<=0;hf=half/2.;lan=np.full((H,W),99.,np.float32)
    for s in(-1,1): lan=np.minimum(lan,arch(cx+s*hf,hf-bw*.75,spring+half*.12,foot,1.3))
    cy=spring-half*.52;rr=half*.40;q=np.hypot(xx-cx,yy-cy);an=np.arctan2(yy-cy,xx-cx);pet=np.hypot(q-rr*.52,q*(((an/(np.pi/2)+.5)%1-.5)*np.pi/2)*.95)-rr*.36;eye=np.maximum.reduce([-(lan-bw),-(q-rr-bw),d+bw]);hole=np.minimum.reduce([lan,np.where(q<rr,pet,99),eye]);bar=ins&(hole>0);z=bar&~(gone>0);B.cut(ins)
    if glass is not None:
        lost=smooth(H,W,9,9,int(cx)+7)*.5+smooth(H,W,4,4,int(cx)+8)*.16;g=ins&~bar&(lost<1.6-2.2*glass);a,b=(xx-cx)/6.+yy/9.,(xx-cx)/6.-yy/9.;c=np.floor(a)+np.floor(b)*3;lead=(abs(a%1-.5)>.43)|(abs(b%1-.5)>.43);mt=np.where((c%5)==0,RED,BLUE);tt=-.12+((c*1.7)%1)*.16
        if saints and half>=26:
            for i,s in enumerate((-1,1)):
                x=cx+s*hf;y=spring+half*.42;u=abs(xx-x);hd=np.hypot(xx-x,yy-y);w=hf*.42+np.clip(yy-y,0,60)*.12;rb=(yy>y+hf*.22)&(yy<foot-half*.22)&(u<w*np.clip((yy-y-hf*.1)/(hf*.4),.35,1));fold=np.sin((xx-x)*.8+np.sin(yy*.05)*1.2)
                mt=np.where(rb,(RED if i==0 else BLUE),mt);tt=np.where(rb,.02+.07*np.sign(fold),tt);lead=np.where(rb,(abs(fold)<.12)|((yy%23)<1),lead);z2=hd<hf*.42;mt=np.where(z2,GOLD,mt);tt=np.where(z2,.06,tt);lead=np.where(z2,abs(hd-hf*.42)<1,lead);z2=hd<hf*.24;mt=np.where(z2,BONE,mt);tt=np.where(z2,.05,tt);lead=np.where(z2,abs(hd-hf*.24)<.8,lead)
                z2=(abs(yy-foot+half*.12)<half*.08);mt=np.where(z2,GOLD,mt);tt=np.where(z2,-.05,tt)
        mt=np.where(q<rr,np.where(q<rr*.36,GOLD,RED),mt);B.put(g,2.,mt,tt+.03*light);B.put(g&lead,2.4,3,-.02);B.t[g]+=.10*np.clip(1-(yy[g]-top)/(foot-top),0,1)
    B.put(z,3.+np.minimum(hole,bw*.7)*1.6,1,0.)
    if not ruin and half>20 :
        for y in range(int(spring+half*.5),int(foot),max(16,int(half*.5))): B.put(ins&(abs(yy-y)<1.1)&~bar,3,3 if glass is not None else 1,.02)
    if sill: B.put(box(cx-half-lip-7,foot,cx+half+lip+7,foot+4),11,1,.12);B.put(box(cx-half-lip-4,foot+4,cx+half+lip+4,foot+9),7,1,-.03)
    if light:
        ht=foot-top;D['shafts'].append([cx-half*.8,top+ht*.22,cx+half*.8,top+ht*.22,lean*(ht+70),ht*.78+76,light]);lamp(cx,(top+foot)/2,max(70,half*2.6),.55*light);glow(cx,(top+foot)/2,half*2.2,.09*light)
    return d
def slit(cx,top,foot,w=11,light=1.):
    d=arch(cx,w,top+16,foot,1.5);B.put((d>0)&(d<9)&(yy<foot+2),7-abs(d-4.5)*.6,1);B.put((d>9)&(d<11)&(yy<foot),4,0,-.12);B.cut(d<=0);B.put(box(cx-23,foot,cx+23,foot+4),10,1,.1);B.put(box(cx-20,foot+4,cx+20,foot+8),6,1,-.04);B.put((d<=0)&(abs(xx-cx)<.8),4,1)
    for s in(-1,1): column(B,cx+s*17,2.4,top+12,foot,1,5,(top+14,),-.02)
    if light: D['shafts'].append([cx-8,top+18,cx+10,top+18,-24,110,light]);lamp(cx,(top+foot)/2,74,1.1*light);glow(cx,(top+foot)/2,46,.12*light)
def rose(cx,cy,r0,glass=.35,light=1.):
    q=np.hypot(xx-cx,yy-cy);an=np.arctan2(yy-cy,xx-cx)
    for a0,b0,z,t in((r0+13,r0+16,9,.08),(r0+2,r0+13,5.5,-.03),(r0-2,r0+2,10,.1)): B.put((q>=a0)&(q<b0),z-abs(q-(a0+b0)/2)*.3,1,t)
    B.put((q>r0+2)&(q<r0+13)&(abs((an/np.pi*13)%1-.5)>.45),3,1,-.12);n=12;sec=(an/(2*np.pi/n)+.5)%1-.5;off=abs(sec)*2*np.pi/n*q;p1=np.hypot(q-r0*.73,off)-r0*.185;p2=np.hypot(q-r0*.37,abs((an/(2*np.pi/6))%1-.5)*2*np.pi/6*q)-r0*.15
    hole=np.minimum.reduce([p1,p2,q-r0*.13,np.hypot(q-r0*.93,abs((an/(2*np.pi/n))%1-.5)*2*np.pi/n*q)-r0*.05]);ins=q<r0-2;B.put(ins,4+np.minimum(np.maximum(hole,0),3)*1.6,1,.02);g=ins&(hole<=0);lost=smooth(H,W,9,9,int(cx))+.01*(xx-cx);c=np.floor(an/(2*np.pi/n)+.5)
    B.put(g,2,np.where((c%2)==0,4,5),-.13+np.clip(-hole,0,6)*.022+((an*7.3+q*.11)%1>.62)*.12);z=g&(p2<=0);B.m[z]=4;B.t[z]+=.10;z=g&(q<r0*.13);B.m[z]=6;B.t[z]=.12;B.put(g&(abs(hole+3)<.6)&(p1<=0),2,3,.1);B.cut(g&(lost>1.6-2.2*glass))
    if light: D['shafts'].append([cx-r0*.7,cy-r0*.5,cx+r0*.7,cy-r0*.5,-r0*.8,r0*3.4,light]);lamp(cx,cy,r0*3.2,1.9*light,'rose');glow(cx,cy,r0*1.9,.12*light)
def mourner(P,x,foot,h,mat=0,t=0.,z=5):
    """a hooded figure in long folds, hands together"""
    u=np.clip((yy-(foot-h))/h,0,1);w=h*(.10+.13*u**.8);sh=(u>.17);b=(abs(xx-x)<w)&(yy>foot-h*.84)&(yy<foot);fold=np.sin((xx-x)*np.pi/(h*.052)*(1-.35*u));P.put(b,z+np.sqrt(np.maximum(0,w*w-(xx-x)**2))*.5+fold*1.0,mat,t-.03+.03*fold)
    hd=np.hypot((xx-x)/(h*.085),(yy-foot+h*.88)/(h*.115));P.put(hd<1,z+4+5*np.sqrt(np.maximum(0,1-hd*hd)),mat,t+.02);P.put(np.hypot((xx-x-h*.012)/(h*.045),(yy-foot+h*.865)/(h*.07))<1,z+1,3,-.08);s=np.hypot((xx-x)/(h*.075),(yy-foot+h*.62)/(h*.055));P.put(s<1,z+8-3*s,mat,t+.07)
def niche(x,half,spring,foot,fig=0,t=0.,k=1.35,P=None):
    P=P or B;d=arch(x,half,spring,foot,k);P.put((d>0)&(d<half*.5+3),7-abs(d-half*.25)*.5,1,t);P.put((d>half*.5+3)&(d<half*.5+5)&(yy<foot),10,1,t+.06);P.put(d<=0,0,3,t+.02);P.put((d<=0)&(d>-3)&(xx<x),0,3,t-.14)
    if fig: mourner(P,x,foot,fig,0,t)
    P.put(box(x-half*1.6-3,foot,x+half*1.6+3,foot+5),11,1,t+.08);P.put(box(x-half*1.4,foot+5,x+half*1.4,foot+9),6,1,t-.05)
def arcade(x0,x1,n,top,foot,figs=(),t=0.):
    w=(x1-x0)/n;half=w/2-3
    for k in range(n):
        x=x0+w*(k+.5);d=arch(x,half,top+half*1.1,foot,1.3);B.put((d>-1.6)&(d<2.6)&(yy<foot),8-abs(d-.5),1,t+.02);z=d<-1.6;B.put(z,1.,3,t+.04)
        if k in figs: mourner(B,x,foot,(foot-top)*.74,0,t-.02,3)
    for k in range(n+1): column(B,x0+w*k,2.,top+half*1.1,foot,1,6,(top+half*1.1+2,),t)
def deep(cx,half,spring,foot,t=0.,k=1.2,far=True,lip=8):
    """an arch opening on a darker aisle, with its own pillars further off"""
    d=arch(cx,half,spring,foot,k);surround(d,cx,half,spring,foot,lip,t);h,v=courses(SEED+77,9,14,14,30);ins=d<=0;B.put(ins,h*.5,3,v+.02+t)
    if far:
        for s in(-.5,.5): x=cx+s*half*1.15;z=ins&(abs(xx-x)<half*.09+1.5);B.put(z,4+np.sqrt(np.maximum(0,(half*.09+1.5)**2-(xx-x)**2)),3,t+.12)
        e=arch(cx,half*.42,spring+half*.35,foot,1.3);B.put(ins&(e>0)&(e<3),5,3,t+.14);B.put(ins&(e<=0),0,3,t-.10)
    B.put(ins&(d>-6)&(xx<cx),0,3,t-.16);return d
def skull(P,x,y,r=4.4,t=.12,mat=BONE):
    q=((xx-x)/r)**2+((yy-y)/(r*1.04))**2;P.put(q<1,5+r*.4-q*3,mat,t);
    for e in(-.38,.38): P.put(np.hypot(xx-x-e*r,yy-y-r*.1)<r*.28,2,3,-.1)
    P.put((abs(xx-x)<r*.58)&(abs(yy-y-r*1.02)<r*.3),4,mat,t-.1);P.put((abs(xx-x)<.5)&(abs(yy-y-r*.55)<r*.13),2,3,-.1)
def ossuary(x0,x1,y0,rows,gap=17,t=0.,r=4.4):
    for k in range(rows):
        y=y0+k*gap;B.put(box(x0,y+r*1.4,x1,y+r*1.4+3),7,1,t);x=x0+r+1
        while x<x1-r: skull(B,x+R.uniform(-1,1),y+R.uniform(-.8,.8),r*R.uniform(.88,1.08),t+R.uniform(.0,.09));x+=r*2.3
def effigy(x,foot,w=78,t=0.,P=None):
    """a knight laid on a tomb chest"""
    P=P or B;band(P,x-w/2,x+w/2,foot-26,((4,5),(3,2),(14,0),(5,4)),1,9,t)
    for k in range(int(w//13)): e=arch(x-w/2+8+k*13,4,foot-15,foot-6,1.2);P.put(e<0,6,3,t);P.put((e>=0)&(e<1.4)&(yy<foot-6)&(yy>foot-20),11,1,t+.03)
    u=(xx-x+w*.42)/(w*.84);bh=np.interp(u,[0,.06,.16,.22,.4,.62,.9,.95,1],[0,7,8,6,10,8,6,9,0]);z=(u>0)&(u<1)&(yy>foot-26-bh)&(yy<foot-25);P.put(z,16+np.sin(xx*.7)*.8,BONE,t-.12);P.put((abs(xx-x+w*.12)<2)&(yy>foot-39)&(yy<foot-30),20,BONE,t)
def statue(x,foot,h,P=None,t=0.):
    """an angel with its face in its hands"""
    P=P or B;mourner(P,x,foot-14,h,0,t+.05,9)
    for s in(-1,1):
        for k in range(7): a=.5+k*.17;l=h*(.62-k*.045);x0,y0=x+s*h*.08,foot-14-h*.66;p=[(x0,y0),(x0+s*np.cos(a-.9)*l*.45,y0-np.sin(a*.6)*l*.42),(x0+s*np.sin(a)*l*.55,y0+np.cos(a*.7)*l*.35+k*4)];seg(P,p,3.6,1.6,0,5+k*.6,t+.04-(k%2)*.07)
    mourner(P,x,foot-14,h,0,t+.05,11);band(P,x-h*.2,x+h*.2,foot-14,((3,4),(8,1),(3,4)),1,9,t)
def bed(x,foot,w=70,body=True,t=0.):
    for s in(-1,1): column(B,x+s*w/2,1.8,foot-(34 if s<0 else 26),foot,IRON,8,(foot-(34 if s<0 else 26),),.06)
    B.put(box(x-w/2,foot-14,x+w/2,foot-10),9,IRON,.05);u=(xx-x+w/2)/w;hgt=np.interp(u,[0,.02,.16,.24,.45,.72,.93,1],[2,6,9,5,8,6,7,1]) if body else np.full_like(u,3.);z=(u>0)&(u<1)&(yy>foot-15-hgt)&(yy<foot-6+3*np.sin(xx*.3));B.put(z,11+np.sin(xx*.45+yy*.18)*1.6,BONE,t-.12)
def roots(P,x,y,n,length,mat=WOOD,r=3.4,down=1.,t=-.05,mask=None,spread=.5):
    for _ in range(n):
        a=np.pi/2*down+R.uniform(-spread,spread);p=[(x+R.uniform(-8,8),y)];q=p[0]
        for _ in range(int(length*R.uniform(.5,1)/6)): a+=R.normal()*.26+(np.pi/2*down-a)*.08;q=(q[0]+np.cos(a)*6,q[1]+np.sin(a)*6);p.append(q)
        seg(P,p,r*R.uniform(.6,1),.7,mat,4,t+R.uniform(-.04,.05),mask)
def ivy(P,x,y,length,mask=None,mat=LEAF,t=0.):
    q=[x,y]
    for k in range(int(length/3)):
        q[0]+=R.normal()*1.6;q[1]+=3;s=R.uniform(1.6,3.2);z=(abs(xx-q[0]-R.uniform(-4,4))/s+abs(yy-q[1])/(s*.8))<1
        if mask is not None: z&=mask
        P.put(z,8+R.uniform(0,3),mat,t+R.uniform(-.18,.08))
def cracks(n,y0=60,y1=None):
    for _ in range(n):
        x,y=R.uniform(20,W-20),R.uniform(y0,y1 or H-60);a=R.uniform(.9,2.2);z=[]
        for _ in range(int(R.integers(9,26))):
            a+=R.normal()*.42;x+=np.cos(a)*3;y+=np.sin(a)*3
            if 0<=int(y)<H and 0<=int(x)<W and B.m[int(y),int(x)]==0: z.append((x,y))
        if len(z)>3 and max(abs(p[0]-q[0])+abs(p[1]-q[1]) for p,q in zip(z,z[1:]))<9: seg(B,z,.7,.5,3,-1.5,-.12)
def broken_top(y,amp=16,seed=0,x0=0,x1=9999):
    """the wall ends here; above it there is only sky"""
    e=y+smooth(H,W,26,900,seed+3)*amp+np.round(smooth(H,W,9,900,seed+4)*amp*.5/7)*7;z=(yy<e)&(xx>=x0)&(xx<x1);B.cut(z);r=(yy>=e)&(yy<e+3)&(xx>=x0)&(xx<x1)&(B.m>=0);B.t[r]+=.22;B.h[r]+=3
# ---------------------------------------------------------------- what holds you up
def buried_scene(n,*a): import buried as b;b.scene(n,*a)
def footing(buried=()):
    """stone wherever the tiles are solid: fitted blocks at the edges, worn slabs on top, darkness within"""
    global up,dist,fi,fg
    s=SEED;pad=np.pad(S,40,mode='edge');dist=cv2.distanceTransform(pad.astype(np.uint8),cv2.DIST_L2,5)[40:-40,40:-40];up=np.zeros((H,W),np.float32);run=np.zeros(W)
    for y in range(H): run=np.where(S[y],run+1,0);up[y]=run
    up=np.where(np.cumsum(~S,0)>0,up,99);idx,gap=rubble(s+31,25,15);n=idx.max()+1;cnt=np.maximum(1,np.bincount(idx[S],minlength=n));md=np.bincount(idx[S],dist[S],minlength=n)/cnt;rv=np.random.default_rng(s+4).random(n);tv=np.random.default_rng(s+6).normal(size=n)*.05
    face=S&((md<13)|((md<27)&(rv<.62))|((md<44)&(rv<.22)))[idx];bh,bt=courses(s+12,17,26,30,62,1.2);F.put(S,bh*.6,3,bt*.8-.06-np.clip(dist-30,0,60)*.0022)
    nth=0
    for x,half,y0,y1,fig in buried:
        d=arch(x,half,y0,y1,1.3);F.put(S&(d>0)&(d<8)&(dist>22),5-abs(d-4)*.6,3,.05);F.put(S&(d<=0)&(dist>22),0,3,-.12)
        if fig=='skulls':       # the name is old: buried.py now decides what each region hides here
            z=S&(d<=0)&(dist>22);v=np.nonzero(z[:,int(np.clip(x,0,W-1))])[0]
            if len(v)>16: buried_scene(nth,x,half,v[0]+4,min(y1,v[-1]+1),z);nth+=1
        elif fig: mourner(F,x,y1,fig,3,.02,2)
    edge=np.minimum(gap,3.2);F.put(face,1.5+edge*1.35,2,(tv[idx]-.10-np.clip(dist-6,0,40)*.0075+np.where(gap<1.,-.16,0)));fi,fg=rubble(s+44,34,13);z=S&(up<=15)&(up>0);z&=~((up>10)&(np.random.default_rng(s+3).random(fi.max()+1)<.42)[fi])
    F.put(z,4+np.minimum(fg,2.6)*1.3,2,(np.random.default_rng(s+8).normal(size=fi.max()+1)*.05)[fi]+.03-np.clip(up-5,0,20)*.012+np.where(fg<.9,-.17,0)+np.where(up<=2,.20,0));lips=(~S)&(np.roll(S,-1,0)|np.roll(S,-2,0))&(yy<H-3)&(yy>3);wear=np.random.default_rng(s+12).random(fi.max()+1);F.put(lips&((wear[np.roll(fi,-3,0)]>.35)|np.roll(S,-1,0)),6,2,.24)
    for x in range(W):
        for y in np.nonzero(S[:-1,x]&~S[1:,x])[0]: e=int(max(0,3+3.4*np.sin(x*.23+y)+2.6*np.sin(x*.61)));F.m[y+1:y+1+e,x]=2;F.h[y+1:y+1+e,x]=3-np.arange(e)*.5;F.t[y+1:y+1+e,x]=-.24
def slab(x0,x1,y,hold='gap',reach=None):
    """a ledge that can be jumped through. hold: l or r grows from the stone on that side, gap spans two walls, chain hangs, pier stands"""
    r=np.random.default_rng(y+x0);on=(xx>=x0)&(xx<x1);n=x1-x0;out=np.minimum(xx-x0,x1-xx)
    if hold in 'lr':
        inn=x0 if hold=='l' else x1;way=1 if hold=='l' else -1;side=np.clip((xx-inn)*way/n,0,1);dep=16+min(58,n*.62)*(1-np.sqrt(np.clip(1-(1-side)**2,0,1)))**.9;b=on&(side*n<n-5)&(yy>=y+12)&(yy<y+dep);F.put(b,10-side*3,2,-.20-np.clip(yy-y-20,0,60)*.0016);F.put(b&(yy>y+dep-6),15-abs(yy-y-dep+3)*1.1,2,-.07);out=(1-side)*n
        for j in range(3): F.put(on&(np.hypot(xx-inn-way*(3+j*4.5),(yy-y-38+j*8)*.8)<5.5-j),16-j,2,-.09+.02*j)
    elif hold=='gap':
        u=abs(xx-(x0+x1)/2)/(n/2);dep=13+30*u**2.4;b=on&(yy>=y+12)&(yy<y+dep);F.put(b,9,2,-.2);F.put(b&(yy>y+dep-6),13-abs(yy-y-dep+3),2,-.08);out=np.full_like(xx,99)
    elif hold=='pier':
        c=(x0+x1)/2;foot=reach;column(F,c,9,y+26,foot,2,5,[q for q in range(y+70,int(foot)-20,60)],-.14,5);base(F,c,9,foot,2,-.1)
        w=n/2-8;dep=16+28*(1-np.clip(abs(xx-c)/w,0,1)**.6);b=on&(yy>=y+12)&(yy<y+dep)&(abs(xx-c)<w);F.put(b,11-abs(xx-c)*.1,2,-.17);F.put(b&(yy>y+dep-5),14,2,-.07)
    elif hold=='chain':
        for x in(x0+9,x1-9): chain(F,x,reach if reach is not None else y-160,y,3.6,IRON);F.put(np.hypot(xx-x,yy-y-5)<5,18,IRON,.1)
        F.put(on&(yy>=y+12)&(yy<y+17)&(out>5),11,WOOD,-.05)
    for j in range(int(n//12)): X=x0+7+j*12.4;F.put(on&(abs(X-xx)<3.6)&(yy>=y+12)&(yy<y+19-abs(X-xx)*.5)&(out>6),14,2,-.05) if hold!='chain' else None
    q=np.roll(fg,int(y),1);i=np.roll(fi,int(y),1);jag=np.interp(yy[:,0],np.arange(y-10,y+80,4),np.abs(r.uniform(0,3,23)))[:,None];s=on&(out>np.clip(yy-y-3,0,40)*.55*(hold!='gap')+jag*(yy>y+3)*(hold!='gap'))&(yy>=y-2)&(yy<y+13)
    F.put(s,12+np.minimum(q,2.6)*1.3-np.where(yy>y+9,1.5,0),2,.02+(np.random.default_rng(y).normal(size=fi.max()+1)*.05)[i]-np.clip(yy-y-4,0,20)*.014+np.where(q<.9,-.18,0)+np.where(yy<y+1,.22,0));F.cut(s&(yy<y)&(np.random.default_rng(y+1).random(fi.max()+1)<.35)[i])
def haunch(x,y,way,w,h): u=(xx-x)*way/w;c=y+h*(1-np.sqrt(np.clip(1-(1-u)**2,0,1)));z=(u>=0)&(u<1)&(yy>=y)&(yy<c)&~S;F.put(z,6-u*2,2,-.22);F.put(z&(yy>c-5),10,2,-.10)
def corbels(x0,x1,y,step=19):
    z=(~S)&box(x0,y,x1,y+6);F.put(z,9,2,-.13)
    for X in np.arange(x0+step*.6,x1,step): F.put((abs(xx-X)<5)&(yy>=y)&(yy<y+16-abs(xx-X)*.8)&~S,12-abs(xx-X)*.5,2,-.11)
def debris(*heaps):
    nz=smooth(H,W,3,3,SEED+21)*.7
    for x0,x1,y,k in heaps:
        for _ in range(k): x=R.uniform(x0,x1);s=R.uniform(2.2,6.);q=np.hypot((xx-x)/1.3,yy-(y-s*.55))+np.roll(nz,int(x*7),1);F.put((q<s)&(yy<y),6+s-q,2,R.uniform(-.16,-.02))
def chain(P,x,y0,y1,s=4.,mat=3):
    y=y0;k=0
    while y<y1: q=((xx-x)/(s*.8 if k%2==0 else s*.38))**2+((yy-y)/(s*1.15))**2;P.put((q<1)&((q>.32) if k%2==0 else True)&(yy<y1),5+3*(1-q),mat,.10);y+=s*1.55;k+=1
# ---------------------------------------------------------------- close to the eye
def near(*items):
    """silhouettes on their own plate. Places are given as they appear in the room; they slide 1.35 times as fast"""
    w,h=W,H;nw,nh=int(w+(w-640)*.35),int(h+(h-360)*.35);canvas(nw,nh);N=Plate();lit=.10
    for it in items:
        k,x,y,*a=it
        if k=='chain': chain(N,x,max(0,y-(a[0] if a else 400)),y,4.2)
        elif k=='censer':
            chain(N,x,max(0,y-(a[0] if a else 300)),y,4.2);q=np.hypot((xx-x)/15.,(yy-y-20)/13.);u=abs(xx-x);N.put(q<1,14*np.sqrt(np.maximum(0,1-q*q)),3,.12);N.put((yy>y+2)&(yy<y+12)&(u<(yy-y)*1.1),9,3,.2);N.put((q<1)&(((xx-x)/5.)%1<.45)&(abs(yy-y-20)<5),1,3,-.2);N.put((abs(yy-y-20)<1.6)&(u<16),15,3,.22);N.put((yy>=y+31)&(yy<y+40)&(u<4-(yy-y-31)*.4),8,3,.1)
        elif k=='grille':
            for q in range(a[0]): X=x+q*21;N.put((abs(xx-X)<1.8)&(yy>y+14-(q%2)*7),8-abs(xx-X),3,.12);N.put((abs(xx-X)<np.clip((yy-y+(q%2)*7)*.42,0,4))&(yy<y+15-(q%2)*7),9,3,.18)
            N.put((abs(yy-y-30)<1.8)&(xx>x-6)&(xx<x+a[0]*21-15),10,3,.14)
        elif k=='wheat':
            for _ in range(a[0]):
                X=x+R.uniform(-60,60);l=a[1]*R.uniform(.6,1.1);b=R.uniform(-.1,.32);p=[(X+b*l*u**2,nh+4-l*u) for u in np.linspace(0,1,9)];seg(N,p,1.7,.9,3,4,.06)
                for u in range(7): e=p[-1][0]+b*u*3,p[-1][1]-u*3.4;seg(N,[e,(e[0]+(3.4 if u%2 else -2.6),e[1]-4)],1.7,.7,3,5,.12)
        elif k=='briar':
            for _ in range(5):
                X,Y=float(x),y+R.uniform(-24,24);g=(0. if a[0]>0 else np.pi)+R.uniform(-.9,.4)*a[0];p=[(X,Y)]
                for _ in range(int(R.integers(12,28))): g+=R.normal()*.24;X+=np.cos(g)*5;Y+=np.sin(g)*5+.6;p.append((X,Y))
                seg(N,p,2.7,.8,3,4,.12)
                for u,v in p[::3]: b=R.uniform(0,6.3);seg(N,[(u,v),(u+np.cos(b)*6,v+np.sin(b)*6)],1.2,.4,3,4,.14)
        elif k=='roots':
            for _ in range(a[0]):
                X=x+R.uniform(-40,40);Y=float(y);g=np.pi/2+R.uniform(-.5,.5);p=[(X,Y)]
                for _ in range(int(R.integers(8,a[1]//5+9))): g+=R.normal()*.25+(np.pi/2-g)*.1;X+=np.cos(g)*5;Y+=np.sin(g)*5;p.append((X,Y))
                seg(N,p,R.uniform(2,4.4),.7,3,4,.10)
        elif k=='arch': d=arch(x,a[0],a[1],y,1.25);z=(d>0)&(d<26)&((xx-x)*a[2]>a[0]*.2)&(yy<y+smooth(nh,nw,6,6,7)*8);N.put(z,10-abs(d-13)*.55,3,.05);N.put(z&((abs(d-4)<1.6)|(abs(d-21)<1.6)),13,3,.16)
        elif k=='column': q=((xx-x)*.94+(yy-y)*.34*a[0]);p=(-(xx-x)*.34*a[0]+(yy-y)*.94);z=(abs(q)<62+smooth(nh,nw,3,5,33)*2)&(abs(p)<21);N.put(z,4+np.sqrt(np.maximum(0,441-p*p))*.8+1.2*np.cos(np.arcsin(np.clip(p/21.,-1,1))*9),3,.03);N.put(z&(abs(q+44)<4),24-abs(p)*.4,3,.10)
        elif k=='pillar': column(N,x,a[0],0,nh,3,4,(60,nh-70),.02,7)
        elif k=='rags':
            for q in range(int(a[0]//3)): X=x+q*3;l=a[1]*(.35+.65*abs(np.sin(q*.37+x)*np.cos(q*.11)));N.put((abs(xx-X)<2)&(yy<y+l),6+np.sin(q*.9)*2,3,-.02+.10*(np.sin(q*.9)>.6))
    N.save('room_%s_near'%KEY);canvas(w,h)
def crows(*p): D['crows']+=[[x,y,int(f)] for x,y,f in p]     # f: sits on the near stone
def finish(front=None):
    for y,r in enumerate(ROWS):       # every ledge must be painted exactly where the tiles hold you
        x=0
        while x<len(r):
            if r[x]!='=': x+=1;continue
            e=x
            while e<len(r) and r[e]=='=': e+=1
            got=(F.m[y*20+1:y*20+6,x*20+3:e*20-3]>=0).mean();above=(F.m[max(0,y*20-9):max(1,y*20-4),x*20+3:e*20-3]>=0).mean()
            if got<.93: print('  LEDGE NOT PAINTED',NAME,x*20,e*20,y*20,round(float(got),2))
            x=e
    B.save('room_%s_back'%KEY,L);F.save('room_%s_front'%KEY,(front if front is not None else 0)+L*.3-.03)
    if any('X' in r for r in ROWS):       # stone that can be broken is kept apart
        global S;keep=S;X=np.kron(np.array([[c=='X' for c in r] for r in ROWS]),np.ones((20,20),bool));P=Plate();idx,gap=rubble(SEED+31,25,15);u=np.cumsum(X,0);z=X;P.put(z,1.5+np.minimum(gap,3.2)*1.35,2,-.06-np.clip(u-8,0,60)*.004+np.where(gap<1,-.16,0)+np.where(u<3,.18,0));ck=X&(abs(smooth(H,W,8,8,SEED+9))<.09);P.put(ck,-3,3,-.25);P.save('room_%s_loose'%KEY)
    os.makedirs(OUT,exist_ok=True);json.dump({'mood':MOOD}|{k:[[round(float(q),2) if not isinstance(q,str) else q for q in e] for e in v] for k,v in D.items()},open(OUT+KEY+'.json','w'));print(KEY)
