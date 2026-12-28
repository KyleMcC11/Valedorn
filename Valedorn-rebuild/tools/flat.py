"""Shared rules for the flat look: few tones, clean clusters of pixels, no dithering and no grain."""
import numpy as np,cv2
from PIL import Image
def hexes(s): return np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.float32)
def mode(idx,k=3,times=1,mask=None):
    """each pixel takes the commonest tone around it, so single stray pixels vanish"""
    n=int(idx.max())+1
    for _ in range(times):
        v=np.stack([cv2.boxFilter(((idx==i)&(mask if mask is not None else True)).astype(np.float32),-1,(k,k),normalize=False)+(idx==i)*.6 for i in range(n)]);idx=v.argmax(0)
    return idx
def noise(H,W,sx,sy,seed):
    r=np.random.default_rng(seed).normal(size=(H,W)).astype(np.float32)
    if max(sx,sy)>100:      # a brush wider than the wall: the same blur, done by frequencies, hundreds of times sooner
        g=lambda n,s_: np.exp(-2*(np.pi*np.fft.fftfreq(n)*s_)**2);p=np.fft.ifft2(np.fft.fft2(r)*g(H,sy)[:,None]*g(W,sx)[None,:]).real.astype(np.float32);return p/p.std()
    p=np.tile(r,(3,3));p=cv2.GaussianBlur(p,(0,0),sigmaX=sx,sigmaY=sy)[H:2*H,W:2*W];return p/p.std()
def save(path,rgb,m=None,nor=None):
    a=rgb if m is None else np.dstack([rgb,m*255]);Image.fromarray(a.clip(0,255).astype(np.uint8)).save(path+'.png')
    if nor is not None: Image.fromarray(np.dstack([(nor*.5+.5)*255]+([m*255] if m is not None else [])).clip(0,255).astype(np.uint8)).save(path+'_n.png')
def normal(h,k=1.):
    h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.2);x=cv2.Sobel(h,cv2.CV_32F,1,0)/8*k;y=cv2.Sobel(h,cv2.CV_32F,0,1)/8*k;n=np.dstack([-x,y,np.ones_like(x)]);return n/np.linalg.norm(n,axis=2,keepdims=True)
