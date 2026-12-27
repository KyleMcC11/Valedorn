"""The garrison of the Crimson Citadel. python3 rig_citadel.py <v0.9.1 folder> <art folder>  (after convert_art.py and rig_sister.py)
The Headless General is Caelen's armour, larger, blackened and gilded, with nothing above the collar."""
import sys,json,tempfile,numpy as np,cv2
from PIL import Image
import rig_heroes
SRC,O=sys.argv[1],sys.argv[2]+'/'
HEAD={8:(60,57),9:(52,36),10:(59,49),11:(61,51),14:(34,36),15:(66,54),16:(62,36),17:(62,38),18:(63,37),19:(63,35),20:(62,36),21:(62,38),22:(62,35),23:(63,33),28:(62,56),29:(63,45),30:(62,41),31:(56,43),32:(63,50),33:(49,44),34:(51,36),35:(59,56),36:(53,33),37:(56,33),38:(54,33),39:(53,33),40:(45,40),41:(50,35),42:(66,42),43:(65,47),44:(66,37),45:(61,35),46:(59,36),47:(59,38),48:(51,34),49:(60,36),50:(44,37),51:(60,42)}
P=np.load(tempfile.gettempdir()+'/valedorn_poses.npy');K=1.55
def gild(rgb):
    """black iron with gold where the light falls, and a cloak the colour of old blood"""
    g=rgb.mean(2,keepdims=True);sat=rgb.max(2,keepdims=True)-rgb.min(2,keepdims=True);red=(rgb[...,:1]-rgb[...,1:2]>38);grey=(sat<46)&~red
    dark=np.concatenate([g*.44+8,g*.36+6,g*.42+12],2);gold=np.concatenate([g*1.02,g*.74,g*.36],2);u=np.clip((g-150)/45,0,1);o=np.where(grey,dark*(1-u)+gold*u,rgb);return np.where(red,rgb*np.array([.74,.5,.6]),o)
cells=[];pts=[];CX,CY,CW,CH=52,8,190,154
def add(C,neck):
    al=C[...,3]/255;rgb=C[...,:3]/np.maximum(al[...,None],1e-3);b=cv2.GaussianBlur(rgb,(0,0),1);rgb=gild(np.clip((rgb+(rgb-b)*.8-14)*1.16+12,0,255));m=al>.45
    cells.append((rgb[CY:CY+CH,CX:CX+CW][:,::-1],m[CY:CY+CH,CX:CX+CW][:,::-1]));pts.append([round(CW-1-(neck[0]-CX),1),round(neck[1]-CY,1)])
S,idle,tired,_=rig_heroes.caelen(SRC,K,False)
for i,C in enumerate(idle+tired): add(cv2.resize(C,(273,174),interpolation=cv2.INTER_AREA),S.points[i])
yy,xx=np.mgrid[0:174,0:273]
for f in range(52):
    C=P[f].copy()
    if f in HEAD:
        x,y=(HEAD[f][0]+30)*K,(HEAD[f][1]+10)*K
        if f not in(9,34): cut=((xx-x)**2+((yy-y)*1.0)**2<11.5**2)&(yy<y+6);C[cut]=0;n,l,st,_=cv2.connectedComponentsWithStats((C[...,3]>110).astype(np.uint8));[C.__setitem__(l==j,0) for j in range(1,n) if st[j,4]<30]
        add(C,(x-1,y+4))
    else: add(C,(82*K,40*K))
