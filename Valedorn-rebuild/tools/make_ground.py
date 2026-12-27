"""Flagstones, broken edges and black earth. python3 make_ground.py <art folder>"""
import sys,numpy as np,cv2
from flat import *
O=sys.argv[1]+'/'
def stones(W,H,cw,ch,seed,flat=1.):
    """irregular slabs that repeat sideways: which slab each pixel is in"""
    r=np.random.default_rng(seed);pts=[];row=0;y=ch*.5
    while y<H+ch:
        n=round(W/cw);o=r.uniform(0,cw)
        for i in range(n): pts.append(((i*W/n+o+r.uniform(-.28,.28)*cw)%W,y+r.uniform(-.2,.2)*ch))
        y+=ch;row+=1
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);wob=noise(H,W,3,2,seed+5)*1.1;best=np.full((H,W),1e9,np.float32);sec=best.copy();idx=np.zeros((H,W),int)
    for i,(px,py) in enumerate(pts):
        dx=abs(xx-px);dx=np.minimum(dx,W-dx);d=np.maximum(dx/cw,abs(yy+wob*.6-py)/ch)*.62+np.sqrt((dx/cw)**2+((yy-py)/ch)**2)*.38
        n=d<best;sec=np.where(n,best,np.minimum(sec,d));idx=np.where(n,i,idx);best=np.where(n,d,best)
    return idx,(sec-best)*min(cw,ch)
def shade(idx,gap,seed,base=3,hi=1):
    """flat face, bright upper-left edge, dark lower-right edge, black joints"""
    r=np.random.default_rng(seed);H,W=idx.shape;t=base+np.array([r.choice([-1,0,0,0,1]) for _ in range(idx.max()+1)])[idx]
    up=np.roll(idx,1,0)!=idx;up[0]=True;up2=np.roll(idx,2,0)!=idx;up2[:2]=True;lf=np.roll(idx,1,1)!=idx;dn=np.roll(idx,-1,0)!=idx;dn2=np.roll(idx,-2,0)!=idx;dn3=np.roll(idx,-3,0)!=idx;rt=np.roll(idx,-1,1)!=idx;rt2=np.roll(idx,-2,1)!=idx
    t=np.where(dn2|dn3|rt2,t-1,t);t=np.where(up|up2,t+hi,t);t=np.where(up,t+hi,t);t=np.where(lf&~dn2,t+hi,t);t=np.where(dn|rt,0,t)
    return t
def ground(name,ramp,dark,seed):
    R=hexes(ramp);D=hexes(dark);W=480
    # ---- top: two courses of slabs, then loose stones hanging into the dark
    H=46;idx,gap=stones(W,H,26,12,seed);t=shade(idx,gap,seed)
    yy=np.arange(H)[:,None];rg=np.random.default_rng(seed+3);n=idx.max()+1
    cy=np.array([(np.where(idx==i)[0].mean() if (idx==i).any() else 99) for i in range(n)]);keep=np.array([1 if c<17 else (rg.random()<(.72 if c<27 else (.34 if c<38 else .1))) for c in cy])
    m=keep[idx]>0;lift=cv2.resize(np.random.default_rng(seed+8).integers(0,3,(1,W//9)).astype(np.float32),(W,1),interpolation=cv2.INTER_NEAREST)[0]
    m&=yy>=lift[None,:];first=(yy<=lift[None,:]+1)&m;t=np.where(first,5,t)
    t=t-np.clip((yy-13)//9,0,3);t=np.where(m&(t<1),1,t);t=np.where(m&(np.roll(m,-1,0)==0),1,t)
    t=t.clip(0,len(R)-1).astype(int);save(O+'cap_'+name,R[t],m,normal(t.astype(np.float32),2))
    # ---- sides and undersides
    for tag,(w,h,cw,ch) in dict(side=(20,480,13,15),under=(480,20,22,11)).items():
        if tag=='side': idx,gap=stones(h,w,15,11,seed+20);t=shade(idx,gap,seed+1,2).T;idx=idx.T
        else: idx,gap=stones(w,h,cw,ch,seed+30);t=shade(idx,gap,seed+2,1)
        n=idx.max()+1;dep=np.arange(w)[None,:] if tag=='side' else (h-1-np.arange(h))[:,None];dd=np.broadcast_to(dep,idx.shape);c=np.array([dd[idx==i].mean() if (idx==i).any() else 99 for i in range(n)])
        rr=np.random.default_rng(seed+9);keep=np.array([1 if q<7 else (rr.random()<.45 if q<13 else 0) for q in c]);m=keep[idx]>0;t=(t-(dd>8)).clip(1 if tag=='side' else 0,len(R)-1).astype(int);save(O+tag+'_'+name,R[t],m,normal(t.astype(np.float32),2))
    # ---- the mass behind: almost black, with a few old blocks showing
    W2,H2=240,120;t=np.zeros((H2,W2),int);r=np.random.default_rng(seed+40)
    for _ in range(9):
        x,y,w,h=r.integers(0,W2),r.integers(0,H2),r.integers(16,34),r.integers(8,13);t[y%H2,np.arange(x,x+w)%W2]=1;t[np.arange(y,y+h)%H2,x%W2]=1
    save(O+'body_'+name,D[t],None,np.dstack([np.zeros((H2,W2)),np.zeros((H2,W2)),np.ones((H2,W2))]))
if __name__=='__main__':
  ground('chapel','120d13 2a2028 49373c 6f5650 98796a c4a288 e6cda8','0d0a10 17121a',3)
  ground('sanctuary','0e0e11 24221f 443d31 6b5e45 948260 bfa97c e0cf9f','0c0c0f 16161a',14)
  ground('roots','0d0f0c 20241a 3b3f29 5c5b3a 81794e a99b67 cbbf8c','0a0c0a 141811',27)
  ground('cathedral','0e1017 222737 3e465b 616b80 8a95a3 b5bfc4 dde2dc','0b0c13 151824',41)
  ground('iron','0e0a0c 261a1d 43292a 66403a 8d5f4c b98a66 e0bd8c','0c090b 181013',52)
