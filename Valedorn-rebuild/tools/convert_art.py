"""Turns the v0.9.1 paintings into one-scale pixel art with normal maps.
Usage: python3 convert_art.py <v0.9.1 folder> <output art folder>"""
import re,sys,json,os
import numpy as np,cv2
from PIL import Image
from scipy import ndimage as N
SRC,OUT=sys.argv[1],sys.argv[2]
world=open(SRC+'/world.gd').read()
def table(name):
    m=re.search(r'const '+name+r'=\[(.*?)\n(?:const|func)',world,re.S).group(1)
    n=[int(v) for v in re.findall(r'-?\d+',re.sub(r'#.*','',m))]
    return n
def split(n,c): return [[n[s*c*6+i*6:s*c*6+i*6+6] for i in range(c)] for s in (0,1)]
PIV,STEP,ANC=split(table('PIVOTS'),16),split(table('STEPS'),12),split(table('ANCHORS'),16)
RECT=table('RECTS');RECT=[RECT[i*6:i*6+6] for i in range(16)]
def load(f): return np.array(Image.open(f'{SRC}/{f}').convert('RGBA')).astype(np.float32)
def palette(px,n):
    im=Image.fromarray(px.reshape(1,-1,3).astype(np.uint8));q=im.quantize(n,method=Image.Quantize.MEDIANCUT,kmeans=2)
    return np.array(q.getpalette()[:n*3],np.float32).reshape(-1,3)
