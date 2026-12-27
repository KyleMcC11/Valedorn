"""Cuts the painted Hollow Pilgrim into parts, poses them at full size, then reduces each frame to pixel art.
Usage: python3 rig_pilgrim.py <v0.9.1 folder> <art folder>"""
import sys,json,numpy as np,cv2
from PIL import Image
from math import sin,cos,pi
SRC,OUT=sys.argv[1],sys.argv[2]
P=np.array(Image.open(SRC+'/visitors.png').convert('RGBA'))[42:573,135:474].astype(np.float32)
P[...,:3]*=P[...,3:]/255                                   # premultiplied
CW,CH,S=112,84,.122;W,H=round(CW/S),round(CH/S);OX,OY=round(56/S)-190,H-round(4/S)-518
def cut(poly):
    m=np.zeros(P.shape[:2],np.uint8);cv2.fillPoly(m,[np.array(poly,np.int32)],255,cv2.LINE_AA);return P*(m[...,None]/255.)
HEAD=[(30,60),(60,25),(105,3),(146,22),(142,48),(128,62),(138,100),(130,150),(112,150),(98,192),(60,168),(30,122)]
ARM=[(112,243),(144,240),(144,262),(127,288),(134,300),(120,328),(100,346),(92,352),(62,350),(45,395),(84,452),(80,460),(6,450),(6,325),(78,322),(86,290),(106,262)]
SLEEVE=[(104,216),(122,190),(140,184),(164,196),(165,250),(156,274),(140,252),(104,254)]
PACK=[(196,28),(330,28),(335,185),(300,186),(262,120),(236,84),(200,62)]
FOOT=[(60,436),(172,436),(172,528),(60,528)];HEEL=[(218,446),(308,446),(308,524),(218,524)]
blade_px=P[322:].copy();l=blade_px[...,:3].mean(2,keepdims=True);P2=P.copy();k=(np.arange(339)[None,:,None]<98)&(np.arange(531)[322:,None,None]<462)
P2[322:]=np.where(k,np.dstack([np.minimum(blade_px[...,:3]*np.array([1.45,1.4,1.45])+l*.35,blade_px[...,3:]),blade_px[...,3:]]),blade_px);P=P2.astype(np.float32)
head,arm,sleeve,pack=cut(HEAD),cut(ARM),cut(SLEEVE),cut(PACK)
def leg(poly,x0,x1,y):          # carry the shin up under the robe
    a=cut(poly);strip=P[y:y+14,x0:x1]
    for k in range(6): a[y-14*(k+1):y-14*k,x0:x1]=strip[::1 if k%2 else -1]
    return a
foot,heel=leg(FOOT,132,160,452),leg(HEEL,258,284,462)
heel[...,:3]*=.72
# the body: everything else, with the places behind the head and arm filled by dark cloth
body=P.copy();m=np.zeros(P.shape[:2],np.uint8)
for q in (ARM,FOOT,HEEL): cv2.fillPoly(m,[np.array(q,np.int32)],255)
body[m>0]=0;pm=np.zeros_like(m);cv2.fillPoly(pm,[np.array([(228,24),(335,24),(335,190),(312,190),(268,122),(240,82),(214,66)],np.int32)],255);body[pm>0]=0
hm=np.zeros_like(m);cv2.fillPoly(hm,[np.array(HEAD,np.int32)],255);keep=(hm>0);xx=np.arange(339)[None,:];yy=np.arange(531)[:,None]
gone=keep&((xx<104)|(yy<40)|((xx<118)&(yy>150)));body[gone]=0;k=keep&~gone;body[k]*=np.array([.42,.36,.42,1])
hem=np.zeros_like(m);cv2.fillPoly(hem,[np.array([(118,250),(150,250),(150,470),(118,470)],np.int32)],1)
def R(a,c): return np.vstack([cv2.getRotationMatrix2D(c,a,1),[0,0,1]])
def T(x,y): return np.array([[1,0,x],[0,1,y],[0,0,1.]])
def put(C,part,M,shade=1):
    a=cv2.warpAffine(part,(T(OX,OY)@M)[:2],(W,H),flags=cv2.INTER_LINEAR);k=a[...,3:]/255
    if shade!=1: a[...,:3]*=shade
    C[:]=C*(1-k)+a
