"""Many small pictures packed tightly on one sheet, and movement made whole from a few poses.
A figure's json: foot, the size of its page, cells [x,y,w,h,left,top] (where each picture lies, and where it belonged on the page), anims {name:{start,count}}."""
import json,numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator,CubicSpline
def pack(out,name,frames,w,h,foot,anims,wide=2048,**more):
    """frames: (picture, normals) pairs, all of one size"""
    boxes=[];seen={}
    for i,(a,b) in enumerate(frames):
        y,x=np.nonzero(a[...,3]);y0,y1,x0,x1=(y.min(),y.max()+1,x.min(),x.max()+1) if len(y) else (0,1,0,1);k=a[y0:y1,x0:x1].tobytes()+bytes(str((x0,y0,x1,y1)),'ascii');boxes.append((i,y0,y1,x0,x1,seen.setdefault(k,i)))
        if len(y) and (y0==0 or x0==0 or x1==w): print(name,'touches the edge',i,[q for q,v in anims.items() if v['start']<=i<v['start']+v['count']])
    cells=[None]*len(frames);x=y=tall=0
    for i,y0,y1,x0,x1,first in sorted(boxes,key=lambda q:q[1]-q[2]):
        if first!=i: continue
        if x+x1-x0+2>wide: x=0;y+=tall;tall=0
        cells[i]=[int(v) for v in(x+1,y+1,x1-x0,y1-y0,x0,y0)];x+=x1-x0+2;tall=max(tall,y1-y0+2)
    S=np.zeros((y+tall,wide,4),np.uint8);N=S.copy()
    for i,y0,y1,x0,x1,first in boxes:
        if first!=i: cells[i]=cells[first];continue
        X,Y=cells[i][:2];S[Y:Y+y1-y0,X:X+x1-x0]=frames[i][0][y0:y1,x0:x1];N[Y:Y+y1-y0,X:X+x1-x0]=frames[i][1][y0:y1,x0:x1]
    Image.fromarray(S).save(f'{out}/{name}.png');Image.fromarray(N).save(f'{out}/{name}_n.png');json.dump(dict(w=w,h=h,foot=[int(v) for v in foot],cells=cells,anims=anims,**more),open(f'{out}/{name}.json','w'),separators=(',',':'));print(name,len(frames),'pictures',S.shape[1],'x',S.shape[0])
FLIP=('free','side','elbow','dep','legs','lamp_on','held','smear','who')      # these change at once
TURNS=('beat','turn','ph')                                       # these go round and round
def through(ps,at,ts,loop=False):
    """poses ps, reached at the moments `at`, joined by one curve; what it shows at the moments ts"""
    at=np.array(at,float);ts=np.array(ts,float);out=[{} for _ in ts];near=[int(np.abs(at-t).argmin()) for t in ts]
    for k in set().union(*ps):
        v=[p.get(k,next(q[k] for q in ps if k in q)) for p in ps]
        if k in FLIP or v[0] is None or isinstance(v[0],(bool,str)):
            for o,j in zip(out,near): o[k]=v[j]
            continue
        A=np.array(v,float)
        if loop and k in TURNS: d=A[1]-A[0];f=lambda t,a=A[0],d=d,s=at[1]-at[0]: a+d*t/s
        elif loop: f=CubicSpline(np.append(at,1.),np.concatenate([A,A[:1]]),bc_type='periodic')
        else: f=PchipInterpolator(at,A,extrapolate=True)
        for o,t in zip(out,ts): q=f(t);o[k]=tuple(q) if A.ndim>1 else float(q)
    return out
def loop(ps,n): return through(ps,np.arange(len(ps))/len(ps),np.arange(n)/n,True)
def soft(u,k=.75): return u-k*np.sin(2*np.pi*u)/(2*np.pi)          # leaves gently, arrives gently, never stops between
def flow(ps,n,k=.75): return through(ps,np.linspace(0,1,len(ps)),soft(np.linspace(0,1,n),k))
def gather(a,b,n):
    """drawing back for a blow: quickly most of the way, then slowly further, so that nothing ever stands still"""
    o=[]
    for u in np.linspace(0,1,n): s=1-(1-min(1,u/.55))**2.3;o.append(s*.94+.06*max(0,(u-.4)/.6)+(.05*max(0,(u-.55)/.45)))
    return through([a,b],[0,1],o)
def flinch(base,hit,n):
    """struck: thrown back at once, then slowly upright"""
    return through([hit,hit,base],[0,.12,1],[-.0 if i==0 else (i/(n-1.))**1.25*.86 for i in range(n)])