def snap(rgb,pal,dither=0):
    h,w=rgb.shape[:2]
    if dither:
        b=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
        rgb=rgb+np.tile(b,(h//4+1,w//4+1))[:h,:w,None]*dither
    f=np.array([1.0,1.3,.8]);o=np.zeros((h*w),int);r=(rgb.reshape(-1,3)*f)
    for i in range(0,len(r),40000):
        o[i:i+40000]=((r[i:i+40000,None]-(pal*f)[None])**2).sum(2).argmin(1)
    return pal[o].reshape(h,w,3)
def shrink(a,s):
    """premultiplied area downscale"""
    h,w=a.shape[:2];al=a[...,3:]/255
    p=np.dstack([a[...,:3]*al,al]);p=cv2.resize(p,(max(1,round(w*s)),max(1,round(h*s))),interpolation=cv2.INTER_AREA)
    al=p[...,3];rgb=p[...,:3]/np.maximum(al[...,None],1e-3);return rgb,al
def normals(rgb,al,bulge=5,detail=.035):
    m=al>0;d=N.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]
    h=np.sqrt(np.minimum(d,bulge*2))*1.3+rgb.mean(2)*detail
    h=cv2.GaussianBlur(h.astype(np.float32),(0,0),.7)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/4;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/4
    n=np.dstack([-gx,gy,np.ones_like(gx)*1.0]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    return np.dstack([(n*.5+.5)*255,m*255]).clip(0,255).astype(np.uint8)
def save(n,rgb,al,**k):
    a=np.dstack([rgb,(al>0)*255]).clip(0,255).astype(np.uint8);a[al<=0]=0
    Image.fromarray(a).save(f'{OUT}/{n}.png');Image.fromarray(normals(rgb,al,**k)).save(f'{OUT}/{n}_n.png')

# ---- heroes: 52 frames each, cell 176x112, feet at (80,94)
CW,CH,FX,FY=176,112,80,94;BOOST=1.1
for side,who in enumerate(['caelen','elara']):
    sh={k:load(f) for k,f in dict(c=f'{who}-cels.png',m=f'{who}-motion.png',v='vows.png',f=f'{who}-flow.png').items()}
    jobs=[('c',p,.174) for p in PIV[side]]+[('m',p,.152 if side else .168) for p in STEP[side]]+[('v',p,.174) for p in RECT[side*8:side*8+8]]+[('f',p,.174) for p in ANC[side]]
    fr=[]
    for idx,(k,p,s) in enumerate(jobs):
        s*=BOOST;a=sh[k];x0,y0,x1,y1=[max(0,v) for v in p[:4]]
        c=a[y0:y1,x0:x1].copy()
        # keep only blobs belonging to this pose
        l,n=N.label(c[...,3]>40,np.ones((3,3)))
        if n>1:
            sz=N.sum(np.ones_like(l),l,range(1,n+1));big=sz.argmax()+1
            for i,o in enumerate(N.find_objects(l),1):
                edge=o[0].start==0 or o[1].start==0 or o[0].stop==c.shape[0] or o[1].stop==c.shape[1]
                if i!=big and (edge or sz[i-1]<60): c[l==i]=0
        # pad so that the pivot lands on a pixel boundary
        W=np.zeros((round(CH/s),round(CW/s),4),np.float32)
        ox,oy=round(FX/s-(p[4]-x0)),round(FY/s-(p[5]-y0))
        h,w=c.shape[:2];sy,sx=max(0,-oy),max(0,-ox)
        h2=min(h,W.shape[0]-oy);w2=min(w,W.shape[1]-ox)
        W[oy+sy:oy+h2,ox+sx:ox+w2]=c[sy:h2,sx:w2]
        if not side: big=globals().setdefault('BIG',[]);q=W.copy();q[...,:3]*=q[...,3:]/255;big.append(cv2.resize(q,(273,174),interpolation=cv2.INTER_AREA))
        rgb,al=shrink(W,CH/W.shape[0]);rgb=cv2.resize(rgb,(CW,CH),interpolation=cv2.INTER_NEAREST) if rgb.shape[:2]!=(CH,CW) else rgb
        al=cv2.resize(al,(CW,CH),interpolation=cv2.INTER_NEAREST) if al.shape!=(CH,CW) else al
        bl=cv2.GaussianBlur(rgb,(0,0),1);rgb=np.clip((rgb+(rgb-bl)*.7-20)*(1.08 if side else 1.18)+16,0,255)
        fr.append((rgb,al>.42))
    if not side:
        import tempfile;np.save(tempfile.gettempdir()+'/valedorn_poses.npy',np.stack(BIG))   # the same poses, larger, for the General
    import rig_heroes
    stage,*extra=getattr(rig_heroes,who)(SRC)      # frames 52 on: standing, wounded, gesture
    for group in extra:
        for C in group:
            q=cv2.resize(C,(CW,CH),interpolation=cv2.INTER_AREA);al=q[...,3]/255;rgb=q[...,:3]/np.maximum(al[...,None],1e-3);bl=cv2.GaussianBlur(rgb,(0,0),1);fr.append((np.clip((rgb+(rgb-bl)*.7-20)*(1.08 if side else 1.18)+16,0,255),al>.42))
    # small but precious colours, such as skin and flame, are given extra weight
    px=np.concatenate([r[m] for r,m in fr]);f=px.astype(int);skin=(f[:,0]>150)&(f[:,0]-f[:,2]>38)&(f[:,1]>95);fire=(f[:,2]-f[:,0]>45)&(f[:,2]>110)
    pale=(f.min(1)>105)&(f.max(1)-f.min(1)<34)
    if side: px=np.concatenate([px]+[px[skin]]*10+[px[fire]]*14+[px[pale]]*5)
    pal=palette(px,38 if side else 30);RW=(len(fr)+7)//8
    A=np.zeros((RW*CH,8*CW,3),np.float32);M=np.zeros((RW*CH,8*CW),bool)
    for i,(r,m) in enumerate(fr):
        r=snap(r,pal);edge=N.binary_dilation(m)&~m
        r[edge]=(16,11,20);m=m|edge
        y,x=i//8*CH,i%8*CW;A[y:y+CH,x:x+CW]=r;M[y:y+CH,x:x+CW]=m
    save(who,A,M.astype(float))

# ---- enemies and shrine: puppet frames sheared in whole pixel rows
V=load('visitors.png');CR=dict(pilgrim=(135,42,339,531,58),sister=(737,10,450,571,70),doctor=(111,590,461,649,86),shrine=(720,580,451,660,92))
for n,(x,y,w,h,H) in CR.items():
    rgb,al=shrink(V[y:y+h,x:x+w],H/h);bl=cv2.GaussianBlur(rgb,(0,0),1);rgb=np.clip(rgb+(rgb-bl)*.7,0,255);m=al>.42
    pal=palette(rgb[m],28);rgb=snap(rgb,pal);e=N.binary_dilation(np.pad(m,1))
    R=np.pad(rgb,((1,1),(1,1),(0,0)));m0=np.pad(m,1);R[e&~m0]=(14,10,18);m=e;h0,w0=m.shape
    if n=='shrine': save(n,R,m.astype(float));continue
    cw,ch=w0+44,h0+12;frames=[]
    def pose(lean,sway,ph,squash=0,crouch=0):
        a=np.zeros((ch,cw,3),np.float32);b=np.zeros((ch,cw))
        for r in range(h0):
            t=1-r/h0;dx=lean*t*t+sway*np.sin(ph+r*.13)*(np.clip((r/h0-.35)*1.6,0,1) if n=='sister' else np.sin(np.pi*t)*.8)
            yy=ch-h0+r+round(crouch*t)-(2 if n=='sister' else 0);xx=22+round(dx)
            if 0<=yy<ch: a[yy,xx:xx+w0]=np.where(m[r][:,None],R[r],a[yy,xx:xx+w0]);b[yy,xx:xx+w0]=np.maximum(b[yy,xx:xx+w0],m[r])
        frames.append((a,b))
    for i in range(8): pose(0,2.2 if n=='sister' else 1.2,i*np.pi/4,0,1 if i in(2,3,6,7) else 0)
    # sprites face left; negative lean moves the head towards the target
    for q in [(5,1,0,0,2),(9,1,1,0,3),(-7,1,2,0,1),(-12,1,3,0,3),(6,2,1,0,4),(3,1,0,0,8)]: pose(*q)
    A=np.concatenate([f[0] for f in frames],1);B=np.concatenate([f[1] for f in frames],1);save(n,A,B);print(n,cw,ch,len(frames))

# ---- masonry
def strip(f,y0,y1,s,name,x0=14,x1=1240,wrap=24,n=26,shade=1,tint=(1,1,1)):
    a=load(f)[y0:y1,x0:x1];a[...,:3]*=np.array(tint)*shade;rgb,al=shrink(a,s);w=rgb.shape[1]
    # blend the ends so that the strip repeats
    k=np.linspace(0,1,wrap)[None,:,None];rgb[:,:wrap]=rgb[:,:wrap]*k+rgb[:,w-wrap:]*(1-k);al[:,:wrap]=np.where(k[...,0]>.5,al[:,:wrap],al[:,w-wrap:])
    rgb,al=rgb[:,:w-wrap],al[:,:w-wrap];m=al>.4;rgb=snap(rgb.clip(0,255),palette(rgb[m].clip(0,255),n));save(name,rgb,m.astype(float),bulge=2,detail=.06);print(name,rgb.shape)
strip('masonry.png',158,286,.36,'cap_chapel');strip('terrain.png',83,303,.34,'cap_sanctuary');strip('terrain.png',663,884,.34,'cap_roots')
strip('terrain.png',965,1222,.34,'cap_cathedral',shade=.85);strip('masonry.png',476,580,.3,'plank')
strip('masonry.png',747,890,.3,'rail');strip('masonry.png',1059,1182,.34,'leaves')
strip('masonry.png',476,580,.3,'plank_gold',tint=(1.2,.98,.72));strip('masonry.png',476,580,.3,'plank_ice',tint=(.62,1.0,1.4))
rng=np.random.default_rng(4)
def body(name,cols,W=240,H=120):
    """dressed stone in uneven courses"""
    hgt=np.zeros((H,W),np.float32);tone=np.zeros((H,W),np.float32);y=0
    for rh in [14,11,15,10,14,12,16,13,15]:
        rh=min(rh,H-y);x=-int(rng.integers(0,20));xs=[];tot=0
        while tot<W: q=int(rng.integers(16,38));q=min(q,W-tot);q=q if W-tot-q>12 or W-tot==q else W-tot;xs.append(q);tot+=q
        for q in xs:
            yy,xx=np.mgrid[0:rh,0:q];d=np.minimum.reduce([yy,xx,rh-1-yy,q-1-xx]).astype(float)
            cx=(np.arange(q)+x)%W;b=np.clip(d,0,3);hgt[y:y+rh,cx]=b*1.2;t=rng.uniform(-.13,.13)
            tone[y:y+rh,cx]=np.where(d<1,-.55,t+np.where(yy<2,.16,0)-np.where(yy>rh-3,.12,0));x+=q
        y+=rh
    ns=cv2.GaussianBlur(np.tile(rng.normal(size=(H,W)).astype(np.float32),(3,3)),(0,0),2)[H:2*H,W:2*W];ns/=ns.std();fn=rng.normal(size=(H,W))
    hgt+=ns*.5;t=np.clip(.52+tone+ns*.07+fn*.035,0,1);pal=np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in cols],np.float32)
    rgb=pal[(t*(len(pal)-1)+.5).astype(int)];h=np.tile(hgt,(3,3));gx=cv2.Sobel(h,cv2.CV_32F,1,0)[H:2*H,W:2*W]/5;gy=cv2.Sobel(h,cv2.CV_32F,0,1)[H:2*H,W:2*W]/5
    v=np.dstack([-gx,gy,np.ones_like(gx)]);v/=np.linalg.norm(v,axis=2,keepdims=True)
    Image.fromarray(rgb.astype(np.uint8)).save(f'{OUT}/body_{name}.png');Image.fromarray(((v*.5+.5)*255).astype(np.uint8)).save(f'{OUT}/body_{name}_n.png')
