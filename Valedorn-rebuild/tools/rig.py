"""Cut a painting into parts, pose them at full size, reduce every frame together to pixel art."""
import json,numpy as np,cv2
from PIL import Image
from math import sin,cos,pi
from atlas import pack,loop,flow
def load(path,box):
    a=np.array(Image.open(path).convert('RGBA')).astype(np.float32)[box[1]:box[3],box[0]:box[2]];a[...,:3]*=a[...,3:]/255;return a
def mask(shape,*polys):
    m=np.zeros(shape[:2],np.uint8)
    for p in polys: cv2.fillPoly(m,[np.array(p,np.int32)],255,cv2.LINE_AA)
    return m
def cut(P,*polys): return P*(mask(P.shape,*polys)[...,None]/255.)
def without(P,hide,fill=()):
    """the painting with parts taken off; inside `fill` areas the cloth behind them is guessed from its surroundings"""
    o=P.copy();h=mask(P.shape,*hide)>0;f=(mask(P.shape,*fill)>0) if fill else np.zeros(P.shape[:2],bool);f&=h
    o[h]=0
    if f.any():
        al=np.maximum(P[...,3:],1);rgb=(P[...,:3]/al*255).clip(0,255).astype(np.uint8);solid=(P[...,3]>200)
        q=cv2.inpaint(rgb,cv2.dilate((h|~solid).astype(np.uint8),np.ones((3,3),np.uint8)),5,cv2.INPAINT_TELEA);o[f]=np.dstack([q,np.full(P.shape[:2],255,np.uint8)]).astype(np.float32)[f]
    return o
def R(a,c): return np.vstack([cv2.getRotationMatrix2D((float(c[0]),float(c[1])),a,1),[0,0,1]])
def T(x,y): return np.array([[1,0,x],[0,1,y],[0,0,1.]])
def Z(k,c,ky=None): ky=ky or k;return T(*c)@np.diag([k,ky,1.])@T(-c[0],-c[1])
def warp(a,fx,fy=None):
    """move each pixel by fields fx, fy (in source pixels)"""
    H,W=a.shape[:2];y,x=np.mgrid[0:H,0:W].astype(np.float32);return cv2.remap(a,(x-fx).astype(np.float32),(y-(fy if fy is not None else 0)).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
def grid(a): return np.mgrid[0:a.shape[0],0:a.shape[1]].astype(np.float32)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
class Stage:
    def __init__(s,cw,ch,scale,at,foot): s.cw,s.ch,s.s=cw,ch,scale;s.W,s.H=round(cw/scale),round(ch/scale);s.o=T(at[0]/scale-foot[0],at[1]/scale-foot[1]);s.at=at;s.points=[]
    def new(s): return np.zeros((s.H,s.W,4),np.float32)
    def put(s,C,a,M=np.eye(3)): q=cv2.warpAffine(a,(s.o@M)[:2],(s.W,s.H),flags=cv2.INTER_LINEAR);k=q[...,3:]/255;C[:]=C*(1-k)+q
    def smear(s,C,a,Ms,tone=(236,226,204)):
        A=s.new()
        for i,M in enumerate(Ms): q=cv2.warpAffine(a,(s.o@M)[:2],(s.W,s.H));k=q[...,3:]/255;c=np.array([*tone,255],np.float32)*(.6+.4*i/len(Ms));c[3]=255;A[:]=A*(1-k)+c*k
        C[:]=np.where(A[...,3:]>128,A,C)
    def floor(s,C,y): C[int(s.o[1,2]+y):]=0;return C
    def small(s,C,sharp=.75):
        q=cv2.resize(C,(s.cw,s.ch),interpolation=cv2.INTER_AREA);al=q[...,3]/255;rgb=q[...,:3]/np.maximum(al[...,None],1e-3);b=cv2.GaussianBlur(rgb,(0,0),1);return np.clip((rgb+(rgb-b)*sharp)*1.1+4,0,255),al>.45
def said(f):
    """remember how a figure was posed, and draw it later"""
    import inspect;d={k:v.default for k,v in inspect.signature(f).parameters.items()};return lambda **q:{**d,**q}
def dense(anims,draw,more,loops=('idle','walk','whirl','breathe','unfurl','kneel')):
    """many pictures from few poses"""
    o={}
    for k,(fps,ps) in anims.items():
        n=more.get(k,len(ps)*2)
        if k=='hurt': ps=ps+[anims['idle'][1][0]]
        if k=='strike' and ps[0].get('smear') is None: ps=flow([anims['windup'][1][-1],ps[0]],4,.0)[1:-1]+ps
        o[k]=(fps,[draw(**p) for p in (loop(ps,n) if k in loops else flow(ps,n,.0))])
    w=loop(anims['walk'][1],4)
    for q in range(4): o['set'+(str(q) if q else '')]=(0,[draw(**p) for p in flow([w[q],anims['idle'][1][0]],6)])
    return o
def sheet(out,name,stage,anims,colors=30,cols=8):
    small=[];info={}
    for k,(fps,fr) in anims.items(): info[k]=dict(start=len(small),count=len(fr),fps=fps);small+=[stage.small(c) for c in fr]
    n=len(small);px=np.concatenate([r[m] for r,m in small]).astype(np.uint8);pal=np.array(Image.fromarray(px[None]).quantize(colors,method=0,kmeans=2).getpalette()[:colors*3],np.float32).reshape(-1,3)
    CW,CH=stage.cw,stage.ch;out_=[]
    for i,(r,m) in enumerate(small):
        c,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
        for j in range(1,c):
            if st[j,4]<5: m[l==j]=False
        f=((r[:,:,None]-pal[None,None])**2*np.array([1,1.3,.8])).sum(3).argmin(2);r=pal[f];e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;r[e]=(13,9,16);a=m|e
        S=np.dstack([r,a*255]).astype(np.uint8)
        h=np.sqrt(np.minimum(cv2.distanceTransform(a.astype(np.uint8),cv2.DIST_L2,3),10))*1.3+r.mean(2)*.035;h=cv2.GaussianBlur(h.astype(np.float32),(0,0),.7);gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0)/4,cv2.Sobel(h,cv2.CV_32F,0,1)/4;v=np.dstack([-gx,gy,np.ones_like(gx)]);v/=np.linalg.norm(v,axis=2,keepdims=True);out_.append((S,np.dstack([(v*.5+.5)*255,a*255]).astype(np.uint8)))
    pack(out,name,out_,CW,CH,stage.at,info,**(dict(points=stage.points) if stage.points else {}))