def robe(down,ph,amp,drag):
    """sway below the belt, and fold up as he sinks"""
    y,x=np.mgrid[0:531,0:339].astype(np.float32);top=300.;ln=195.;d=min(down,150)
    sy=np.where(y>top,top+(y-top)*ln/(ln-d),y);t=np.clip((sy-240)/250,0,1);sx=x-(amp*np.sin(ph-sy/48.)*t+drag*t*t)
    return cv2.remap(body,sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
def frame(dx=0,dy=0,lean=0,head_a=0,sh=0,el=0,pk=0,f=(0,0,0),b=(0,0,0),ph=0,amp=5,drag=0,fall=0,legs=True,smear=None,sink=0):
    C=np.zeros((H,W,4),np.float32);hip=(200,430)
    G=R(fall,(150,512)) if fall else np.eye(3)
    B=G@T(dx,dy+sink)@R(lean,hip)
    put(C,pack,B@R(pk,(222,92)))
    if legs:
        put(C,heel,G@T(dx+b[0],-b[1])@R(b[2],(272,470)));put(C,foot,G@T(dx+f[0],-f[1])@R(f[2],(150,470)))
    put(C,robe(sink,ph,amp,drag),B);put(C,head,B@R(head_a,(128,108)))
    Sh=B@R(sh,(146,196))
    if smear:                    # the blade's path, solid and pale, for the two fastest frames
        A=np.zeros_like(C);n=44
        for i in range(n):
            e=smear[1]+(el-smear[1])*i/n;s0=smear[0]+(sh-smear[0])*i/n;Q=np.zeros_like(C);blade=arm.copy();blade[:338]=0
            put(Q,blade,B@R(s0,(146,196))@R(e,(132,246)));k=Q[...,3:]/255;tone=np.array([226,214,190,255],np.float32)*(.55+.45*i/n);tone[3]=255;A[:]=A*(1-k)+tone*k
        C[:]=np.where(A[...,3:]>128,A,C)
    put(C,arm,Sh@R(el,(132,246)));put(C,sleeve,Sh)
    C[OY+530:]=0          # nothing sinks into the floor
    return C
def step(t,back=False):
    """foot path: 60% on the ground sliding back, 40% swinging forward. Offsets from the painted stance."""
    t%=1;R0=128
    if t<.6: x,l,a=R0*t/.6,0,(-10*(t/.6-.7)/.3 if t>.42 else 0)
    else: u=(t-.6)/.4;s=u*u*(3-2*u);x,l,a=R0*(1-s),34*sin(pi*u),-22*(1-u)+12*u*(1 if u>.6 else 0)
    return (x-(R0 if back else 0),l,a)
A={}
A['idle']=(8,6,[frame(dy=4+4*sin(i/8*2*pi),head_a=2*sin(i/8*2*pi-.8),sh=1.5*sin(i/8*2*pi-1),el=2*sin(i/8*2*pi-1.4),pk=1.2*sin(i/8*2*pi-1),ph=i/8*2*pi,amp=4) for i in range(8)])
w=[]
for i in range(12):
    t=i/12;c=cos(4*pi*t);w.append(frame(dy=5+6*c,lean=3+1.5*cos(4*pi*t-.6),head_a=3*cos(4*pi*t-1.3),sh=9*sin(2*pi*t),el=10*sin(2*pi*t-.7),pk=3.5*cos(4*pi*t-1.4),f=step(t),b=step(t+.5,True),ph=2*pi*t*2,amp=8,drag=10*cos(4*pi*t-1)))
A['walk']=(12,13,w)
wu=[(0,2,0,0,0),(.3,-3,-22,-30,2),(.65,-7,-52,-72,5),(.9,-10,-74,-104,7),(1,-11,-80,-114,8),(1,-11.5,-83,-118,8)]
A['windup']=(6,0,[frame(dx=18*a,dy=4+10*a,sink=16*a,lean=l,head_a=6*a,sh=s,el=e,pk=-p,drag=-12*a,ph=i,b=(14*a,0,0)) for i,(a,l,s,e,p) in enumerate(wu)])
A['strike']=(5,0,[frame(dx=-20,dy=2,lean=4,head_a=0,sh=-46,el=-66,pk=4,drag=18,f=(-14,16,-8),b=(30,0,-6),smear=(-83,-118)),
 frame(dx=-58,dy=10,sink=10,lean=17,head_a=-6,sh=-12,el=-26,pk=9,drag=34,f=(-34,0,0),b=(30,0,-10),smear=(-50,-76)),
 frame(dx=-64,dy=12,sink=14,lean=20,head_a=-8,sh=-4,el=-17,pk=10,drag=30,f=(-36,0,0),b=(32,0,-12)),
 frame(dx=-64,dy=12,sink=14,lean=20,head_a=-8,sh=-2,el=-14,pk=6,drag=16,f=(-36,0,0),b=(32,0,-12)),
 frame(dx=-62,dy=12,sink=12,lean=18,head_a=-6,sh=-4,el=-15,pk=2,drag=6,f=(-36,0,0),b=(30,0,-10))])
A['recover']=(5,0,[frame(dx=-56*(1-u),dy=10*(1-u)+4,sink=12*(1-u),lean=17*(1-u)+2*u,head_a=-6*(1-u),sh=-4*(1-u),el=-14*(1-u),f=(-36*(1-u),0,0),b=(30*(1-u),6*sin(pi*u),0),drag=-8*sin(pi*u),ph=u*4) for u in (0,.25,.5,.75,.95)])
A['hurt']=(2,0,[frame(dx=26,lean=-13,head_a=14,sh=-26,el=-34,pk=-8,drag=-26,f=(4,8,10)),frame(dx=16,lean=-7,head_a=7,sh=-12,el=-14,pk=5,drag=-10)])
# stunned: down on his knees, swaying, open to the finishing blow
A['kneel']=(8,7,[frame(dx=8,sink=96,lean=9+2.5*sin(i/8*2*pi),head_a=-15-4*sin(i/8*2*pi-1),sh=-18+3*sin(i/8*2*pi),el=-34,pk=5+2*sin(i/8*2*pi-1),legs=False,ph=i/8*2*pi,amp=4) for i in range(8)])
A['impaled']=(3,0,[frame(dx=-6,sink=112,lean=-6,head_a=24,sh=-30,el=-40,pk=-8,legs=False),frame(dx=0,sink=116,lean=-2,head_a=17,sh=-18,el=-22,pk=-3,legs=False),frame(dx=2,sink=118,lean=3,head_a=5,sh=-20,el=-30,pk=2,legs=False)])
d=[]
for i in range(12):
    u=i/11
    if i<4: v=(i+1)/4;d.append(frame(dx=14*v,sink=108*v,lean=-6*(1-v)+6*v,head_a=12*(1-v)-10*v,sh=-34*(1-v)-18*v,el=-40*(1-v)-32*v,legs=False,drag=-10*(1-v),pk=-5+8*v))
    else:
        v=(i-3)/6 if i<9 else 1;bounce={9:-5,10:2}.get(i,0);v=min(1,v)**1.8
        d.append(frame(dx=14-6*v,sink=108,lean=6+14*v,head_a=-10-14*v,sh=-18-22*v,el=-32-26*v,pk=3+14*v+bounce,fall=44*v+bounce*.6,legs=False,dy=8*v))
A['death']=(12,0,d)
# ---- reduce every frame together so that one palette serves them all
small=[];info={};n=0
for k,(c,fps,fr) in A.items():
    info[k]=dict(start=n,count=c,fps=fps);n+=c
    for C in fr:
        s=cv2.resize(C,(CW,CH),interpolation=cv2.INTER_AREA);al=s[...,3]/255;rgb=s[...,:3]/np.maximum(al[...,None],1e-3)
        bl=cv2.GaussianBlur(rgb,(0,0),1);rgb=np.clip((rgb+(rgb-bl)*.75)*1.1+4,0,255);small.append((rgb,al>.45))
px=np.concatenate([r[m] for r,m in small]).astype(np.uint8);q=Image.fromarray(px[None]).quantize(30,method=0,kmeans=2);pal=np.array(q.getpalette()[:90],np.float32).reshape(-1,3)
COLS=8;rows=(n+COLS-1)//COLS;sheet=np.zeros((rows*CH,COLS*CW,4),np.uint8);nor=np.zeros_like(sheet)
for i,(r,m) in enumerate(small):
    # drop lone specks, then outline
    c,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
    for j in range(1,c):
        if st[j,4]<5: m[l==j]=False
    f=((r[:,:,None]-pal[None,None])**2*np.array([1,1.3,.8])).sum(3).argmin(2);r=pal[f]
    e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;r[e]=(13,9,16);a=m|e
    y,x=i//COLS*CH,i%COLS*CW;sheet[y:y+CH,x:x+CW]=np.dstack([r,a*255])
    h=np.sqrt(np.minimum(cv2.distanceTransform(a.astype(np.uint8),cv2.DIST_L2,3),10))*1.3+r.mean(2)*.035;h=cv2.GaussianBlur(h.astype(np.float32),(0,0),.7)
    gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0)/4,cv2.Sobel(h,cv2.CV_32F,0,1)/4;v=np.dstack([-gx,gy,np.ones_like(gx)]);v/=np.linalg.norm(v,axis=2,keepdims=True)
    nor[y:y+CH,x:x+CW]=np.dstack([(v*.5+.5)*255,a*255])
    if a[0].any() or a[:,0].any() or a[:,-1].any(): print('touches the edge: frame',i)
Image.fromarray(sheet).save(OUT+'/pilgrim.png');Image.fromarray(nor).save(OUT+'/pilgrim_n.png')
json.dump(dict(w=CW,h=CH,cols=COLS,rows=rows,foot=[56,80],anims=info),open(OUT+'/pilgrim.json','w'));print(n,'frames',info)
