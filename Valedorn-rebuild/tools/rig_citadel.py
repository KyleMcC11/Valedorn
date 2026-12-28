"""What the Headless General throws: his burning head, and the swords of his dead. python3 rig_citadel.py <v0.9.1 folder> <art folder>"""
import sys,numpy as np,cv2
from PIL import Image
SRC,O=sys.argv[1],sys.argv[2]+'/'
def gild(rgb):
    """black iron with gold where the light falls, and a cloak the colour of old blood"""
    g=rgb.mean(2,keepdims=True);sat=rgb.max(2,keepdims=True)-rgb.min(2,keepdims=True);red=(rgb[...,:1]-rgb[...,1:2]>38);grey=(sat<46)&~red
    dark=np.concatenate([g*.44+8,g*.36+6,g*.42+12],2);gold=np.concatenate([g*1.02,g*.74,g*.36],2);u=np.clip((g-150)/45,0,1);o=np.where(grey,dark*(1-u)+gold*u,rgb);return np.where(red,rgb*np.array([.74,.5,.6]),o)
# ---- his head, which he throws, and the blades that fall
def pix(a,w,h,n,name):
    r=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);al=r[...,3]/255;c=(r[...,:3]/np.maximum(al[...,None],1e-3)*1.1).clip(0,255);c=gild(c);m=np.pad(al>.45,1);c=np.pad(c,((1,1),(1,1),(0,0)));pal=np.array(Image.fromarray(c[m].astype(np.uint8)[None]).quantize(n,method=0,kmeans=2).getpalette()[:n*3],np.float32).reshape(-1,3);r=pal[((c[:,:,None]-pal[None,None])**2).sum(3).argmin(2)];e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;r[e]=(13,8,12);Image.fromarray(np.dstack([r,(m|e)*255]).astype(np.uint8)).save(O+name+'.png')
from rig import load,cut
Q=load(SRC+'/caelen-cels.png',(42,0,249,309));H=cut(Q,[(106,6),(152,6),(153,54),(140,50),(124,46),(108,40),(102,24)])[8:54,102:154];pix(H,20,18,12,'helm')
sw=np.zeros((150,40,4),np.uint8);k=[(38,26,34),(88,70,72),(150,128,112),(226,206,160)];
for y in range(0,112):
    w=min(8,(111-y)*.55+1)
    for x in range(int(20-w),int(20+w)+1): u=(x-20)/w; sw[149-y-0 if 0 else y+38 if 0 else (149-(111-y)),x]=(*k[3 if u<-.55 else (2 if u<-.05 else (1 if u<.75 else 0))],255)
sw=np.zeros((150,40,4),np.uint8)
for y in range(150):
    if y<14: w=3.2 if 3<y else 4.5;cset=[(74,42,22),(150,98,44),(214,164,82),(250,220,140)]
    elif y<34: w=2.6;cset=[(30,18,22),(62,36,36),(96,58,50),(120,80,62)]
    elif y<41: w=15-abs(y-37)*1.1;cset=[(74,42,22),(150,98,44),(214,164,82),(250,220,140)]
    else: w=min(7.5,(149-y)*.5+.6);cset=k
    for x in range(int(np.ceil(20-w)),int(20+w)+1): u=(x-20)/w;sw[y,x]=(*cset[3 if u<-.5 else (2 if u<0 else (1 if u<.7 else 0))],255)
m=sw[...,3]>0;e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;sw[e]=(13,8,12,255);Image.fromarray(sw).save(O+'greatsword.png')
