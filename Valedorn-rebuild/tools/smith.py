"""Builds skeleton-and-cloth figures from joints, shades them like the scenery, and writes their sprite sheets.
Famine, and the Starved Reapers who still work his fields. python3 smith.py <art folder>"""
import sys,json,numpy as np,cv2
from PIL import Image
O=sys.argv[1]+'/'
hx=lambda s:np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],np.float32)
BONE,ROBE,STRAW,STEEL,WOOD,VOID,EMBER,SKIN=range(8)
LOOK=dict(famine=[hx('1d1512 3d2f25 65523d 917b58 bba67a dccda0 f7efcf'),hx('0d090b 1a1215 2b1d20 40292a 5b3a34 7a5243 9a7055'),hx('22150b 452b12 72491b a06f2a c9963f e6c263 fbe9a4'),hx('14151b 2b2f3a 4b5361 747f8c a2adb3 cdd4d1 f6f6ea'),hx('150d0b 2b1b13 452c1c 624129 82593a a47a52 c49d72'),hx('060405 090506 0d0708 120a0a 1a0e0c 26140f 321a12'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('1c1311 3a2822 5a4235 7b5f4a 9d8061 bda37f dcc8a2')],
 reaper=[hx('1a1512 382d25 5b4b3c 82705a a99679 cbbb9a ece2c6'),hx('0f0c0b 201916 352a22 4e3f31 6a5742 877157 a58e70'),hx('1f150c 402a14 694720 936930 ba8f49 d9b76e f3dea2'),hx('15110f 2e2520 4f4138 77645a 9f8e80 c6b9a8 ece6d6'),hx('150d0b 2b1b13 452c1c 624129 82593a a47a52 c49d72'),hx('060405 090506 0d0708 120a0a 1a0e0c 26140f 321a12'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('1c1412 392a23 58443a 786150 98806a b8a186 d6c4a8')])
class Cel:
    """forward is to the left on the page; heights are measured up from the feet"""
    def __init__(s,w,h,foot,k): s.w,s.h,s.f,s.k=w,h,foot,k;s.z=np.full((h,w),-99.,np.float32);s.m=np.full((h,w),-1,int);s.t=np.zeros((h,w),np.float32);s.yy,s.xx=np.mgrid[0:h,0:w].astype(np.float32)
    def at(s,p): return s.f[0]-p[0]*s.k,s.f[1]-p[1]*s.k
    def lay(s,mask,z,mat,tone=0.):
        a=mask&(z>s.z);s.z[a]=(z if not np.isscalar(z) else np.full_like(s.z,z))[a];s.m[a]=mat;s.t[a]=(tone if not np.isscalar(tone) else np.full_like(s.t,tone))[a]
    def limb(s,p,q,r0,r1,mat,dep=0.,tone=0.,flat=1.):
        x0,y0=s.at(p);x1,y1=s.at(q);r0*=s.k;r1*=s.k;dx,dy=x1-x0,y1-y0;l=dx*dx+dy*dy+1e-6;u=np.clip(((s.xx-x0)*dx+(s.yy-y0)*dy)/l,0,1);d2=(s.xx-x0-u*dx)**2+(s.yy-y0-u*dy)**2;r=np.maximum(.62,r0+(r1-r0)*u);s.lay(d2<r*r,dep+np.sqrt(np.maximum(0,r*r-d2))*flat,mat,tone)
    def path(s,pts,r0,r1,mat,dep=0.,tone=0.):
        n=len(pts)-1
        for i in range(n): s.limb(pts[i],pts[i+1],r0+(r1-r0)*i/n,r0+(r1-r0)*(i+1)/n,mat,dep,tone)
    def ball(s,p,rx,ry,mat,dep=0.,tone=0.,ang=0.):
        x0,y0=s.at(p);c,n=np.cos(ang),np.sin(ang);X=(s.xx-x0)*c+(s.yy-y0)*n;Y=-(s.xx-x0)*n+(s.yy-y0)*c;q=(X/(rx*s.k))**2+(Y/(ry*s.k))**2;s.lay(q<1,dep+np.sqrt(np.maximum(0,1-q))*min(rx,ry)*s.k,mat,tone)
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
        d[k]=(b if u>.5 else a) if k in('free','side','elbow','dep') else tuple(np.array(a,float)*(1-u)+np.array(b,float)*u) if isinstance(a,tuple) else a*(1-u)+b*u
    return d
ez=lambda u:u*u*(3-2*u)
def seq(n,*keys): return [mix(keys[min(len(keys)-2,int(i/(n-1.)*(len(keys)-1)))],keys[min(len(keys)-2,int(i/(n-1.)*(len(keys)-1)))+1],ez(i/(n-1.)*(len(keys)-1)-min(len(keys)-2,int(i/(n-1.)*(len(keys)-1))))) for i in range(n)]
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
def sheet(name,w,h,foot,k,anims,cols=8):
    fr=[];info={}
    for q,(ps) in anims.items(): info[q]=dict(start=0,count=len(ps),frames=list(range(len(fr),len(fr)+len(ps))));fr+=[pose(p,w,h,foot,k,name) for p in ps]
    rows=(len(fr)+cols-1)//cols;A=np.zeros((rows*h,cols*w,4),np.uint8);B=A.copy()
    for i,(a,b) in enumerate(fr):
        y,x=i//cols*h,i%cols*w;A[y:y+h,x:x+w]=a;B[y:y+h,x:x+w]=b
        if a[0,:,3].any() or a[:,0,3].any() or a[:,-1,3].any(): print(name,'touches the edge',i,[q for q in info if i in info[q]['frames']])
    Image.fromarray(A).save(O+name+'.png');Image.fromarray(B).save(O+name+'_n.png');json.dump(dict(w=w,h=h,cols=cols,rows=rows,foot=list(foot),anims=info),open(O+name+'.json','w'));print(name,len(fr),A.shape)
sheet('famine',336,216,(180,208),1.0,dict(idle=breathe(ST,10),walk=walk(10,ST),reap_up=seq(6,ST,back),reap=seq(7,back,thru,low,past),turn_up=seq(4,past,mk(**{**past,'side':1})),back=seq(6,mk(**{**past,'side':1}),rise,over),lift=seq(6,ST,high),plant=seq(5,high,plant,plant),draw=seq(5,ST,draw0),gape=breathe(gape,6,2.6),rest=seq(5,past,ST),hurt=[ouch,mix(ouch,ST,.4)],kneel=breathe(down,8),impaled=[stab,mix(stab,down,.3),mix(stab,down,.6)],death=seq(9,stab,d1,d2)))
hop=dict(hem=.8)
sheet('reaper',190,120,(100,114),.58,dict(idle=breathe(ST,8,2.2),walk=walk(10,ST,24,12),windup=seq(6,ST,back),strike=seq(6,back,thru,low,past),recover=seq(5,past,ST),hurt=[ouch,mix(ouch,ST,.4)],kneel=breathe(down,8),impaled=[stab,mix(stab,down,.3),mix(stab,down,.6)],death=seq(9,stab,d1,d2)))
