"""Builds skeleton-and-cloth figures from joints, shades them like the scenery, and writes their sprite sheets.
Famine, and the Starved Reapers who still work his fields. python3 smith.py <art folder>"""
import sys,json,numpy as np,cv2
from PIL import Image
from atlas import pack,loop as turning,flow,gather,flinch
O=sys.argv[1]+'/'
hx=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.float32)
BONE,ROBE,STRAW,STEEL,WOOD,VOID,EMBER,SKIN=range(8)
LOOK=dict(famine=[hx('1d1512 3d2f25 65523d 917b58 bba67a dccda0 f7efcf'),hx('0d090b 1a1215 2b1d20 40292a 5b3a34 7a5243 9a7055'),hx('22150b 452b12 72491b a06f2a c9963f e6c263 fbe9a4'),hx('14151b 2b2f3a 4b5361 747f8c a2adb3 cdd4d1 f6f6ea'),hx('150d0b 2b1b13 452c1c 624129 82593a a47a52 c49d72'),hx('060405 090506 0d0708 120a0a 1a0e0c 26140f 321a12'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('1c1311 3a2822 5a4235 7b5f4a 9d8061 bda37f dcc8a2')],
 reaper=[hx('1a1512 382d25 5b4b3c 82705a a99679 cbbb9a ece2c6'),hx('0f0c0b 201916 352a22 4e3f31 6a5742 877157 a58e70'),hx('1f150c 402a14 694720 936930 ba8f49 d9b76e f3dea2'),hx('15110f 2e2520 4f4138 77645a 9f8e80 c6b9a8 ece6d6'),hx('150d0b 2b1b13 452c1c 624129 82593a a47a52 c49d72'),hx('060405 090506 0d0708 120a0a 1a0e0c 26140f 321a12'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('1c1412 392a23 58443a 786150 98806a b8a186 d6c4a8')],
 death=[hx('17181f 3a3c44 666764 97937f c4bca2 e6dfc6 fffbea'),hx('05060c 0b0d17 141828 222842 384264 5e6d94 98a9cb'),hx('1a1f2e 39435a 616f88 8f9db2 bcc7d2 e2e8ea ffffff'),hx('150f0c 33251a 5d4426 8f6d33 c29b4c ebcd80 fff2c0'),hx('0d0b10 1d1a22 332e38 504852 72666e 9c8f90 cbbfb8'),hx('04050a 070912 0b0e1a 111524 192033 253049 36455f'),hx('2a4c7a 4a7ab0 7fb0dc b5daf2 dcf0fa f4fbff ffffff'),hx('12060c 2a0d18 481523 6b2130 8f353c b4574f d98d74')],
 # bone, robe, swaddling, gold, veil, dark, flame, thread
 mother=[hx('1f171c 453640 74606a a08a88 c9b4a2 e8d9c0 fffaea'),hx('08050c 130d1a 21182c 352743 4d3b5e 6d567c 9a80a4'),hx('2a2024 54434a 85706f b09a90 d2c0ac ecdfc8 fffbee'),hx('1c0f08 402511 704619 a87328 d9a342 f5d077 fff4c4'),hx('0b0710 191122 2b1f38 433152 5f4a70 83698f b095b4'),hx('040206 070409 0d0811 150d1a 201527 301f38 463150'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('2a060c 5a0f1a 921c28 c93440 ee5a58 ff9484 ffd2c0')],
 # bone, robe, wrappings, bronze, wood, dark, light, sealing wax
 hushed=[hx('1b1c22 3b3c42 64635f 918c80 bab3a0 dcd6c2 f6f2e4'),hx('14100f 2f2723 524639 786a57 a29279 c9bb9c eee4ca'),hx('23252c 474a50 74756f a19f90 c9c5b0 e6e2cf fbf8ec'),hx('120f10 2c221c 4e3b26 7a5c33 a98548 d5b36c f7e3a6'),hx('0f0b0d 211a1b 392c29 57443a 78604f 9c826b c4aa8c'),hx('04050a 070912 0b0e1a 111524 192033 253049 36455f'),hx('2a4c7a 4a7ab0 7fb0dc b5daf2 dcf0fa f4fbff ffffff'),hx('1c0508 420a10 751218 a81f20 d23c30 ee6e50 ffb48c')])
class Cel:
    """forward is to the left on the page; heights are measured up from the feet"""
    def __init__(s,w,h,foot,k): s.w,s.h,s.f,s.k=w,h,foot,k;s.z=np.full((h,w),-99.,np.float32);s.m=np.full((h,w),-1,int);s.t=np.zeros((h,w),np.float32);s.yy,s.xx=np.mgrid[0:h,0:w].astype(np.float32)
    def at(s,p): return s.f[0]-p[0]*s.k,s.f[1]-p[1]*s.k
    def lay(s,mask,z,mat,tone=0.,b=slice(None)):
        Z,M,T=s.z[b],s.m[b],s.t[b];a=mask&(z>Z);Z[a]=z[a] if not np.isscalar(z) else z;M[a]=mat;T[a]=tone[a] if not np.isscalar(tone) else tone
    def limb(s,p,q,r0,r1,mat,dep=0.,tone=0.,flat=1.):
        x0,y0=s.at(p);x1,y1=s.at(q);r0*=s.k;r1*=s.k;b=s.near(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1),max(r0,r1,.62)+2)
        if b is None: return
        xx,yy=s.xx[b],s.yy[b];dx,dy=x1-x0,y1-y0;l=dx*dx+dy*dy+1e-6;u=np.clip(((xx-x0)*dx+(yy-y0)*dy)/l,0,1);d2=(xx-x0-u*dx)**2+(yy-y0-u*dy)**2;r=np.maximum(.62,r0+(r1-r0)*u);s.lay(d2<r*r,dep+np.sqrt(np.maximum(0,r*r-d2))*flat,mat,tone,b)
    def near(s,x0,y0,x1,y1,r):
        """only the part of the page a stroke can touch"""
        a,b,c,d=max(0,int(y0-r)),min(s.h,int(y1+r)+2),max(0,int(x0-r)),min(s.w,int(x1+r)+2);return (slice(a,b),slice(c,d)) if b>a and d>c else None
    def path(s,pts,r0,r1,mat,dep=0.,tone=0.):
        n=len(pts)-1
        for i in range(n): s.limb(pts[i],pts[i+1],r0+(r1-r0)*i/n,r0+(r1-r0)*(i+1)/n,mat,dep,tone)
    def ball(s,p,rx,ry,mat,dep=0.,tone=0.,ang=0.):
        x0,y0=s.at(p);b=s.near(x0,y0,x0,y0,max(rx,ry)*s.k+2)
        if b is None: return
        xx,yy=s.xx[b],s.yy[b];c,n=np.cos(ang),np.sin(ang);X=(xx-x0)*c+(yy-y0)*n;Y=-(xx-x0)*n+(yy-y0)*c;q=(X/(rx*s.k))**2+(Y/(ry*s.k))**2;s.lay(q<1,dep+np.sqrt(np.maximum(0,1-q))*min(rx,ry)*s.k,mat,tone,b)
    def done(s,ramps):
        m=s.m>=0;z=np.where(m,s.z,-6);g=cv2.GaussianBlur(z,(0,0),.65);gx=cv2.Sobel(g,cv2.CV_32F,1,0)/8;gy=cv2.Sobel(g,cv2.CV_32F,0,1)/8;n=np.dstack([-gx*1.25,-gy*1.25,np.ones_like(gx)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
        t=.09+.8*(n@np.array([-.58,-.55,.6],np.float32))+s.t;i=np.clip(np.round(t*6),0,6).astype(int);i=np.where((s.m!=VOID)&(i<1),1,i)
        R=np.stack(ramps);rgb=R[np.maximum(s.m,0),i];m8=m.astype(np.uint8);e=(cv2.dilate(m8,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~m
        gap=np.zeros_like(m);
        for ax in(0,1):   # a dark line where one part passes in front of another
            for sh in(-1,1): gap|=m&(np.roll(s.z,sh,ax)-s.z>5.5*max(.6,s.k))&np.roll(m,sh,ax)
        rgb=np.where((gap&(s.m!=EMBER))[...,None],R[np.maximum(s.m,0),np.maximum(0,i-2)],rgb);rgb[e]=(11,7,9);a=m|e
        N=(n*[1,-1,1]*.5+.5)*255;return np.dstack([rgb,a*255]).astype(np.uint8),np.dstack([N,a*255]).astype(np.uint8)
def knee(a,b,l0,l1,way):
    a,b=np.array(a,float),np.array(b,float);d=b-a;D=np.hypot(*d);D=min(max(D,1e-3),l0+l1-.01);c=(l0*l0-l1*l1+D*D)/(2*D);h=np.sqrt(max(0,l0*l0-c*c));u=d/np.hypot(*d);return a+u*c+np.array([-u[1],u[0]])*h*way
def pose(P,w,h,foot,k,who,seed=0):
    c=Cel(w,h,foot,k);big=who=='famine';hip,ch,hd=np.array(P['hip'],float),np.array(P['chest'],float),np.array(P['head'],float);op=P.get('open',0);sway=P.get('sway',0);hem=P.get('hem',1.)
    up=(ch-hip)/np.hypot(*(ch-hip));fw=np.array([up[1],-up[0]]);J=lambda a,b:ch+fw*a+up*b;R=np.random.default_rng(5)
    # scythe
    M=np.array(P['M'],float);a=np.radians(P['a']);D=np.array([np.cos(a),np.sin(a)]);S=np.array([-D[1],D[0]])*P.get('side',-1);tip=M+D*66;butt=M-D*50;front=P.get('dep',22)
    c.limb(butt,tip,1.5,1.7,WOOD,front);c.limb(tip-D*3,tip+D*3,2.7,2.7,STEEL,front+2,-.1)
    for i in range(34):   # the blade, a long hook
        u=i/33.;q=tip+S*(u*52)-D*(u*u*24)+D*2;wd=5.4*(1-u)**.6+.5;c.limb(q,q-D*wd*1.05,1.05,.85,STEEL,front+1,(.28 if True else 0)-.0);c.limb(q-D*wd,q-D*(wd+1.),.75,.6,STEEL,front+2.5,.6)
    if big:
        for i in range(5): q=M+D*(52-i*3.2);c.limb(q-S*3,q+S*3,.9,.9,STRAW,front+3)
        for i in range(4): q=tip-D*8-S*2;c.limb(q,q-np.array([sway*2+i*2-3,12+i*3]),1.1,.6,STRAW,front+1)
    N=np.array(P['N'],float) if P.get('free') else M-D*27
    # legs
    for i,F in enumerate((P['f1'],P['f2'])):
        F=np.array(F,float);hp=hip+fw*(3 if i else -3);K=knee(hp,F+[0,5],31,30,1);dp=4 if i else -4;c.limb(hp,K,3.6,2.8,SKIN,dp,-.1);c.ball(K,3.3,3.3,BONE,dp+1);c.limb(K,F+[0,4],2.5,1.8,SKIN,dp,-.05);c.limb(F+[-2,2],F+[9,1.2],2.,1.3,SKIN,dp)
    # robe: strips of rag hanging from the hips, each swinging a little behind the last
    n=13 if big else 9
    for i in range(n):
        u=i/(n-1.)*2-1;top=hip+fw*u*(12 if big else 9)+up*4;fl=max(3.,hip[1]*(1-hem*(.93-.16*R.random()-.12*abs(np.sin(i*2.1)))));x1=hip[0]+u*(25 if big else 15)-3-sway*(3+abs(u)*3)+R.normal()*1.5;pts=[top+(np.array([x1,fl])-top)*[v**.75,v]+[np.sin(v*5+i+sway)*1.3,0] for v in np.linspace(0,1,9)]
        c.path(pts,4.6 if big else 3.6,1.5,ROBE,(6-abs(u)*5+(i%2)*2.4)*k*1.6,-.06*(i%2))
    # rib cage: a dark hollow with bones bent round it
    mid=(hip+ch)/2;c.limb(hip+up*3,ch,6.5 if big else 5,9.5 if big else 6.5,VOID,1.5);c.path([hip+up*v-fw*(5 if big else 3.5)+fw*np.sin(v*.07)*2 for v in np.linspace(0,np.hypot(*(ch-hip)),9)],1.8,2.1,BONE,3)
    nr=6 if big else 5;H=np.hypot(*(ch-hip))
    for i in range(nr):
        b=H*(.42+.55*i/(nr-1));wd=(13.5 if big else 8.5)*(1-.24*abs(i/(nr-1.)-.62)*2);o=hip+up*b;pts=[o-fw*(wd*.55)+fw*(wd*1.5*v)*(1+op*.0)+up*(-6.*v*v+4*v+op*(i-nr/2.)*3.2*v) for v in np.linspace(0,1,8)];c.path(pts,1.55,1.05,BONE,7.5+i*.1)
    if op>0: c.ball(mid+up*5+fw*3,7*op,11*op,EMBER,7.2,-.42+.1*op);c.ball(mid+up*5+fw*3,4*op,7*op,EMBER,8.2,-.05)
    c.limb(hip-fw*(11 if big else 7)+up*2,hip+fw*(10 if big else 7)+up*1,3.6,3.2,ROBE,11,.08)      # a sash
    if big:
        for i in range(6): q=hip+fw*(i*3.6-9)+up*0;c.limb(q,q-[sway*.8,13+((i*5)%7)],1.3,.7,STRAW,12.5)
    # arms: the far one first
    Ls=(33,33) if big else (25,25)
    for i,(sh,hnd,dp) in enumerate(((J(-7,-1),N,1.),(J(8,-2),M,front+1) if not P.get('free') else (J(8,-2),M,front+1))):
        if i==0 and P.get('free'): dp=15
        E=knee(sh,hnd,*Ls,-1 if P.get('elbow',1)>0 else 1);c.limb(sh,E,3.1,2.2,SKIN,dp);c.ball(E,2.7,2.7,BONE,dp+1);c.limb(E,hnd,2.2,1.6,SKIN,dp,.04)
        dirn=(hnd-E)/max(.1,np.hypot(*(hnd-E)))
        for j in range(4):
            g=hnd+dirn*(3.5)+np.array([-dirn[1],dirn[0]])*(j-1.5)*(2.6 if (i==0 and P.get('free')) else 1.3);c.limb(hnd,g,1.3,1.1,BONE,dp+2);c.limb(g,g+dirn*(5 if (i==0 and P.get('free')) else 1),1.,.6,BONE,dp+2)
        for j in range(3 if big else 2):   # rags on the upper arm
            q=sh+(E-sh)*(.1+j*.26);c.limb(q,q-[sway+j-1,11-j*2],2.7,.9,ROBE,dp+2,-.03*j)
    # mantle of straw over the shoulders
    m=19 if big else 11
    for i in range(m):
        u=i/(m-1.)*2-1;q=J(u*(12 if big else 8),3-abs(u)*3);l=(17 if big else 9)+((i*7)%5)*1.5;c.limb(q,q+np.array([u*6-sway*.9,-l]),1.9,.7,STRAW if big or i%3==0 else ROBE,13-abs(u)*5+(i%2)*1.2,(.05 if i%2 else -.13))
    # neck and head
    ha=np.radians(P.get('look',0));hf=np.array([np.cos(ha),np.sin(ha)]);hu=np.array([-hf[1],hf[0]]);c.path([J(1,2)+(hd-J(1,2))*v+[0,np.sin(v*3)*-2] for v in np.linspace(0,1,5)],2.6,2.,BONE,9);jaw=P.get('jaw',.1);r=1. if big else .82
    c.ball(hd,7.2*r,6.6*r,BONE,16);c.limb(hd+hf*3.5*r-hu*2*r,hd+hf*8*r-hu*3.6*r,3.6*r,2.4*r,BONE,16);j0=hd+hf*1.-hu*5.5*r;j1=hd+hf*7.5*r-hu*(7+jaw*8)*r;c.limb(j0,j1,1.9*r,1.4*r,BONE,15,-.06)
    if jaw>.3: c.limb(hd+hf*3*r-hu*6*r,hd+hf*6*r-hu*(6+jaw*3)*r,2.2*r,1.6*r,VOID,14.5)
    c.ball(hd+hf*4.4*r+hu*.2,2.3*r,2.1*r,VOID,24);c.ball(hd+hf*4.9*r+hu*.1,.95 if big else .8,.95 if big else .8,EMBER,30,.1);c.ball(hd+hf*8.6*r-hu*2.4*r,.9*r,1.1*r,VOID,24)
    if big:   # a crown woven from the last sheaf, gone to thorns
        for i in range(9):
            u=i/8.*2-1;q=hd+hu*(4.6-abs(u)*1.6)+hf*u*7;an=u*.75;d2=hu*np.cos(an)+hf*np.sin(an);l=17+((i*5)%4)*3-abs(u)*4;e=q+d2*l+np.array([-sway*.5,0]);c.limb(q,e,1.2,.8,STRAW,22+(i%2)*2,-.08*(i%2))
            for v in range(4): g=e-d2*v*2.4;c.limb(g,g+d2*1.6+hf*(1.8 if v%2 else -1.8),1.5,.7,STRAW,25,.08)
        c.limb(hd+hu*4.4-hf*7,hd+hu*4.8+hf*7.4,1.9,1.9,STRAW,26,-.05)
    else:     # a field hand's wide hat
        c.limb(hd+hu*4.4-hf*11,hd+hu*3.4+hf*12.5,1.5,1.2,STRAW,27);c.ball(hd+hu*6.4,5.8,4.,STRAW,24,-.05);c.limb(hd+hu*5-hf*5,hd+hu*4.7+hf*5.4,1.,1.,ROBE,29)
        for i in range(5): q=hd+hu*4-hf*(10-i*1.2);c.limb(q,q-[1,4+i%3],.8,.5,STRAW,26)
    return c.done(LOOK[who])
ST=dict(hip=(0,54),chest=(9,91),head=(26,106),M=(36,66),a=97,f1=(9,0),f2=(-11,0),look=-14,jaw=.1,sway=0,hem=1.,dep=22)
def mk(**k): d=dict(ST);d.update(k);return d
def mix(A,B,u):
    d={}
    for k in set(A)|set(B):
        a,b=A.get(k,B.get(k)),B.get(k,A.get(k))
        d[k]=(b if u>.5 else a) if k in('free','side','elbow','dep','who','page') else tuple(np.array(a,float)*(1-u)+np.array(b,float)*u) if isinstance(a,tuple) else a*(1-u)+b*u
    return d
ez=lambda u:u*u*(3-2*u)
class Keys(list): keys=()
def seq(n,*keys):
    """the poses a movement passes through; sheet() draws the curve that joins them"""
    o=Keys(flow(keys,n));o.keys=keys;return o
def each(f,ps):
    o=Keys(f(p) for p in ps);o.keys=tuple(f(p) for p in getattr(ps,'keys',()));return o
def breathe(B,n,amp=1.6): return [mk(**{**B,'chest':(B['chest'][0]+np.sin(i/n*6.283)*.7,B['chest'][1]+np.sin(i/n*6.283)*amp),'head':(B['head'][0]+np.sin(i/n*6.283-.5)*1.1,B['head'][1]+np.sin(i/n*6.283-.6)*amp*1.2),'M':(B['M'][0],B['M'][1]+np.sin(i/n*6.283-.3)*amp*.6),'sway':np.sin(i/n*6.283-1)*1.1}) for i in range(n)]
def walk(n,B,step=20,lift=9):
    o=[]
    for i in range(n):
        p=i/n;f=lambda q:((step*(1-4*q) if q<.5 else step*(-1+4*(q-.5)))*1.,0 if q<.5 else lift*np.sin((q-.5)*6.283));b=abs(np.sin(p*6.283))*2.5
        o.append(mk(**{**B,'f1':f(p),'f2':f((p+.5)%1),'hip':(B['hip'][0],B['hip'][1]-2+b),'chest':(B['chest'][0]+3,B['chest'][1]-3+b),'head':(B['head'][0]+4,B['head'][1]-4+b*.7),'M':(B['M'][0]+np.sin(p*6.283)*2,B['M'][1]-2+b),'sway':3+np.sin(p*12.566)*1.2}))
    return o
back=mk(hip=(-7,51),chest=(-6,88),head=(12,103),M=(-4,86),a=152,f1=(15,0),f2=(-17,0),sway=-2,look=-20,jaw=.3)
thru=mk(hip=(6,46),chest=(24,79),head=(43,88),M=(44,52),a=40,f1=(27,0),f2=(-19,0),sway=6,look=-24,jaw=.6)
low=mk(hip=(11,41),chest=(32,70),head=(51,76),M=(47,34),a=-8,f1=(31,0),f2=(-19,0),sway=8,look=-26,jaw=.7)
past=mk(hip=(9,42),chest=(29,72),head=(48,80),M=(38,28),a=-22,f1=(31,0),f2=(-19,0),sway=5,look=-22,jaw=.4)
rise=mk(hip=(5,52),chest=(12,91),head=(27,107),M=(42,78),a=58,side=1,f1=(26,0),f2=(-15,0),sway=4,look=4,jaw=.6)
over=mk(hip=(-1,55),chest=(-2,94),head=(12,111),M=(12,104),a=118,side=1,f1=(22,0),f2=(-15,0),sway=-3,look=10,jaw=.4)
high=mk(hip=(0,57),chest=(1,96),head=(14,113),M=(14,116),a=90,f1=(12,0),f2=(-12,0),look=16,jaw=.8,sway=-2)
plant=mk(hip=(5,42),chest=(25,72),head=(42,79),M=(38,50),a=-72,f1=(20,0),f2=(-18,0),look=-34,jaw=.5,sway=5)
gape=mk(hip=(-3,54),chest=(-5,91),head=(9,109),M=(-24,84),a=112,N=(38,92),free=1,open=1.,f1=(17,0),f2=(-17,0),look=14,jaw=1.3,sway=-6,elbow=-1)
draw0=mk(hip=(-1,53),chest=(3,89),head=(18,102),M=(-10,76),a=108,N=(24,70),free=1,open=.25,f1=(15,0),f2=(-15,0),look=-6,jaw=.5,elbow=-1)
ouch=mk(hip=(-7,52),chest=(-10,87),head=(-4,104),M=(26,74),a=112,f1=(9,0),f2=(-17,0),look=22,jaw=.9,sway=5)
down=mk(hip=(-3,25),chest=(13,56),head=(31,62),M=(35,46),a=93,f1=(22,0),f2=(-26,2),look=-32,jaw=.4,hem=1.)
stab=mk(hip=(-5,27),chest=(4,59),head=(12,75),M=(33,50),a=101,f1=(20,0),f2=(-26,2),look=30,jaw=1.2)
d1=mk(hip=(-3,18),chest=(15,40),head=(33,42),M=(40,28),a=48,f1=(22,0),f2=(-28,2),look=-44,jaw=.6)
d2=mk(hip=(-4,9),chest=(20,13),head=(41,11),M=(48,6),a=6,f1=(20,1),f2=(-30,2),look=-30,jaw=.9)
def hush(P,w,h,foot,k,who):
    """a monk under a great cowl, his face bound, wax over his mouth, a bell on a pole in place of a voice"""
    CLO,BRZ,WAX=STRAW,STEEL,SKIN;c=Cel(w,h,foot,k);A=lambda n:np.array(P[n],float);hip,ch,hd,M=A('hip'),A('chest'),A('head'),A('M');sw=P.get('sway',0);up=(ch-hip)/np.hypot(*(ch-hip));fw=np.array([up[1],-up[0]]);a=np.radians(P['a']);D=np.array([np.cos(a),np.sin(a)]);S=np.array([-D[1],D[0]])*-1;ln=P.get('grip',48);tip=M+D*ln;dep=P.get('dep',20)
    c.limb(M-D*min(110-ln,max(0,M[1]-1)/max(.05,D[1])),tip+D*7,1.6,1.8,WOOD,dep);c.limb(tip+D*7,tip+D*12,2.6,.8,BRZ,dep);[c.limb(M+D*q-S*2.4,M+D*q+S*2.4,1.1,1.1,CLO,dep+2) for q in range(-5,8,3)]
    for i in range(15): u=i/14.;q=tip+S*(u*23-6);r=5.5+3*min(1,u*3)+6.5*u**2.6;c.ball(q,2.3,r,BRZ,dep+5+u*2,(.14 if i in(3,11) else -.02)+(.16 if i>12 else 0),a-np.pi/2)
    c.ball(tip+S*18.4,1.3,10,VOID,dep+15,0,a-np.pi/2);[c.limb(tip+S*(2+j*7)-D*2,tip+S*(2+j*7)+D*2,.8,.8,CLO,dep+16,-.2) for j in range(2)]
    # the halo stands behind him
    ha=np.radians(P.get('look',0));hf=np.array([np.cos(ha),np.sin(ha)]);hu=np.array([-hf[1],hf[0]]);o=hd-hf*3+hu*2
    for j in range(28): t0,t1=j*np.pi/14,(j+1)*np.pi/14;c.limb(o+15*np.array([np.cos(t0)*.8,np.sin(t0)]),o+15*np.array([np.cos(t1)*.8,np.sin(t1)]),1.2,1.2,BRZ,-3)
    for j in range(13): t0=j*np.pi*2/13+ha;v=np.array([np.cos(t0)*.8,np.sin(t0)]);c.limb(o+15*v,o+(25 if j%2==0 else 20)*v,1.3,.5,BRZ,-3.5,.05)
    # feet, then the skirts of the robe
    for i,F in enumerate((A('f1'),A('f2'))): c.limb(F+[-3,2.2],F+[7,1.5],2.6,1.8,BONE,3 if i else -3,-.1)
    n=15;f0,f1=min(P['f1'][0],P['f2'][0]),max(P['f1'][0],P['f2'][0]);lo,hi=min(hip[0]-15,f0-7),max(hip[0]+14,f1+3)
    for i in range(n):
        u=i/(n-1.);v=u*2-1;t0=hip+fw*v*9+up*3;x1=lo+(hi-lo)*u-sw*(2+abs(v)*2);y1=1.5+(i*7%4)*.9+abs(sw)*.3;pts=[t0+(np.array([x1,y1])-t0)*[q**.8,q]+[np.sin(q*4+i*2+sw)*.8,0] for q in np.linspace(0,1,8)];c.path(pts,3.8,3.,ROBE,(7-abs(v)*7+(i%2)*2.2)*k,(-.09 if i%2 else .02)-.05*(v<-.3))
    c.limb(hip,ch,10.5,11,ROBE,2)
    # a scapular of pale cloth down his front, sewn with small bones
    s0=ch+fw*7;s1=hip+fw*9;s2=np.array([hip[0]+(hi-hip[0])*.62-sw*2.5,8.]);
    for q in(-2.5,0,2.5): c.path([s0+[q,0],s1+[q,0],(s1+s2)/2+[q+1,0],s2+[q,abs(q)*.6]],2.2,2.4,VOID,11,.10-abs(q)*.02)
    for j in range(5): q=s1+(s2-s1)*(j/4.6);c.limb(q-[2.2,-1],q+[2.2,1],.9,.9,BONE,15,.1);c.ball(q,1.2,1.2,WAX,15.5,-.1)
    c.limb(hip-fw*11+up*3,hip+fw*11+up*2,1.7,1.7,CLO,12.5,-.05);c.path([hip+fw*4+up*2,hip+fw*3-[sw,12],hip+fw*4-[sw*1.6,24]],1.1,1.4,CLO,14)
    # wide sleeves, thin hands
    N=A('N') if P.get('free') else M-D*17
    for i,(sh,hn,dp) in enumerate(((ch-fw*6-up*2,N,2.),(ch+fw*4-up*3,M,dep-4))):
        E=knee(sh,hn,22,21,1);c.limb(sh,E,6,6.4,ROBE,dp,.02-.08*(i==0));c.limb(E,E+(hn-E)*.8,6.6,5,ROBE,dp+.5,.03-.08*(i==0));c.limb(E+(hn-E)*.55,E+(hn-E)*.62-[1+sw,9],4.5,1.6,ROBE,dp,-.1);d=(hn-E)/max(.1,np.hypot(*(hn-E)));c.limb(E+(hn-E)*.8,hn,2.4,2.,BONE,dp+3);[c.limb(hn+D*(j*1.7-2.6)-S*1.8,hn+D*(j*1.7-2.6)+S*1.6,1.,.8,BONE,dp+7,.03*(j%2)) for j in range(4)]
    # cape, cowl, and the face that has been bound shut
    for i in range(11): v=i/5.-1;q=ch+up*(5-abs(v)*2)+fw*v*9;c.limb(q,ch-up*(13-abs(v)*4)+fw*v*14-[sw,0],3.8,2.6,ROBE,11-abs(v)*5+(i%2)*1.4,(.07 if i%2 else -.05))
    c.limb(ch+up*3,hd-hf*2,8.5,8.5,ROBE,11);c.ball(hd-hf*1.5+hu*1,10,10.5,ROBE,12,.03,-ha);c.path([hd-hf*4+hu*8,hd-hf*10+hu*8,hd-hf*17+hu*3-[sw*.6,0],hd-hf*21-hu*3-[sw,1]],5.5,1.2,ROBE,10,-.02)
    c.ball(hd+hf*4.2-hu*.5,5.6,8.2,VOID,20,0,-ha);c.ball(hd+hf*5.4-hu*1.2,4.6,6.2,CLO,21,-.06,-ha)
    for j in range(5): q=hd+hf*5.6+hu*(3.4-j*2.3);c.limb(q-hf*3.6+hu*(.8 if j%2 else -.8),q+hf*4-hu*(.6 if j%2 else -.6),.8,.8,CLO,25+j*.1,(.16 if j%2 else -.18))
    c.ball(hd+hf*8.2-hu*3.9,2.1,2.6,WAX,29,.02,-ha);c.limb(hd+hf*8.4-hu*6,hd+hf*8.2-hu*9.5,.9,.6,WAX,28,-.05);e=P.get('eye',1.)
    if e>.5: c.ball(hd+hf*7.6+hu*1.4,1.5,.95,EMBER,29,.1)
    return c.done(LOOK[who])
def grim(P,w,h,foot,k,who):
    """tall, winged and veiled in white; a clock for a halo; a snuffer on a long pole for the candles of the living"""
    CLO,GLD,STO=STRAW,STEEL,SKIN;c=Cel(w,h,foot,k);A=lambda n:np.array(P[n],float);hip,ch,hd,M=A('hip'),A('chest'),A('head'),A('M');sw=P.get('sway',0);up=(ch-hip)/np.hypot(*(ch-hip));fw=np.array([up[1],-up[0]]);a=np.radians(P['a']);D=np.array([np.cos(a),np.sin(a)]);S=np.array([-D[1],D[0]])*-P.get('side',1);ln=P.get('grip',52);tip=M+D*ln;dep=P.get('dep',22);wg=P.get('wing',0.);vl=P.get('veil',0.)
    c.limb(M-D*min(128-ln,max(0,M[1]-1)/max(.05,D[1])),tip,1.7,1.9,WOOD,dep);[c.limb(M+D*q-S*2.3,M+D*q+S*2.3,1.1,1.1,GLD,dep+1) for q in(-34,-14,14,34)]
    c.path([tip+D*(12*np.sin(v*np.pi))+S*(11-11*np.cos(v*np.pi)) for v in np.linspace(0,1,9)],1.8,1.5,GLD,dep+1);q0=tip+S*22
    for i in range(12): u=i/11.;c.ball(q0-D*(u*22),2.2,1.8+7.6*u**1.3,GLD,dep+3+u*2,(.16 if i in(4,11) else -.03),a)
    c.ball(q0-D*23,1.2,7.6,VOID,dep+9,0,a);c.limb(q0,q0+D*5,1.6,.6,GLD,dep+4)
    # wings: long bones, and black feathers hanging from them
    for s,z in((-1,-8.),(1,-5.)):
        sh=ch+up*2-fw*(4 if s<0 else 0);e=sh+np.array([-14-20*wg if s<0 else -10+44*wg,16+20*wg]);tp=e+np.array([-6-46*wg if s<0 else -12+62*wg,-10+26*wg+8*np.sin(P.get('beat',0))*wg]);bone=[sh,e,tp]
        for i in range(17):
            u=i/16.;p=sh+(e-sh)*(u/.35) if u<.35 else e+(tp-e)*((u-.35)/.65);l=(46+34*np.sin(u*2.6)+((i*5)%4)*4)*(1.-.18*wg);dx=(-.10-.14*u)*(1-wg)*(1)+wg*(u*1.1-.18)*(-1 if s<0 else 1);v=np.array([np.sin(dx),-np.cos(dx)]);l=min(l,max(8,(p[1]-3)/max(.2,-v[1])));q=p+v*l+[-sw*1.4,0];c.limb(p,p+(q-p)*.6,3.4,3.6,ROBE,z+(i%3)*1.3,(.05,-.05,.0)[i%3]);c.limb(p+(q-p)*.6,q,3.6,.7,ROBE,z+(i%3)*1.3,(.05,-.05,.0)[i%3]);c.limb(p,p+(q-p)*.95,.6,.5,ROBE,z+4.6+(i%3)*1.3,.16)
        c.path(bone,3.4,1.8,ROBE,z+5,.10)
    # a halo that keeps the hour
    ha=np.radians(P.get('look',0));hf=np.array([np.cos(ha),np.sin(ha)]);hu=np.array([-hf[1],hf[0]]);o=hd-hf*2+hu*3;E=lambda r,t0:o+np.array([np.cos(t0)*.86,np.sin(t0)])*r
    for r in(20,25):
        for j in range(36): c.limb(E(r,j*np.pi/18),E(r,(j+1)*np.pi/18),1.,1.,GLD,-2)
    for j in range(12): c.limb(E(20,j*np.pi/6),E(29 if j%3==0 else 25,j*np.pi/6),1.2,.8,GLD,-1.5,.08)
    for r,t0 in((18,2.05),(13,.7)): c.limb(o,E(r,t0),1.1,.7,GLD,-1,.12)
    # the shroud: no feet beneath it, only ribbons
    n=17
    for i in range(n):
        u=i/(n-1.);v=u*2-1;t0=hip+fw*v*9+up*4;y1=4+((i*7)%5)*3.2+abs(v)*3;x1=hip[0]+v*21-4-sw*(3+abs(v)*3);pts=[t0+(np.array([x1,y1])-t0)*[q**.85,q]+[np.sin(q*5+i*2+sw)*1.4,0] for q in np.linspace(0,1,9)];c.path(pts,4.2,1.2,CLO,(8-abs(v)*8+(i%2)*2.4),(-.10 if i%2 else .0)-.10*(v<-.3))
    c.limb(hip,ch,9,10,CLO,3,-.04)
    low=lambda p:np.array([p[0],max(p[1],3.)])
    for q in(-1,1): c.path([ch+fw*(6+q*3)+up*3,hip+fw*(7+q*2.2),low(hip+fw*(8+q*3)-[sw*1.2,20]),low(hip+fw*(8+q*3.4)-[sw*2,37])],1.9,2.4,STO,12,-.02);c.limb(low(hip+fw*(8+q*3.4)-[sw*2,37]),low(hip+fw*(8+q*3.4)-[sw*2,43]),1.1,.6,GLD,12.5)
    c.limb(hip-fw*10+up*3,hip+fw*10+up*2,1.8,1.8,GLD,14,-.05);g=hip+fw*3-[sw*.5,8];c.ball(g+[0,3.4],2.5,2.8,GLD,15);c.ball(g-[0,3.4],2.5,2.8,EMBER,15,-.1);c.limb(g+[-3,7],g+[3,7],.9,.9,GLD,16);c.limb(g+[-3,-7],g+[3,-7],.9,.9,GLD,16)
    N=A('N') if P.get('free') else M-D*22
    for i,(sh,hn,dp) in enumerate(((ch-fw*6-up*1,N,3. if not P.get('free') else 15.),(ch+fw*5-up*2,M,dep-5))):
        E2=knee(sh,hn,30,30,1);dn=(hn-E2)/max(.1,np.hypot(*(hn-E2)));c.limb(sh,E2,5,5.4,CLO,dp,-.02-.08*(i==0));c.limb(E2,E2+dn*17,5.8,6.4,CLO,dp+.5,-.08*(i==0))
        for j in range(4): q=E2+dn*(4+j*4.4);c.limb(q,q-[1.5+sw*1.2,15+((j*3)%4)*3],3,.8,CLO,dp-.5,-.05*(j%2)-.05)
        c.limb(E2+dn*15,hn,2.1,1.7,BONE,dp+3);pn=np.array([-dn[1],dn[0]]);[(c.limb(hn,hn+dn*3+pn*(j-1.5)*2.2,1.2,1.,BONE,dp+6),c.limb(hn+dn*3+pn*(j-1.5)*2.2,hn+dn*(9 if P.get('free') and i==0 else 4)+pn*(j-1.5)*3,1.,.6,BONE,dp+6)) for j in range(4)]
    # hood, skull, veil
    for i in range(9): v=i/4.-1;q=ch+up*(6-abs(v)*2)+fw*v*8;c.limb(q,ch-up*(9-abs(v)*3)+fw*v*13-[sw,0],3.4,2.2,CLO,12-abs(v)*5+(i%2)*1.4,(.06 if i%2 else -.06))
    c.limb(ch+up*3,hd-hf*2-hu*2,7,8,CLO,12,-.04);c.ball(hd-hf*1.5+hu*1.5,10.5,11,CLO,13,.02,-ha);c.path([hd-hf*6+hu*7,hd-hf*12+hu*2,hd-hf*14-hu*8-[sw,0]],5,2,CLO,11,-.06);c.ball(hd+hf*4.4-hu*.5,6,8.8,VOID,21,0,-ha)
    c.ball(hd+hf*4.6+hu*1.6,5.4,5.4,BONE,23);c.limb(hd+hf*6-hu*2.6,hd+hf*7.4-hu*5,3.2,2.2,BONE,23);c.ball(hd+hf*7+hu*1,1.9,2.,VOID,30);c.ball(hd+hf*7.4+hu*1,.95,.95,EMBER,33,.1);c.ball(hd+hf*9.6-hu*1.6,.8,1.1,VOID,30);c.limb(hd+hf*7.6-hu*.8,hd+hf*7.8-hu*5.4,.6,.5,EMBER,31,-.12)
    if vl<.5:
        for i in range(8): v=i/3.5-1;p0=hd+hf*(5+v*4.6)+hu*(7.4-v*v*2);p1=hd+hf*(6.4+v*5.4)-hu*(15+((i*3)%4)*2.4)-[sw*1.1,0];c.path([p0,(p0+p1)/2+hf*1.6,p1],2.1,1.5,CLO,34-abs(v)*3+(i%2)*1.2,(.05 if i%2 else -.09))
        c.limb(hd+hf*.5+hu*7.6,hd+hf*9.6+hu*6,1.2,1.2,GLD,40)
    else:
        for i in range(7): v=i/3.-1;p0=hd+hf*(4+v*4)+hu*9.5;c.path([p0,p0-hf*8+hu*4,p0-hf*(16+v*3)-hu*(6+(i%3)*4)-[sw,0]],2.1,1.1,CLO,27-abs(v)*3+(i%2),(.05 if i%2 else -.09))
        c.limb(hd+hf*.5+hu*8.6,hd+hf*9.4+hu*7.4,1.2,1.2,GLD,40)
    return c.done(LOOK[who])
def mourn(P,w,h,foot,k,who):
    """the Mother of Mourning: a skull in a nun's veil, a wheel of gold behind it, rags that never settle, and a bundle with nothing in it"""
    VEIL,GLD,SWA,RED=WOOD,STEEL,STRAW,SKIN;c=Cel(w,h,foot,k);A=lambda n:np.array(P[n],float);hip,ch,hd,M,N=(A(n) for n in('hip','chest','head','M','N'));sw=P.get('sway',0.);bt=P.get('beat',0.);bare=P.get('bare',0.);up=(ch-hip)/np.hypot(*(ch-hip));fw=np.array([up[1],-up[0]]);low=lambda p:np.array([p[0],max(p[1],2.)])
    ha=np.radians(P.get('look',0));hf=np.array([np.cos(ha),np.sin(ha)]);hu=np.array([-hf[1],hf[0]])
    # the wheel
    o=hd-hf*4+hu*2;tn=np.radians(P.get('turn',0.));E=lambda r,t:o+np.array([np.cos(t)*.92,np.sin(t)])*r
    for r,q in((25,1.5),(30,1.0)):
        for j in range(44): c.limb(E(r,j*np.pi/22),E(r,(j+1)*np.pi/22),q,q,GLD,-4)
    for j in range(24): c.limb(E(25,j*np.pi/12),E(30,j*np.pi/12),.7,.7,GLD,-4,-.1)
    for j in range(12):
        t=j*np.pi/6+tn+.26;l=46 if j%2 else 38;c.limb(E(30,t),E(l,t),1.3,.8,GLD,-3.5,.06);c.ball(E(l,t),1.9,1.9,BONE,-3,.16);c.limb(E(12,t),E(25,t),.8,.8,GLD,-5,-.12)
    # rags streaming out behind her, as though she were always falling
    for i in range(12):
        u=i/11.;s0=ch*(1-u)+hip*u-fw*(6+4*u)+up*(4-u*6);L=42+34*np.sin(u*2.9)+((i*7)%5)*5;d=np.array([-1.,-.22-u*1.5]);d/=np.hypot(*d);n=np.array([-d[1],d[0]]);pts=[low(s0+d*L*q+n*np.sin(q*6.5+i*1.3+bt)*4.2*q-np.array([sw*2.4*q,-6*q*q*(1-u)])) for q in np.linspace(0,1,11)]
        c.path(pts,6.2-u,.9,ROBE,-2+(i%3)*1.5,(-.06,.05,-.01)[i%3])
        if i%3==1: e=pts[-1];c.path([e,low(e+[-5,3]),low(e+[-9,1])],1.1,.5,ROBE,0,.03)
    # the skirt: long strips with torn ends, never quite touching the floor
    for i in range(15):
        u=i/14.;v=u*2-1;t0=hip+fw*v*9+up*5;y1=5+((i*7)%5)*3.6+abs(v)*3;x1=hip[0]+v*19-6-sw*(3+abs(v)*3);pts=[low(t0+(np.array([x1,y1])-t0)*[q**.8,q]+[np.sin(q*5+i*2+bt)*2.1*q,0]) for q in np.linspace(0,1,9)];c.path(pts,4.6,1.,ROBE,(8-abs(v)*8+(i%2)*2.6),(-.08 if i%2 else .04)-.08*(v<-.3))
    c.limb(hip,ch,9,9.5,ROBE,4,-.02)
    # what is under the robe: ribs, and in the end the fire she keeps there
    mid=hip*.42+ch*.58+fw*4;c.ball(mid,6.6,13,VOID,9,0,np.arctan2(up[1],up[0])+np.pi/2)
    if bare>.3: c.ball(mid-up*1,3.6*bare+np.sin(bt*2)*.5,7.4*bare,EMBER,16,.0);c.ball(mid+up*4,1.8*bare,5.4*bare,EMBER,17,.2)
    for i in range(5): q=mid+up*(9-i*4.2);c.path([q-fw*6,q+fw*1.5+up*.8,q+fw*(6.6-i*.5)-up*1.6],1.1,.9,BONE,19,.02)
    c.path([hip+up*3+fw*3,mid-up*7+fw*1,mid+up*10+fw*0],1.5,1.3,BONE,18,-.05)
    for i in range(7): v=i/3.-1;c.ball(ch+up*(3-3.4*(1-v*v))+fw*(2+v*7),1.1,1.1,GLD,24)
    q=ch-up*3.4+fw*2;c.ball(q-up*2,2.,2.4,BONE,26,.1);c.ball(q-up*2+fw*.8,.6,.7,VOID,29)
    # arms: too long, with ragged sleeves; the broken chains still on the wrists
    for i,(sh,hn,dp) in enumerate(((ch-fw*5,N,2.),(ch+fw*4-up*1,M,24.))):
        ln=max(33.,np.hypot(*(hn-sh))*.5+1.5);E2=knee(sh,hn,ln,ln,-1 if hn[1]<sh[1]+14 else 1);dn=(hn-E2)/max(.1,np.hypot(*(hn-E2)));pn=np.array([-dn[1],dn[0]]);sh_=-.07*(i==0);c.limb(sh,E2,5.2,5.4,ROBE,dp,sh_);c.limb(E2,E2+dn*ln*.62,5.6,5.8,ROBE,dp+.5,sh_+.03)
        for j in range(5): q=E2+dn*ln*(.08+j*.135);l=17+((j*3)%4)*5;c.path([q,low(q-[1.5+sw*.8,l*.55]),low(q-[4+sw*1.6+2*np.sin(bt+j),l])],3.1,.7,ROBE,dp-.5,sh_-.05*(j%2))
        c.limb(E2+dn*ln*.6,hn,2.2,1.6,BONE,dp+3,sh_);c.limb(hn-dn*4-pn*2.4,hn-dn*4+pn*2.4,1.5,1.5,GLD,dp+5)
        cl=P.get('claw',0.) if i else P.get('claw2',P.get('claw',0.))
        for j in range(4): a=(j-1.5);f1=hn+dn*(4+cl*3)+pn*a*(1.7+cl*1.4);f2=f1+dn*(4+cl*9)+pn*(a*(.6+cl*1.8)-cl*2.4);c.limb(hn+pn*a*1.1,f1,1.3,1.1,BONE,dp+6,sh_);c.limb(f1,f2,1.1,.5,BONE,dp+6,sh_+.05)
        for j in range(7 if i else 9): q=hn-dn*4-[sw*.35*j*.4+np.sin(bt+j*.5)*.5,4+j*4.4];q[1]>1 and (c.ball(q,1.5,1.2,GLD,dp+5,0),c.limb(q+[0,1],q-[0,1.4],.5,.5,GLD,dp+4))
    # the bundle
    if P.get('crib',1.)>.5:
        b=(M+N)/2+fw*4+up*4 if 'claw2' not in P else N+fw*7+up*6;t=np.radians(P.get('rock',0.)+14);u=np.array([np.cos(t),np.sin(t)]);n=np.array([-u[1],u[0]]);c.ball(b,14,7.6,SWA,27,.0,-t)
        for j in range(3): q=b-u*(9-j*6.);c.path([q-n*6.4,q+u*2.4,q+n*6.4+u*5],.6,.6,SWA,33.6,-.13)
        c.ball(b+u*11,6.6,6.8,SWA,30,.04);c.ball(b+u*12.4+n*.6,4.1,4.6,VOID,37);c.path([b-u*12,low(b-u*17-n*7),low(b-u*18-n*(17+sw))],2.6,.8,SWA,27,-.06)
    # veil and skull
    c.limb(ch+up*3,hd-hf*3-hu*3,6.5,7.5,VEIL,13,-.03)
    for i in range(9):
        v=i/8.;p0=hd-hf*(2+v*8)+hu*(9-v*7);L=30+v*16+((i*5)%3)*6;c.path([p0,p0-hf*(5+v*4)-hu*10,low(p0-hf*(8+v*8)-hu*L*.7-[sw*1.5,0]),low(p0-hf*(9+v*13)-hu*L-[sw*3+2*np.sin(bt+i),0])],4.6,1.1,VEIL,15-v*5+(i%2)*1.6,(.05 if i%2 else -.06))
    c.ball(hd-hf*1.4+hu*2.4,12.6,13,VEIL,14,.02,-ha);c.path([hd+hf*8+hu*10,hd-hf*1+hu*14.4,hd-hf*11+hu*8],2.1,2.6,VEIL,27,.07);c.ball(hd+hf*4-hu*.8,8.4,11,VOID,20,0,-ha)
    sg=P.get('sing',0);c.ball(hd+hf*4+hu*3,7.4,6.6,BONE,30,.02);c.limb(hd+hf*4-hu*2,hd+hf*8.4-hu*2.6,3.4,2.8,BONE,30,.0);c.limb(hd+hf*4.6-hu*(7+sg*2),hd+hf*8.4-hu*(8.4+sg*2.4),2.2,1.9,BONE,30,-.05)
    c.ball(hd+hf*8+hu*1.6,2.3,2.7,VOID,39);c.ball(hd+hf*2.4+hu*1.4,1.8,2.3,VOID,39);c.ball(hd+hf*10.8-hu*2.2,.9,1.3,VOID,39)
    for j in range(4): q=hd+hf*(4.8+j*1.5)-hu*(5+j*.3);c.limb(q,q-hu*.9,.55,.5,VOID,37)
    c.path([hd+hf*8.4-hu*.4,hd+hf*8.8-hu*5,hd+hf*7.6-hu*13],.8,.5,RED,41,.05);bare>.3 and c.ball(hd+hf*8.2+hu*1.6,1.2,1.2,EMBER,44,.1)
    return c.done(LOOK[who])
LOOPS=('idle','walk','glide','kneel','pray','shed','hour','rain','lull','hold','gape')
DRAWN=('windup','reap_up','hook_up','claw_up','lift','draw','spread','raise','reach','lull_up','slam_up','aim')      # drawn back before a blow
def full(anims,big):
    """many pictures from few poses"""
    o={}
    for q,ps in anims.items():
        b=q.rstrip('2');base=anims.get('idle'+q[len(b):],anims['idle'])[0];k=getattr(ps,'keys',())
        if b in LOOPS: o[q]=turning(ps,(16 if len(ps)>4 else 8) if b!='walk' else (20 if len(ps)==10 else 16))
        elif b=='hurt': o[q]=flinch(base,ps[0],8)
        elif b in DRAWN and len(k)==2: o[q]=gather(k[0],k[1],14)
        elif k: o[q]=flow(k,dict(death=20,rest=12,recover=12,turn_up=8,back=12).get(b,14 if len(ps)>5 else 11))
        else: o[q]=flow(ps,max(6,int(len(ps)*1.5)),.0)
    if 'walk' in o:
        for q in range(4): o['set'+(str(q) if q else '')]=flow([o['walk'][q*len(o['walk'])//4],o['idle'][0]],6)      # coming to rest, from wherever the legs were
    if 'glide' in o:
        for e in('','_2'): o['set'+e]=flow([o['glide'+e[1:]][0],o['idle'+e[1:]][0]],7)
    return o
def sheet(name,w,h,foot,k,anims,cols=8,fn=None):
    if len(sys.argv)>2 and name not in sys.argv[2:]: return
    fr=[];info={};draw=fn or dict(hushed=hush,death=grim,mother=mourn).get(name,pose)
    for q,ps in full(anims,'').items(): info[q]=dict(start=len(fr),count=len(ps));fr+=[draw(p,w,h,foot,k,name) for p in ps]
    pack(O,name,fr,w,h,foot,info,4096 if w>300 else 2048)
sheet('famine',336,216,(180,208),1.0,dict(idle=breathe(ST,10),walk=walk(10,ST),reap_up=seq(6,ST,back),reap=seq(7,back,thru,low,past),turn_up=seq(4,past,mk(**{**past,'side':1})),back=seq(6,mk(**{**past,'side':1}),rise,over),lift=seq(6,ST,high),plant=seq(5,high,plant,plant),draw=seq(5,ST,draw0),gape=breathe(gape,6,2.6),rest=seq(5,past,ST),rest3=seq(6,over,ST),hurt=[ouch,mix(ouch,ST,.4)],kneel=breathe(down,8),impaled=[stab,mix(stab,down,.3),mix(stab,down,.6)],death=seq(9,stab,d1,d2)))
hop=dict(hem=.8)
sheet('reaper',190,120,(100,114),.58,dict(idle=breathe(ST,8,2.2),walk=walk(10,ST,24,12),windup=seq(6,ST,back),strike=seq(6,back,thru,low,past),recover=seq(5,past,ST),hurt=[ouch,mix(ouch,ST,.4)],kneel=breathe(down,8),impaled=[stab,mix(stab,down,.3),mix(stab,down,.6)],death=seq(9,stab,d1,d2)))
HS=dict(hip=(0,46),chest=(4,80),head=(12,97),M=(27,58),a=91,f1=(8,0),f2=(-9,0),look=-14,sway=0,dep=20,grip=48,eye=1.)
hm=lambda **q:{**HS,**q};ho=lambda B,n,am=1.4:[{**B,'chest':(B['chest'][0],B['chest'][1]+np.sin(i/n*6.283)*am),'head':(B['head'][0]+np.sin(i/n*6.283-.5)*am*.4,B['head'][1]+np.sin(i/n*6.283-.6)*am*1.2),'sway':B['sway']+np.sin(i/n*6.283-1)*.8} for i in range(n)]
def march(n):
    o=[]
    for i in range(n):
        p=i/n;f=lambda q:((15*(1-4*q) if q<.5 else 15*(-1+4*(q-.5))),0. if q<.5 else 5*np.sin((q-.5)*6.283));b=abs(np.sin(p*6.283))*2;o.append(hm(f1=f(p),f2=f((p+.5)%1),hip=(0,44+b),chest=(7,77+b),head=(16,93+b*.7),M=(29+np.sin(p*6.283)*2,56+b),a=88+np.sin(p*6.283)*3,sway=3+np.sin(p*12.566)*1.3))
    return o
hp=hm(hip=(-6,20),chest=(3,52),head=(14,65),M=(20,40),a=90,f1=(12,0),f2=(-26,2),look=-46,eye=0.,grip=52)
hr=hm(hip=(-8,49),chest=(-9,83),head=(-1,101),M=(3,88),a=118,f1=(14,0),f2=(-16,0),look=4,sway=-3,grip=44);hd1=hm(hip=(4,40),chest=(22,68),head=(36,78),M=(42,38),a=-6,f1=(26,0),f2=(-18,0),look=-30,sway=6,grip=36);hd2=hm(hip=(5,36),chest=(25,61),head=(39,69),M=(43,27),a=-22,f1=(27,0),f2=(-18,0),look=-38,sway=4,grip=34)
hw=hm(hip=(-6,45),chest=(-9,78),head=(0,95),M=(-14,58),a=160,f1=(13,0),f2=(-16,0),look=-6,sway=-3,grip=40);hs1=hm(hip=(5,42),chest=(17,73),head=(30,87),M=(38,50),a=62,f1=(24,0),f2=(-17,0),look=-20,sway=6,grip=42);hs2=hm(hip=(7,41),chest=(22,71),head=(36,83),M=(44,42),a=8,f1=(27,0),f2=(-17,0),look=-22,sway=7,grip=40)
hh=hm(hip=(-6,45),chest=(-11,77),head=(-8,95),M=(18,62),a=104,look=18,sway=4,f1=(10,0),f2=(-15,0));hk=hm(hip=(-4,20),chest=(9,50),head=(24,58),M=(27,38),a=96,f1=(18,0),f2=(-26,2),look=-40,eye=0.);hi=hm(hip=(-6,22),chest=(-2,55),head=(4,72),M=(26,42),a=100,f1=(18,0),f2=(-26,2),look=26)
hx1=hm(hip=(-4,14),chest=(14,34),head=(30,38),M=(34,24),a=40,f1=(20,0),f2=(-28,2),look=-46,eye=0.);hx2=hm(hip=(-6,9),chest=(18,13),head=(38,12),M=(44,8),a=4,f1=(18,1),f2=(-30,2),look=-24,eye=0.)
sheet('hushed',200,140,(108,132),.60,dict(idle=ho(HS,8),pray=ho(hp,8,.8),rise=seq(7,hp,{**hp,'eye':1.,'look':0},HS),walk=march(10),windup=seq(6,HS,hr),slam=seq(5,hr,hd1,hd2),lift=seq(5,hd2,HS),draw=seq(6,HS,hw),sweep=seq(6,hw,hs1,hs2),after=seq(5,hs2,HS),hurt=[hh,mix(hh,HS,.4)],kneel=ho(hk,8),impaled=[hi,mix(hi,hk,.3),mix(hi,hk,.6)],death=seq(9,hi,hx1,hx2)))
DS=dict(hip=(0,60),chest=(5,98),head=(14,119),M=(36,72),a=90,look=-12,sway=0,wing=0.,veil=0.,grip=52,dep=22,side=1,beat=0.,N=(30,60),free=0)
dm=lambda **q:{**DS,**q}
def hover(B,n,am=1.6,beat=0.): return [{**B,'chest':(B['chest'][0]+np.sin(i/n*6.283)*.6,B['chest'][1]+np.sin(i/n*6.283)*am),'head':(B['head'][0]+np.sin(i/n*6.283-.5)*.8,B['head'][1]+np.sin(i/n*6.283-.6)*am*1.2),'M':(B['M'][0],B['M'][1]+np.sin(i/n*6.283-.3)*am*.6),'sway':B['sway']+np.sin(i/n*6.283-1)*1.6,'beat':i/n*6.283*beat} for i in range(n)]
gl=dm(hip=(-4,60),chest=(8,96),head=(20,115),M=(38,72),a=84,sway=5,look=-16,wing=.15)
db=dm(hip=(-8,58),chest=(-10,96),head=(4,115),M=(-12,84),a=150,look=-14,sway=-3,wing=.3);dt=dm(hip=(5,54),chest=(22,88),head=(38,103),M=(46,50),a=30,look=-22,sway=7,wing=.35);dl=dm(hip=(9,50),chest=(28,81),head=(45,93),M=(50,30),a=-6,look=-26,sway=8,wing=.3);dp=dm(hip=(7,51),chest=(25,83),head=(42,96),M=(40,26),a=-20,look=-22,sway=5,wing=.2)
dp2={**dp,'side':-1};dr=dm(hip=(4,57),chest=(10,95),head=(24,115),M=(44,82),a=62,side=-1,look=2,sway=4,wing=.4);do=dm(hip=(-2,60),chest=(-3,99),head=(10,120),M=(8,108),a=122,side=-1,look=8,sway=-3,wing=.4)
dw=dm(hip=(-2,64),chest=(0,104),head=(9,126),M=(30,92),a=84,N=(-30,98),free=1,look=8,sway=-2,wing=1.);dh=dm(hip=(-1,63),chest=(1,103),head=(9,126),M=(24,122),a=90,N=(28,74),free=1,look=16,sway=-1,wing=.45)
dx=dm(hip=(-7,57),chest=(-10,94),head=(-3,115),M=(26,76),a=106,look=20,sway=5,wing=.3);dk=dm(hip=(-4,26),chest=(12,62),head=(28,74),M=(36,48),a=92,look=-34,wing=.1);di=dm(hip=(-5,30),chest=(4,67),head=(13,87),M=(34,52),a=100,look=24,wing=.55)
de1=dm(hip=(-3,22),chest=(10,56),head=(23,71),M=(32,40),a=96,look=-30,wing=.3,N=(20,52),free=1);de2=dm(hip=(-4,16),chest=(8,48),head=(20,57),M=(34,16),a=8,look=-46,wing=0.,N=(18,40),free=1);v2=lambda q:{**q,'veil':1.}
AN=dict(idle=hover(DS,10),glide=hover(gl,10),hook_up=seq(6,DS,db),hook=seq(7,db,dt,dl,dp),turn_up=seq(4,dp,dp2),back=seq(6,dp2,dr,do),spread=seq(6,DS,dw),shed=hover(dw,6,2.2,1.),**{'raise':seq(6,DS,dh)},hour=hover(dh,6,1.4,1.),rest=seq(5,dp,DS),rest3=seq(6,do,DS),hurt=[dx,mix(dx,DS,.4)],kneel=hover(dk,8))
A2={q+'2':each(v2,ps) for q,ps in AN.items()}
sheet('death',360,240,(182,212),1.0,dict(**AN,**A2,unveil=seq(5,DS,dh)+[v2(dh)]*4+seq(3,v2(dh),v2(dw)),impaled=[v2(p) for p in(di,mix(di,dk,.3),mix(di,dk,.6))],death=each(v2,seq(9,di,de1,de2))),10)
# ---- the Mother of Mourning
MS=dict(hip=(0,58),chest=(4,97),head=(13,119),M=(27,80),N=(20,72),look=-24,sway=0.,beat=0.,claw=0.,crib=1.,rock=0.,sing=0.,bare=0.,turn=0.)
mm=lambda **q:{**MS,**q}
def rock(B,n,am=1.6,r=0.,b=1.): return [{**B,'chest':(B['chest'][0]+np.sin(i/n*6.283)*.7,B['chest'][1]+np.sin(i/n*6.283)*am),'head':(B['head'][0]+np.sin(i/n*6.283-.5)*.9,B['head'][1]+np.sin(i/n*6.283-.6)*am*1.2),'M':(B['M'][0],B['M'][1]+np.sin(i/n*6.283-.3)*am),'N':(B['N'][0],B['N'][1]+np.sin(i/n*6.283-.3)*am),'rock':B['rock']+np.sin(i/n*6.283)*r,'sway':B['sway']+np.sin(i/n*6.283-1)*1.5,'beat':i/n*6.283*b,'turn':B['turn']+i/n*30} for i in range(n)]
mg=mm(hip=(-5,58),chest=(6,94),head=(18,114),M=(30,78),N=(23,70),sway=6,look=-26)
cu=mm(hip=(-8,58),chest=(-12,96),head=(-2,117),M=(-34,122),N=(14,70),look=-14,sway=-3,claw=1.,claw2=0.,rock=12);c1=mm(hip=(3,53),chest=(18,86),head=(32,103),M=(66,78),N=(18,60),look=-26,sway=7,claw=1.,claw2=0.);c2=mm(hip=(8,48),chest=(27,77),head=(44,91),M=(86,20),N=(22,52),look=-32,sway=9,claw=1.,claw2=0.);c3=mm(hip=(6,50),chest=(23,81),head=(38,96),M=(58,10),N=(20,56),look=-28,sway=5,claw=.8,claw2=0.)
b1=mm(hip=(4,56),chest=(12,94),head=(27,113),M=(76,70),N=(18,66),look=-4,sway=5,claw=1.,claw2=0.);b2=mm(hip=(-1,60),chest=(0,100),head=(12,122),M=(40,146),N=(16,72),look=8,sway=-2,claw=1.,claw2=0.)
nu=mm(hip=(-2,62),chest=(-1,102),head=(6,125),M=(34,150),N=(-34,146),look=18,sway=-1,claw=.9,crib=0.,sing=1.)
lu=mm(hip=(-1,60),chest=(3,99),head=(13,121),M=(58,112),N=(18,72),look=0,sway=1,claw=.7,claw2=0.,sing=1.)
su=mm(hip=(-5,64),chest=(-6,104),head=(3,126),M=(18,152),N=(2,150),look=10,sway=-3,claw=.6,crib=0.);s1=mm(hip=(4,48),chest=(20,80),head=(35,95),M=(62,48),N=(48,50),look=-34,sway=7,claw=.8,crib=0.);s2=mm(hip=(5,40),chest=(24,68),head=(40,80),M=(60,5),N=(42,5),look=-42,sway=4,claw=.6,crib=0.)
mo=mm(hip=(-6,57),chest=(-9,94),head=(-3,116),M=(20,90),N=(14,82),look=16,sway=5,rock=-14);mk_=mm(hip=(-5,24),chest=(11,58),head=(27,70),M=(38,34),N=(30,28),look=-44,sway=1);mi=mm(hip=(-5,28),chest=(3,65),head=(12,86),M=(34,72),N=(-20,60),look=30,crib=0.,claw=.7)
x1=mm(hip=(-3,22),chest=(10,54),head=(24,68),M=(34,36),N=(26,30),look=-40,crib=1.);x2=mm(hip=(-4,14),chest=(12,42),head=(27,50),M=(36,18),N=(28,14),look=-58,crib=1.,rock=-10)
gr=lambda q:{**q,'bare':1.,'crib':0.}
MA=dict(idle=rock(MS,10,1.6,7),glide=rock(mg,10,1.6,5),claw_up=seq(6,MS,cu),claw=seq(7,cu,c1,c2,c3),turn_up=seq(4,c3,mm(**{**c3,'M':(64,16)})),back=seq(6,c3,b1,b2),reach=seq(6,MS,nu),rain=rock(nu,6,2.),lull_up=seq(6,MS,lu),lull=rock(lu,8,1.8,9),slam_up=seq(6,MS,su),slam=seq(5,su,s1,s2,s2),rest=seq(5,c3,MS),rest3=seq(6,b2,MS),hurt=[mo,mix(mo,MS,.4)],kneel=rock(mk_,8,1.2,4))
MB={q+'2':each(gr,ps) for q,ps in MA.items()}
sheet('mother',360,240,(190,212),1.0,dict(**MA,**MB,unveil=seq(6,MS,su)+rock({**nu,'bare':1.},6,2.4),impaled=[gr(p) for p in(mi,mix(mi,mk_,.3),mix(mi,mk_,.6))],death=seq(9,{**mi,'bare':1.},{**x1,'bare':.5},{**x2,'bare':0.})),10)