B=22   # the painted poses begin here
def write(name,cells,cw,ch,foot,anims,pts=None,colors=26,cols=8,extra=None):
    px=np.concatenate([r[m] for r,m in cells]).clip(0,255).astype(np.uint8);pal=np.array(Image.fromarray(px[None]).quantize(colors,method=0,kmeans=2).getpalette()[:colors*3],np.float32).reshape(-1,3);n=len(cells);rows=(n+cols-1)//cols;A=np.zeros((rows*ch,cols*cw,4),np.uint8);N=np.zeros_like(A)
    for i,(r,m) in enumerate(cells):
        t=((r[:,:,None]-pal[None,None])**2*np.array([1,1.3,.8])).sum(3).argmin(2);r=pal[t];e=(cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m;r[e]=(13,8,12);a=m|e;y,x=i//cols*ch,i%cols*cw;A[y:y+ch,x:x+cw]=np.dstack([r,a*255])
        h=np.sqrt(np.minimum(cv2.distanceTransform(a.astype(np.uint8),cv2.DIST_L2,3),10))*1.3+r.mean(2)*.03;h=cv2.GaussianBlur(h.astype(np.float32),(0,0),.7);gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0)/4,cv2.Sobel(h,cv2.CV_32F,0,1)/4;v=np.dstack([-gx,gy,np.ones_like(gx)]);v/=np.linalg.norm(v,axis=2,keepdims=True);N[y:y+ch,x:x+cw]=np.dstack([(v*.5+.5)*255,a*255])
    Image.fromarray(A).save(O+name+'.png');Image.fromarray(N).save(O+name+'_n.png');j=dict(w=cw,h=ch,cols=cols,rows=rows,foot=foot,anims={k:dict(start=0,count=len(v),frames=v) for k,v in anims.items()});j.update(dict(points=pts) if pts else {});json.dump(j,open(O+name+'.json','w'));print(name,n)
q=lambda *f:[B+i for i in f]
write('general',cells,CW,CH,[round(CW-1-(80*K-CX)),round(94*K-CY)],dict(idle=list(range(12)),weary=list(range(12,22)),walk=q(36,39,37,38),run=q(16,17,18,19,20,21,22,23),ready=q(48,50,49,9),cut1=q(50,10,11,51),cut2=q(32,49,33,50),cut3=q(34,9,35,35),brace=q(40,40,28),crouch=q(43,28),rise=q(44,29,45),fall=q(46,31,34),slam=q(35,28,43),throw_up=q(49,49,48),throw=q(50,10,10,51),call=q(9,34),wall=q(14,40),hurt=q(14,14),kneel=q(15,15),impaled=q(14,14,15),death=q(14,14,40,28,8,8,15,15)),pts,28)
# ---- the Iron Guard: the same drill, rusted, under a grey cloak
A=np.array(Image.open(O+'caelen.png').convert('RGBA'));g=[]
for f in range(102):
    c=A[f//8*112:f//8*112+112,f%8*176:f%8*176+176][:,::-1];rgb=c[...,:3].astype(np.float32);m=c[...,3]>128;L=rgb.mean(2,keepdims=True);red=(rgb[...,:1]-rgb[...,1:2]>36);inner=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8))>0
    rust=np.concatenate([L*.98+6,L*.72+2,L*.5],2);cloak=np.concatenate([L*.62+10,L*.6+8,L*.72+14],2);o=np.where(red,cloak,rust);g.append((o,inner|(m&(L[...,0]>30))))
write('guard',g,176,112,[95,94],dict(idle=list(range(52,64)),walk=[36,39,37,38],run=list(range(16,24)),block=[24,25,26],clang=[27,24],windup=[48,50,9,9],strike=[10,10,11,51],windup2=[32,32],strike2=[33,50,50,48],windup3=[43,28,28],lunge=[10,10,10,11],recover=[51,40,43],hurt=[14,40],kneel=[15,15],impaled=[14,14,15],death=[14,14,40,28,8,15,15]),None,22)
# ---- the Ash Widow: a Sister who burned
j=json.load(open(O+'sister.json'));A=np.array(Image.open(O+'sister.png').convert('RGBA'));c=A[...,:3].astype(np.float32);L=c.mean(2,keepdims=True);fire=(c[...,2:]-c[...,:1]>70)&(c[...,1:2]>120)
o=np.concatenate([L*.82+14,L*.7+6,L*.7+8],2);bone=(c[...,:1]>c[...,2:]-6)&(L>110);o=np.where(bone,c*np.array([1.,.92,.8]),o);fl=np.concatenate([np.full_like(L,255),np.clip(L*1.05-20,60,235),np.clip(L*1.5-190,20,190)],2);o=np.where(fire,fl,o)
Image.fromarray(np.dstack([o.clip(0,255),A[...,3:]]).astype(np.uint8)).save(O+'widow.png');Image.open(O+'sister_n.png').save(O+'widow_n.png');json.dump(j,open(O+'widow.json','w'));print('widow')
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
