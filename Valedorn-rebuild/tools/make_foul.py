"""The Doctor's belongings: his lantern off its hook, his crows, the ribs he raises. python3 make_foul.py <v0.9.1 folder> <art folder>"""
import sys,numpy as np,cv2
from PIL import Image
from rig import load,cut
O=sys.argv[2]+'/'
def pix(a,w,h,n,name):
    q=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);al=q[...,3]/255;c=(q[...,:3]/np.maximum(al[...,None],1e-3)*1.12).clip(0,255);m=al>.45;m=np.pad(m,1);c=np.pad(c,((1,1),(1,1),(0,0)))
    pal=np.array(Image.fromarray(c[m].astype(np.uint8)[None]).quantize(n,method=0,kmeans=2).getpalette()[:n*3],np.float32).reshape(-1,3);i=((c[:,:,None]-pal[None,None])**2).sum(3).argmin(2);r=pal[i];e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;r[e]=(13,9,16)
    Image.fromarray(np.dstack([r,(m|e)*255]).astype(np.uint8)).save(O+name+'.png')
P=load(sys.argv[1]+'/visitors.png',(111,590,572,1239));L=cut(P,[(26,246),(80,246),(94,300),(92,386),(54,420),(10,386),(12,300)])[244:422,8:98];pix(L,16,31,12,'lamp')
# a crow in five beats of the wing, looking left
K,D,M,Hi,B,E=(10,8,14),(24,22,32),(44,44,60),(84,88,108),(196,148,62),(214,60,48)
W,H=34,30;S=np.zeros((H,W*5,4),np.uint8)
def poly(im,pts,c): cv2.fillPoly(im,[np.array(pts,np.int32)],(*c,255))
for k,t in enumerate((-1,-.45,.25,.8,.2)):
    im=np.zeros((H,W,4),np.uint8);y=16-round(t*1.5);tip=y-round(-t*13)
    poly(im,[(19,y-2),(31,y-3),(33,y+1),(30,y+2),(19,y+3)],D)                      # tail
    poly(im,[(15,y-2),(23,tip-2 if t<0 else tip-1),(29,tip+(1 if t<0 else -1)),(24,y+1)],K)   # far wing
    cv2.ellipse(im,(14,y),(8,4),6,0,360,(*D,255),-1);cv2.ellipse(im,(7,y-2),(3,3),0,0,360,(*D,255),-1);poly(im,[(0,y-1),(5,y-3),(5,y)],B);im[y-3,6]=(*E,255)
    poly(im,[(10,y-1),(16,tip),(20,tip+(2 if t<0 else -2)),(26,tip+(5 if t<0 else -4)),(20,y+1)],M);cv2.line(im,(10,y-1),(16,tip),(*Hi,255),1);poly(im,[(14,y),(20,(y+tip)//2),(20,y+1)],D)
    m=im[...,3]>0;e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;im[e]=(*K,255);S[:,k*W:k*W+W]=im
Image.fromarray(S).save(O+'crow.png')
# ribs: a curved bone, lit from the left, three of them different
R=np.zeros((76,40*3,4),np.uint8);C=[(38,28,30),(98,82,70),(158,138,108),(208,190,150),(240,228,196)]
for k,(bend,top,th) in enumerate(((13,6,5.4),(-10,18,4.8),(17,30,4.4))):
    h=np.zeros((76,40),np.float32)
    for i in range(400):
        u=i/399;y=75-u*(75-top);x=20-bend*.35+bend*np.sin(u*2.2)*.9;r=th*(1-u**2.2*.86)+(1.2 if abs(u-.42)<.03 else 0)
        for dy in range(-7,8):
            for dx in range(-7,8):
                v=r*r-dx*dx-dy*dy;X,Y=int(x+dx),int(y+dy)
                if v>=0 and 0<=X<40 and 0<=Y<76: h[Y,X]=max(h[Y,X],v**.5+.01)
    m=h>0;gx=cv2.Sobel(h,cv2.CV_32F,1,0)/8;gy=cv2.Sobel(h,cv2.CV_32F,0,1)/8;t=np.clip(2.3+gx*1.9+gy*.7,1,4).round().astype(int);im=np.dstack([np.array(C)[t],m*255]).astype(np.uint8);e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;im[e]=(13,9,16,255);R[:,k*40:k*40+40]=im
Image.fromarray(R).save(O+'ribs.png')
# a vial
from PIL import ImageDraw
v=Image.new('RGBA',(12,18));d=ImageDraw.Draw(v);d.rounded_rectangle([1,5,10,17],2,fill='#0d0910');d.rectangle([2,8,9,16],fill='#6f9427');d.rectangle([2,8,9,9],fill='#a3bf45');d.rectangle([3,7,3,15],fill='#e4f29a');d.rectangle([2,6,9,7],fill='#55606a');d.rectangle([3,0,8,5],fill='#0d0910');d.rectangle([4,1,7,4],fill='#8a5a34');d.rectangle([4,1,5,4],fill='#b07c46');v.save(O+'vial.png')
# the miasma: ragged curls in four tones, each tone on its own row so that neighbouring puffs melt into one cloud
FW,FH,N=64,48,8;M=np.zeros((FH*4,FW*N,4),np.uint8);T=[(38,48,26),(70,92,36),(116,142,52),(182,196,98)];rg=np.random.default_rng(5)
base=[cv2.GaussianBlur(rg.normal(size=(FH*3,FW*3)).astype(np.float32),(0,0),q) for q in (5.5,2.6)];base=[b/b.std() for b in base];yy,xx=np.mgrid[0:FH,0:FW].astype(np.float32)
for k in range(N):
    g=np.sin(np.pi*(k+1.2)/(N+1.4))**.7;x=xx-FW/2;y=yy-FH/2-3;r=np.sqrt((x/27)**2+(y/19)**2);an=np.arctan2(y,x);sw=an+r*1.9+k*.5
    u=(FW*1.4+np.cos(sw)*r*26).astype(np.float32);w=(FH*1.4+np.sin(sw)*r*20+k*2).astype(np.float32);n=cv2.remap(base[0],u,w,cv2.INTER_LINEAR)*.62+cv2.remap(base[1],u,w,cv2.INTER_LINEAR)*.36
    f=g*1.12-r+n*.24
    for j,(lo,sh) in enumerate(((0,0),(.13,0),(.36,-3),(.6,-6))):
        q=np.roll(f,sh,0)-(np.clip((y+4)/22,0,1)*.32*j);m=(q>lo).astype(np.uint8);m=cv2.medianBlur(m,3)>0
        M[j*FH:j*FH+FH,k*FW:k*FW+FW]=np.dstack([np.full((FH,FW,3),T[j],np.uint8),m*255])
Image.fromarray(M).save(O+'miasma.png')