body('chapel','14101c 1e1627 2a1e33 38273e 483247 5a3f4f 6d4e57'.split())
body('sanctuary','100f14 1b1a1f 28272b 36343a 454347 575455 6c6862'.split())
body('roots','0f0e0d 1a1713 272119 342b20 43372a 544636 685844'.split())
body('cathedral','12131b 1d2029 2a2e3a 3a3f4c 4c515e 636671 7f7f84'.split())

# ---- backdrops: living and dead versions, 836x470
nave,crypt,lands=load('nave.png'),load('crypt.png'),load('lands.png')
def quad(a,i): return a[(i//2)*471:(i//2)*471+470,(i%2)*836:(i%2)*836+836,:3]
def land(i):
    a=lands[(i//3)*418+3:(i//3)*418+415,(i%3)*418+3:(i%3)*418+415,:3];a=cv2.resize(a,(836,836),interpolation=cv2.INTER_CUBIC);return a[240:710]
def dead(a):
    l=a@np.array([.35,.5,.15],np.float32);l=l/255;c=np.dstack([l*70+l**3*150,l*150+l**3*90,l*185+l**2*60]);return c*.75+a*np.array([.12,.25,.3])
def back(name,a,b=None):
    for tag,q in (('living',a),('dead',dead(a) if b is None else b)):
        q=cv2.bilateralFilter(q.astype(np.float32),5,22,3);q=cv2.resize(cv2.resize(q,(627,352),interpolation=cv2.INTER_AREA),(836,470),interpolation=cv2.INTER_LINEAR) if 0 else q
        bl=cv2.GaussianBlur(q,(0,0),1.2);q=np.clip(q+(q-bl)*.6,0,255);pal=palette(q[::3,::3].reshape(-1,3),40);r=snap(q,pal,9)
        Image.fromarray(r.astype(np.uint8)).quantize(48,dither=0).save(f'{OUT}/bg_{name}_{tag}.png')
back('nave',quad(nave,0),quad(nave,2));back('bridge',quad(nave,1),quad(nave,3));back('reliquary',quad(crypt,0));back('belltower',quad(crypt,1));back('crypt',quad(crypt,2));back('vault',quad(crypt,3))
for i,n in enumerate(['abbey','tree','ward','citadel','fields','cathedral','eclipse','ossuary','viaduct']):
    if n in('tree','ward','cathedral','citadel','ossuary'): back(n,land(i))
