"""Vaelith, the Mother of Mourning, as she appears in the story pictures. python3 make_mother.py <v0.9.1 folder> <art folder>"""
import sys,numpy as np,cv2
from PIL import Image
from flat import hexes,mode
P=np.array(Image.open(sys.argv[1]+'/visitors.png').convert('RGBA')).astype(np.float32)[8:568,744:1184];P[...,:3]*=P[...,3:]/255
h=112;w=round(P.shape[1]*h/P.shape[0]);q=cv2.resize(P,(w,h),interpolation=cv2.INTER_AREA);al=q[...,3]/255;rgb=q[...,:3]/np.maximum(al[...,None],1e-3);b=cv2.GaussianBlur(rgb,(0,0),1);rgb=(rgb+(rgb-b)*.9).clip(0,255);m=al>.45
W,H=170,150;C=np.zeros((H,W,4),np.uint8);x0,y0=52,H-h-4;hx,hy=x0+25,y0+13;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# behind her head: a wheel of thin blades, each hung with a scrap of light
d=np.hypot(xx-hx,yy-hy);a=np.arctan2(yy-hy,xx-hx);G=hexes('2a1a10 5a3b1c 9a6d2e d4a650 ffe9ac')
def lay(z,i): C[z]=np.concatenate([np.broadcast_to(G[i],(int(z.sum()),3)),np.full((int(z.sum()),1),255)],1).astype(np.uint8)
n=22;k=np.round(a/(2*np.pi/n));off=abs(a-k*2*np.pi/n)*d;l=np.where(k%2==0,34,26);lay((off<1.1)&(d>14)&(d<l),2);lay((off<.6)&(d>14)&(d<l),3);lay(abs(d-22)<1.1,2);lay(abs(d-17)<.9,3);lay((abs(d-l)<1.6)&(off<1.6),4)
L=rgb@np.array([.35,.5,.15],np.float32);fire=(rgb[...,2]-rgb[...,0]>70)&(rgb[...,1]>120)
robe=hexes('0b080f 17111c 2a1f30 443349 6a5266 9d8390 d9c6c2');bone=hexes('2a1f22 5a4744 8f7a6c c4b196 efe3c4');fl=hexes('8c4a18 d98a2c ffc65a fff2c0 ffffff')
i=mode(np.clip(L/185*6+.4,0,6).astype(int),3,1,m);o=robe[i];warm=(rgb[...,0]>rgb[...,2]-8)&(L>95);o=np.where(warm[...,None],bone[np.clip((L-60)/38,0,4).astype(int)],o);o=np.where(fire[...,None],fl[np.clip((L-90)/32,0,4).astype(int)],o)
e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;o[e]=(8,5,10);z=m|e
s=C[y0:y0+h,x0:x0+w];z=z[:, :s.shape[1]];s[z]=np.dstack([o,np.full((h,w),255)])[:, :s.shape[1]][z].astype(np.uint8)
# broken chains at her wrists
for cx in(x0+8,x0+30):
    for j in range(0,44,5): Y=y0+42+j;C[Y:Y+4,cx+(j//5%2)]=(*G[2],255);C[Y+1:Y+3,cx-1+(j//5%2)]=(*G[1],255);C[Y+1:Y+3,cx+1+(j//5%2)]=(*G[3],255)
Image.fromarray(C).save(sys.argv[2]+'/vaelith.png')
