"""Caelen and Elara, drawn as one body that moves: every frame is posed from the same joints, and cape, coat and hair are cloth
that is dragged through the air from one frame to the next. python3 heroes.py <art folder>"""
import sys
_a=sys.argv[:];sys.argv=[_a[0],_a[1] if len(_a)>1 else '../art','nobody']
from smith import *
from scipy.interpolate import CubicSpline
OUT=sys.argv[1].rstrip('/')+'/'
W,H,FOOT,K=176,112,(96,94),.64        # drawn facing left, then turned round
V=lambda *q:np.array(q,float)
LOOK.update(
 # blade, dark suit, cape, armour, leather, void, ember, tabard
 caelen=[hx('3c4450 66707c 93a0ac b8c8d2 d6e6ee eefaff ffffff'),hx('0b090b 151214 211c1f 302a2d 453d41 5e5559 7c7377'),hx('1a040a 35070f 520c18 731321 942030 ad3040 c65058'),hx('17161b 2b292f 47444a 6d6b71 989aa0 c4d2da ecf8fe'),hx('1c0f0a 38200f 5a3417 7c4a20 9a6230 bb8548 dcb076'),hx('050304 080506 0c080a 120d0f 1a1416 241c1f 302629'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('1c050a 3a0810 5c0f1a 7e1826 9a2632 b63c42 d06a62')],
 # skin, coat, hair, rapier, trousers and boots, void, flame, trim
 elara=[hx('2e1c1a 5e3c36 8e6458 bf9284 e4bfae f6dccd fff2e8'),hx('10070e 200d1c 341630 4b2140 643052 7e4668 a0668a'),hx('2e2526 5a4b4a 8a7a77 b5a7a2 d8ccc6 efe8e2 ffffff'),hx('201d24 3c3842 5f5b66 8b8894 b7b6be dcdee2 ffffff'),hx('0d0908 19110f 291d19 3b2b26 503c34 6a5247 8a6e5f'),hx('050304 080506 0c080a 120d0f 1a1416 241c1f 302629'),hx('0e5266 1a8298 2fb4cc 66dcea a8f4f6 e0ffff ffffff'),hx('20130c 3e2616 604024 845c36 a87c4e c9a06e e8cc9c')])
# ---------------------------------------------------------------- cloth
class Rope:
    def __init__(s,n,l): s.n,s.l=n,l/(n-1.);s.p=None
    def step(s,a,air,dt,back,ph,flare=0.,lead=(-.3,-1.)):
        if s.p is None: d=V(*lead);d/=np.hypot(*d);s.p=np.array([a+d*s.l*i for i in range(s.n)]);s.v=s.p*0
        for _ in range(4):
            h=dt/4;q=s.p.copy();u=np.arange(s.n)/(s.n-1.);sp=np.hypot(*air);wave=np.stack([np.sin(ph-u*5.5)*.12*sp*u,np.cos(ph-u*5.)*.36*sp*u+np.sin(ph*1.-u*3)*5*u],1);s.v+=(V(-900*flare,-900)+(np.array(air)+wave-s.v)*6.2)*h;s.p=s.p+s.v*h;s.p[0]=a
            for _ in range(9):
                d=s.p[1:]-s.p[:-1];L=np.hypot(d[:,0],d[:,1])[:,None]+1e-6
                for i in range(s.n-1):
                    d=s.p[i+1]-s.p[i];L=np.hypot(*d)+1e-6;c=d*(1-s.l/L)
                    if i==0: s.p[1]-=c
                    else: s.p[i]+=c*.5;s.p[i+1]-=c*.5
                if back is not None: s.p[1:,0]=np.minimum(s.p[1:,0],back(s.p[1:,1]))
                s.p[:,1]=np.maximum(s.p[:,1],1.4)
            s.v=(s.p-q)/h;m=np.hypot(s.v[:,0],s.v[:,1])[:,None]+1e-6;s.v*=np.minimum(1,420/m)*.985
        return s.p.copy()
def frame_of(P):
    hip,ch=V(*P['hip']),V(*P['chest']);up=(ch-hip)/np.hypot(*(ch-hip));return hip,ch,V(*P['head']),up,V(up[1],-up[0])
def anchors(P,who):
    hip,ch,hd,up,fw=frame_of(P)
    if who=='caelen': return [ch+up*(6-i*1.6)-fw*(1.+i*1.5) for i in range(5)]+[hip+fw*(6.5-i*3.)-up*1 for i in range(2)]
    return [hip+up*3+fw*(3.5-i*2.6) for i in range(5)]+[hd-V(3.5,-1.)]
ROPES=dict(caelen=[(9,43),(9,50),(9,54),(9,52),(9,44),(4,15),(4,17)],elara=[(7,31),(7,37),(7,42),(7,42),(7,37),(10,42)])
def dress(ps,who,dt,air,loop,start=None):
    """hang the cloth on a run of poses. air: how the wind meets them, forward and up, for each frame"""
    n=len(ps);ro=[Rope(*q) for q in ROPES[who]];out=[None]*n;first=start or ps[0]
    f=lambda i: air(i/max(1,n-1)) if callable(air) else air
    if not loop:
        for j in range(26): _hang(ro,first,who,f(0) if start is None else (f(0)[0]*.6,f(0)[1]*.3),1/30.,j*.4)
    for j in range(n*(4 if loop else 1)):
        i=j%n;r=_hang(ro,ps[i],who,f(i),dt,(i/n*6.283*(2 if n>10 else 1)) if loop else j*.55);out[i]=r
    return [{**p,'cloth':c} for p,c in zip(ps,out)]
def _hang(ro,P,who,air,dt,ph):
    hip,ch,hd,up,fw=frame_of(P);an=anchors(P,who);o=[]
    for i,(r,a) in enumerate(zip(ro,an)):
        cape=who=='caelen' and i<5;braid=who=='elara' and i==5
        back=(lambda y,i=i: np.where(y>hip[1]-4,np.interp(y,[hip[1],ch[1]],[hip[0]-3,ch[0]-3]),hip[0]+4-i*1.6)) if cape else (lambda y:np.interp(y,[hip[1],ch[1],hd[1]],[hip[0]-7,ch[0]-5,hd[0]-4])) if braid else (lambda y,i=i: np.full_like(y,hip[0]+7.5-i*2.8)) if who=='elara' else None
        fan=[.55,.74,.93,1.12,1.32][i] if i<5 else (.42 if who=='caelen' else 1.);o.append(r.step(a,(air[0]*fan,air[1]*(.75 if i<5 else .4 if who=='caelen' else .7)),dt,back,ph+i*.7,flare=(i*.105 if i<5 else .10 if who=='elara' else -.02),lead=(-.1*i,-1)))
    return o
# ---------------------------------------------------------------- bodies
def boot(c,F,t,mat,z,tone,toe=8.): a=np.radians(t);d=V(np.cos(a),np.sin(a));n=V(-d[1],d[0]);c.limb(F+n*2.2-d*2.6,F+n*2.+d*2,2.9,2.6,mat,z,tone);c.limb(F+n*1.9+d*1,F+n*1.5+d*toe,2.5,1.5,mat,z,tone)
def ankle(F,t): a=np.radians(t);d=V(np.cos(a),np.sin(a));n=V(-d[1],d[0]);return F+n*5.4-d*1.6
def heavy(c,by,mats):
    f=c.limb;c.limb=lambda p,q,r0,r1,mat,*a: f(p,q,r0*(by if mat in mats else 1.),r1*(by if mat in mats else 1.),mat,*a)
def knight(P):
    BLD,SUIT,CAPE,ARM,LTH,TAB=BONE,ROBE,STRAW,STEEL,WOOD,SKIN;who=P.get('who','caelen');bw=P.get('broad',1.);c=Cel(*P.get('page',(W,H,FOOT,K)));heavy(c,1.2 if who=='general' else 1.,(ARM,SUIT));hip,ch,hd,up,fw=frame_of(P);M,N=V(*P['M']),V(*P['N']);a=np.radians(P['a']);D=V(np.cos(a),np.sin(a));S=V(-D[1],D[0]);cl=P['cloth'];hz=P.get('hand',20)
    # cape: strands woven between the hanging lines
    for j in range(17):
        u=j/16.*4;i=min(3,int(u));q=cl[i]*(1-(u-i))+cl[i+1]*(u-i);m=(len(q)-1)*(1.-(0,.13,.04,.19,.07,.0,.16)[j%7]);k=np.linspace(0,m,11);l=np.stack([np.interp(k,np.arange(len(q)),q[:,b]) for b in(0,1)],1);f=(j%4);c.path(l,3.3,1.9,CAPE,-5+(1.5 if f in(1,2) else -1.2)-j*.12,(.07,.03,-.05,-.14)[f]-.05*(j<3))
    # legs, the far one first
    for F,t,z,tn in((V(*P['r']),P.get('tr',0),-9,-.13),(V(*P['n']),P.get('tn',0),7,.0)):
        s=hip+fw*(1.6 if z>0 else -.6)-up*1;an=ankle(F,t);Q=knee(s,an,21.8,20.8,1);c.limb(s,Q,5.4,3.9,SUIT,z,tn);c.limb(s+(Q-s)*.30+fw*.8,s+(Q-s)*.86+fw*.8,4.6,3.7,ARM,z+1.4,tn-.12);c.limb(Q,an,3.9,2.7,ARM,z+1,tn);c.ball(Q+V(.8,0),3.9,3.7,ARM,z+3.6,tn+.05);c.limb(Q+(an-Q)*.25+V(1.2,0),an+V(1,0),1.4,1.1,ARM,z+4.4,tn+.10);boot(c,F,t,SUIT,z+.5,tn+.02);c.limb(F+V(0,3.6),F+V(4,2.6),1.8,1.4,ARM,z+3,tn-.08)
    # tabard
    for j in range(7): u=j/6.;q=cl[5]*(1-u)+cl[6]*u;c.path(q[:(4 if j%2 else 3)+0] if j%3 else q,2.3,1.7,TAB if j<5 else LTH,12.5 if j<5 else 10.5,(.02,-.07)[j%2])
    # body
    c.limb(hip-up*1,hip+up*7,6.8,6.4,SUIT,3);c.limb(hip+up*8,ch+up*1,6.4,8.4,ARM,3.5,-.05);c.ball(ch+fw*2.2-up*2,7.6,8.4,ARM,5.2,.02);[c.limb(hip+up*(6+j*3.6)-fw*5,hip+up*(6.+j*3.6)+fw*7,.8,.8,VOID,13.6,.05) for j in range(2)];c.limb(hip-fw*7+up*3,hip+fw*7.4+up*2.4,2.1,2.1,LTH,10.5,.03);c.ball(hip+fw*5+up*2.6,1.7,1.7,ARM,14,.16);c.limb(ch+up*5-fw*5,ch+up*5+fw*5,3.7,3.,CAPE,8.6,.0);c.limb(ch+up*3+fw*5,ch-up*7+fw*8,1.8,1.2,TAB,14.5,-.02)
    # far arm
    sh=ch+fw*2+up*1.5;E=knee(sh,N,17,16,-1);c.limb(sh,E,4.,3.3,ARM,-7,-.16);c.limb(E,N,3.3,2.7,ARM,-6.5,-.12);c.ball(N,2.9,2.8,SUIT,-4,.05)
    # sword
    if P.get('sword',1)>.5:
        L=P.get('len',43.);c.limb(M-D*7,M+D*3,1.3,1.3,LTH,hz);c.ball(M-D*8,1.9,1.9,ARM,hz,.08);c.limb(M+D*4-S*5.4,M+D*4+S*5.4,1.5,1.5,LTH,hz+3,.12);c.limb(M+D*5,M+D*(L-6),2.2*bw,1.9*bw,BLD,hz+.5,-.02);c.limb(M+D*(L-6),M+D*L,1.9*bw,.4,BLD,hz+.5,.05);c.limb(M+D*6+S*.8,M+D*(L-5)+S*.7,.7,.6,BLD,hz+2.6,.3)
    # near arm
    sh=ch-fw*2.4+up*1.8;E=knee(sh,M,17,16,P.get('elbow',-1));c.limb(sh,E,4.3,3.5,ARM,hz-6,.0);c.limb(E,M,3.6,2.9,ARM,hz-4,.02);c.ball(E,3.4,3.4,ARM,hz-2,.05);c.ball(M,3.1,2.9,SUIT,hz+2,.06);c.ball(sh+up*1.2,6.2,5.4,ARM,hz-3,.07);c.limb(sh-up*3.4-fw*4.6,sh-up*3.4+fw*5,1.1,1.1,ARM,hz+3.4,.0)
    # helm
    b=np.radians(P.get('look',0));f=V(np.cos(b),np.sin(b));g=V(-f[1],f[0])
    if who=='general':       # nothing above the collar but the dark, and what burns in it
        an_=-np.arctan2(up[1],up[0])+np.pi/2;c.limb(ch+up*4-fw*4.6,ch+up*4.6+fw*5.4,4.4,3.8,ARM,14,.02);c.limb(ch+up*5+fw*.6,ch+up*10+fw*.8,5.2,5.6,ARM,15,-.02);c.ball(ch+up*12.6+fw*.8,6.8,3.,LTH,18,.04,an_);c.ball(ch+up*13.2+fw*.8,5.1,1.9,VOID,24,0,an_);c.limb(ch+up*7-fw*5,ch+up*7+fw*6.4,.8,.8,LTH,21,.02)
        c.ball(sh-up*.6,7.,6.8,ARM,hz-1,.05);[c.limb(sh-up*(2.2+j*3.2)-fw*(6.-j*.6),sh-up*(1.6+j*3.2)+fw*(6.6-j*.6),.75,.75,LTH,hz+7.5,.04) for j in range(2)];c.ball(E,2.,2.,LTH,hz+5,.04)
        c.path([ch-up*3+fw*8,ch-up*8+fw*9.4,hip+up*8+fw*7.4],.9,.8,LTH,15,.05)
        for F,t,z in((V(*P['r']),P.get('tr',0),-9),(V(*P['n']),P.get('tn',0),7)): an=ankle(F,t);Q=knee(hip+fw*(1.6 if z>0 else -.6)-up*1,an,21.8,20.8,1);c.ball(Q+V(1.4,.6),2.4,3.,LTH,z+8,-.12*(z<0));c.limb(Q+(an-Q)*.2+V(3,0),an+V(2.6,1),.7,.7,LTH,z+7,-.12*(z<0))
    elif who=='guard':       # a bucket of iron with a cross cut in it
        c.limb(ch+up*5,hd-g*3,4.4,4.4,SUIT,6);c.limb(hd-g*5.6+f*.6,hd+g*4.6,5.6,5.9,ARM,14,.02);c.limb(hd+g*7-f*5.2,hd+g*7+f*5.2,1.5,1.5,ARM,19,.12);c.limb(hd+f*1.2+g*1.4,hd+f*6.4+g*1.4,1.,.95,VOID,25);c.limb(hd+f*4.4+g*4.6,hd+f*4.4-g*6.6,.8,.8,LTH,24,.06);[c.ball(hd+f*(1.4+j*1.5)-g*(3.4+j%2*1.5),.55,.55,VOID,24) for j in range(2)];c.ball(hd+f*5.+g*1.4,.75,.6,EMBER,29,.0)
        c.ball(sh+up*1.8,7.,5.6,ARM,hz-1,-.02);c.limb(sh-up*2.6-fw*6,sh-up*2.6+fw*6.2,.9,.9,LTH,hz+6,.0)
    else:
        b=np.radians(P.get('look',0));f=V(np.cos(b),np.sin(b));g=V(-f[1],f[0]);c.limb(ch+up*5,hd-g*3,4.2,4.2,SUIT,6);c.ball(hd,5.6,6.2,ARM,14,.12,-b);c.limb(hd-g*2.6+f*1,hd-g*4.6+f*3.6,3.3,1.9,ARM,14,.02);c.limb(hd+f*1.8+g*.2,hd+f*6.4-g*.4,1.05,.95,VOID,24);[c.limb(hd+f*(3.6+j*1.5)-g*3.,hd+f*(3.7+j*1.5)-g*4.8,.5,.5,VOID,23,.05) for j in range(2)];c.limb(hd+g*5.6-f*4,hd+g*6.2+f*1.6,.9,.8,ARM,22,.16);c.limb(hd-f*2.2+g*4,hd-f*2.8-g*3.4,.62,.62,ARM,22.6,-.22)
    return c.done(LOOK[who])
def lady(P):
    SK,COAT,HAIR,IRON,LEG,FL,TRIM=BONE,ROBE,STRAW,STEEL,WOOD,EMBER,SKIN;c=Cel(W,H,FOOT,K);hip,ch,hd,up,fw=frame_of(P);M,N=V(*P['M']),V(*P['N']);a=np.radians(P['a']);D=V(np.cos(a),np.sin(a));S=V(-D[1],D[0]);cl=P['cloth'];hz=P.get('hand',20)
    for j in range(17):       # the skirts of the coat
        u=j/16.*4;i=min(3,int(u));q=cl[i]*(1-(u-i))+cl[i+1]*(u-i);m=(len(q)-1)*(1.-(0,.11,.03,.16,.06,.0,.13)[j%7]);k=np.linspace(0,m,10);l=np.stack([np.interp(k,np.arange(len(q)),q[:,b]) for b in(0,1)],1);f=j%4;c.path(l,3.2,1.9,COAT if j not in(1,2) else TRIM,(3.5-j*.55)+(1.4 if f in(1,2) else -1.),(.06,.02,-.05,-.13)[f])
    for F,t,z,tn in((V(*P['r']),P.get('tr',0),-9,-.12),(V(*P['n']),P.get('tn',0),6.5,.0)):
        s=hip+fw*(1.4 if z>0 else -.4)-up*1;an=ankle(F,t);Q=knee(s,an,21.8,20.8,1);c.limb(s,Q,4.9,3.4,LEG,z,tn);c.limb(Q,an,3.3,2.2,LEG,z+.6,tn+.03);c.limb(Q+(an-Q)*.32,an,3.2,2.7,LEG,z+1.,tn-.07);boot(c,F,t,LEG,z+.5,tn-.02,8.);c.limb(Q+(an-Q)*.3-V(3,0),Q+(an-Q)*.3+V(3,0),.8,.8,TRIM,z+4,tn-.1)
    c.limb(hip-up*1,hip+up*8,6.2,5.,COAT,3.4,-.03);c.limb(hip+up*8,ch,5.,6.6,COAT,3.6,.0);c.ball(ch+fw*2.6-up*2.4,5.2,5.6,COAT,5.4,.05);c.limb(hip-fw*6+up*5.4,hip+fw*6+up*5,1.7,1.7,LEG,9.6,.06);c.ball(hip+fw*4.6+up*5.2,1.5,1.5,TRIM,13,.14);c.path([ch+up*5+fw*4,ch-up*2+fw*7,hip+up*7+fw*5.4],1.2,1.,TRIM,11.5,-.02);c.limb(ch+up*4-fw*4,ch+up*4.6+fw*4,2.9,2.6,COAT,8.,.08)
    # rapier
    if P.get('sword',1)>.5: L=P.get('len',45.);c.limb(M-D*5,M+D*3,1.2,1.2,LEG,hz);c.ball(M+D*3.4,2.9,2.9,IRON,hz+1.6,-.05);c.ball(M-D*5.6,1.5,1.5,TRIM,hz,.1);c.limb(M+D*4,M+D*L,1.25,.75,IRON,hz+.4,.08);c.limb(M+D*6+S*.6,M+D*(L-3)+S*.4,.62,.62,IRON,hz+2,.34)
    # the arm with the flame
    sh=ch+fw*2.4+up*1.4;E=knee(sh,N,16.5,15.5,-1);fr=P.get('fz',-6.);c.limb(sh,E,3.3,2.7,COAT,fr,-.08);c.limb(E,N-(N-E)*.16,2.7,2.3,COAT,fr+.6,-.04);c.ball(N,2.3,2.2,SK,fr+3,.02)
    fl=P.get('fl',1.)
    if fl>.1:
        ph=P.get('fp',0.);lean=P.get('flean',0.);b=N+V(1.,3.)
        for i in range(7): u=i/6.;w=(3.0*np.sin(np.pi*min(1,u*.72+.26))**.8)*fl;c.ball(b+V(lean*u*u*9+np.sin(ph+u*4)*1.3*u,u*9.5*fl),max(.7,w*(1-u*.72)),2.2*fl,EMBER,fr+20-u*2,-.22+.5*(1-u)-.12*u)
        c.ball(b+V(0,1.6),1.6*fl,2.2*fl,EMBER,fr+24,.6)
    # hair: a long braid tied with black
    q=cl[5];k=np.linspace(0,len(q)-1,19);l=np.stack([np.interp(k,np.arange(len(q)),q[:,b]) for b in(0,1)],1)
    for i in range(18): c.limb(l[i],l[i+1],2.9-i*.07,2.8-i*.07,HAIR if i not in(14,15) else VOID,9.5+(i%2)*.8,(.24 if i%3 else -.04)-.004*i)
    sh=ch-fw*2+up*1.4;E=knee(sh,M,16.5,15.5,P.get('elbow',-1));c.limb(sh,E,3.6,2.9,COAT,hz-6,.03);c.limb(E,M-(M-E)*.14,2.9,2.4,COAT,hz-4,.05);c.ball(M,2.4,2.3,SK if P.get('bare') else LEG,hz+2.6,.1);c.ball(sh+up*.6,4.3,3.8,COAT,hz-4.4,.07)
    b=np.radians(P.get('look',0));f=V(np.cos(b),np.sin(b));g=V(-f[1],f[0]);c.limb(ch+up*4,hd-g*3,2.4,2.3,SK,7,-.1);c.ball(hd+f*1.7-g*.5,4.4,5.5,SK,18,.34,-b);c.ball(hd+f*5.8-g*1.,.8,.9,SK,21,.4);c.limb(hd+f*3.7+g*.3,hd+f*4.9+g*.3,.62,.55,VOID,27,.2);c.limb(hd+f*3.7-g*3.4,hd+f*4.7-g*3.3,.5,.45,SK,25,-.36)
    c.ball(hd-f*2.8+g*2.1,5.1,5.2,HAIR,20,.20);c.limb(hd-f*1.+g*5.,hd+f*3.+g*4.4,2.,1.4,HAIR,21,.28);c.limb(hd-f*1.4+g*2,hd-f*2.4-g*3.4,2.1,1.5,HAIR,21,.12);c.limb(hd-f*4+g*4.6,hd+f*1.8+g*5.8,.8,.7,HAIR,27,.2)
    return c.done(LOOK['elara'])
# ---------------------------------------------------------------- moving
B0=dict(hip=(-1,45.5),chest=(0,68),head=(3,83),n=(-7,0),r=(7,0),tn=0.,tr=0.,M=(3,44),a=-54.,N=(8,49),look=-3.,hand=20.)
E0={**B0,'hip':(-1,45.5),'chest':(0,67),'head':(3.5,82),'M':(-7,45),'a':-108.,'N':(19,56),'fl':1.,'fp':0.,'fz':-6.}
def p_(B,**q): return {**B,**q}
def tl(n,*ks,end=True):
    """poses at given moments, joined by a curve that eases through them"""
    ts=[k[0] for k in ks];o=[]
    for i in range(n):
        u=i/(n-1. if end else n);j=max(0,min(len(ks)-2,int(np.searchsorted(ts,u,'right'))-1));x=np.clip((u-ts[j])/(ts[j+1]-ts[j]),0,1);e=ks[j+1][2] if len(ks[j+1])>2 else 'io';o.append(mix(ks[j][1],ks[j+1][1],dict(io=x*x*(3-2*x),out=1-(1-x)**2.6,lin=x,**{'in':x**2.2})[e]))
    return o
FX=CubicSpline([0,.10,.22,.36,.50,.64,.78,.90,1],[21,12,-3,-20,-27,-13,8,21,21],bc_type='periodic');FY=CubicSpline([0,.10,.22,.36,.50,.64,.78,.90,1],[1.5,0,0,3,19,25,17,8,1.5],bc_type='periodic');FT=CubicSpline([0,.10,.22,.36,.50,.64,.78,.90,1],[16,0,-4,-46,-74,-46,-6,16,16],bc_type='periodic')
def legs(p,step=1.,lift=1.):
    g=lambda q:((float(FX(q%1))*step,max(0.,float(FY(q%1)))*lift),float(FT(q%1)));(n,tn),(r,tr)=g(p),g(p+.5);bob=-np.cos(p*12.566-.95)*2.6;return dict(n=n,tn=tn,r=r,tr=tr),bob
def run(B,n,who,lean=1.):
    o=[]
    for i in range(n):
        p=i/n;L,b=legs(p);s=np.sin(p*6.283+.35);b2=-np.cos(p*12.566-1.35)*2.2;q={**B,**L,'hip':(-1,42.5+b),'chest':(12*lean+s*.5,62.5+b*1.0),'head':(23*lean+s*.4,74.+b2),'look':-6-b*.5,'hand':20.}
        if who=='caelen': q.update(M=(2+s*8,45+b+abs(s)*2),a=-24+s*9-b*1.5,N=(16-s*17,50+b+max(0,-s)*8))
        else: q.update(M=(-9+s*9,43+b+max(0,s)*3),a=-158+s*8,N=(31+s*2.5,52+b2*1.2),flean=-1.4,fp=p*12.566)
        o.append(q)
    return o
def loop(B,n,am=1.,**ex):
    o=[]
    for i in range(n):
        p=i/n*6.283;s=np.sin(p);c_=lambda d:np.sin(p-d);q={**B,'chest':(B['chest'][0]+s*.25*am,B['chest'][1]+s*1.1*am),'head':(B['head'][0]+c_(.5)*.5*am,B['head'][1]+c_(.45)*1.35*am),'M':(B['M'][0]+c_(.7)*.35*am,B['M'][1]+c_(.7)*.9*am),'N':(B['N'][0]+c_(.8)*.4*am,B['N'][1]+c_(.8)*1.1*am),'hip':(B['hip'][0],B['hip'][1]+c_(-.2)*.35*am),'a':B['a']+c_(1.)*1.3*am,'fp':p*2};q.update({k:(f(p) if callable(f) else f) for k,f in ex.items()});o.append(q)
    return o
def on_legs(ps,p0,span,step=.86):
    """the same blow, struck on the run: the arms keep their part, the feet keep walking"""
    o=[]
    for i,q in enumerate(ps): L,b=legs(p0+span*i/(len(ps)-1.),step,.8);dy=min(0,q['hip'][1]-45)*.35-2.5+b-(q['hip'][1]-45.5);dx=-q['hip'][0]*.7;m=lambda a,k=1.:(a[0]+dx*k,a[1]+dy);o.append({**q,**L,**{k:m(q[k]) for k in('hip','chest','head','M','N')}})
    return o
def in_air(ps,n=(9,17),r=(-10,9),tn=-22,tr=-48,up=2): return [{**q,'n':(n[0]+q['hip'][0]*.4,n[1]+up),'r':(r[0]+q['hip'][0]*.4,r[1]+up),'tn':tn,'tr':tr,**{k:(q[k][0],q[k][1]+(47-q['hip'][1])*.8+up) for k in('hip','chest','head','M','N')}} for q in ps]
def tumble(B,n,who):
    o=[]
    for i in range(n):
        u=i/(n-1.);t=np.clip((u-.10)/.72,0,1);t=t*t*(3-2*t)*.55+t*.45;an=-t*6.283;co,si=np.cos(an),np.sin(an);c0=V(0,21+4*np.sin(u*np.pi));R=lambda x,y:tuple(c0+V(x*co-y*si,x*si+y*co));q={**B,'hip':R(-9,-6),'chest':R(-3,12),'head':R(9,15),'n':R(11,-11),'r':R(6,-15),'tn':np.degrees(an)-20,'tr':np.degrees(an)-30,'M':R(13,0),'N':R(14,-3),'a':np.degrees(an)-128,'look':np.degrees(an)-46,'len':38.};o.append(q)
    a=p_(B,hip=(4,33),chest=(16,49),head=(28,55),n=(16,0),r=(-16,2),tr=-40,M=(18,30),a=-20,N=(26,32),look=-26);z=p_(B,hip=(-4,34),chest=(6,55),head=(15,67),n=(14,0),r=(-12,1),tr=-30,M=(8,38),a=-30,N=(18,44),look=-10)
    o[0]=mix(a,o[0],.35);o[-2]=mix(o[-2],z,.55) if abs(o[-2]['look']+406)>200 else z;o[-1]=z;o[-2]=mix(p_(z,hip=(-6,27),chest=(4,45),head=(15,54),look=-24),z,.3);return o
LOOK.update(
 guard=[hx('2b2a2c 4a4a4e 6d6e72 92949a b4b6ba d3d2cc f2ecda'),hx('0a090b 141216 201d22 2f2b31 443f44 5c555a 7a7276'),hx('0f0b09 1f160f 35260f 4f3a18 6e5324 8c6e38 ae9156'),hx('101013 1d1e24 2f3138 484b54 676a71 8f8d86 c0b395'),hx('150e0a 2a1c12 47321c 6b4f28 927040 b8955e dcc08c'),hx('050304 080506 0c080a 120d0f 1a1416 241c1f 302629'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('0f0b09 21170f 37270f 52401c 6e5628 8a6e3c a68c5a')],
 general=[hx('221a22 40333a 6a5858 968276 c0ab94 e2d0ae fff6dc'),hx('08060a 110d13 1c161f 2a222d 3e3340 574a57 756674'),hx('14040a 2a0610 460b1a 641424 861f30 a63a44 c86664'),hx('0d0a10 18141c 29232d 3f3742 5a505b 7f7074 b39c8c'),hx('24120a 4a2a12 7a4c1c ab742c d6a348 f2cf7c fff2c2'),hx('050304 080506 0c080a 120d0f 1a1416 241c1f 302629'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('16050a 300812 500f1c 701a28 8e2a34 a8474a c87a70')])
def make(who):
    C=who=='caelen';B=B0 if C else E0;q=lambda **k:p_(B,**k);ag=q(hip=(-3,42),chest=(2,64),head=(8,78),n=(-14,0),r=(13,0),M=(12,54),a=48,N=(14,60)) if C else q(hip=(-3,42),chest=(1,63),head=(7,77),n=(-13,0),r=(13,0),M=(9,57),a=16,N=(-13,62),fz=-6)
    A={}
    def put(name,ps,dt,air=(0,0),lp=False,start=None): A[name]=dress(ps,who,dt,air,lp,start)
    v=154/K if C else 196/K;RUN=run(B,16,who)
    put('idle',loop(B,16),.11,(-14,0),True)
    tired=q(hip=(-3,41),chest=(6,60),head=(14,71),n=(-9,0),r=(9,0),look=-22,**(dict(M=(13,40),a=-74,N=(12,46)) if C else dict(M=(8,41),a=-80,N=(16,49),fl=.6)))
    put('tired',loop(tired,14,1.7),.09,(-14,0),True)
    if C: g1=q(chest=(-1,69),head=(2,84),M=(13,62),a=88,N=(12,60),look=-2);g2=q(chest=(1,68),head=(6,81),M=(13,66),a=90,N=(13,62),look=-16)
    else: g1=q(N=(17,70),fl=1.6,look=8);g2=q(N=(15,58),fl=.45,look=-14,head=(5,81))
    put('gesture',tl(24,(0,B),(.2,g1),(.36,g1),(.5,g2),(.72,g2),(1,B)),.12,(-14,0))
    put('run',RUN,.05 if C else .047,(-v,0),True)
    put('start',tl(5,(0,q(hip=(0,43),chest=(6,65),head=(13,79))),(1,RUN[2]),end=False),.03,lambda u:(-v*u,0),start=B)
    skid=q(hip=(-9,38),chest=(-10,60),head=(-4,75),n=(-16,0),r=(17,1),tr=10,look=2,**(dict(M=(3,40),a=-34,N=(8,58)) if C else dict(M=(-18,47),a=-150,N=(12,62),flean=1.)))
    put('stop',tl(8,(0,mix(RUN[0],skid,.5)),(.25,skid,'out'),(.5,skid),(1,B)),.03,lambda u:(-v*max(0,1-u*2.4),0),start=RUN[0])
    tw=q(hip=(5,38),chest=(4,60),head=(3,74),n=(17,0),r=(-13,0),tr=-20,look=-4,**(dict(M=(13,43),a=-150,N=(-4,50)) if C else dict(M=(10,46),a=-30,N=(-10,58),flean=1.2)))
    put('turn',tl(6,(0,tw),(.45,mix(tw,RUN[3],.35)),(1,RUN[4])),.028,lambda u:(v*.7*(1-u*1.6),0),start=tw)
    # the air: a push, a stretch, a held breath, the fall
    arms=(lambda M,a,N:dict(M=M,a=a,N=N)) if C else (lambda M,a,N:dict(M=(M[0]-16,M[1]+2),a=a-126,N=(N[0]+6,N[1]+4)))
    r0=q(hip=(3,48),chest=(9,71),head=(15,86),n=(-13,7),tn=-62,r=(10,20),tr=-20,look=8,**arms((-1,52),-52,(20,68)));r1=q(hip=(1,48),chest=(6,70),head=(12,85),n=(-10,13),tn=-52,r=(12,23),tr=-16,look=5,**arms((0,51),-42,(19,64)))
    ap=q(hip=(-1,46),chest=(5,67),head=(11,81),n=(-6,16),tn=-40,r=(13,21),tr=-10,look=-4,**arms((5,53),-26,(17,58)));f0=q(hip=(-2,47),chest=(2,69),head=(7,83),n=(-9,8),tn=-30,r=(12,14),tr=-4,look=-14,**arms((10,62),-6,(16,66)));f1=q(hip=(-3,48),chest=(0,70),head=(5,84),n=(-8,2),tn=-22,r=(10,8),tr=2,look=-20,**arms((13,69),10,(15,75)))
    cr=q(hip=(-2,33),chest=(6,53),head=(13,66),n=(-11,0),r=(12,0),look=-10,**arms((9,38),-32,(18,44)))
    put('rise',tl(6,(0,mix(cr,r0,.75)),(.3,r0),(1,r1)),.05,lambda u:(-60,-430*(1-u*.5)),start=cr)
    put('apex',tl(8,(0,r1),(.5,ap),(1,f0)),.05,lambda u:(-60,-200+420*u),start=r1)
    put('fall',loop(f1,8,.8),.05,(-90,300),True)
    put('land',tl(7,(0,mix(f1,cr,.7)),(.25,p_(cr,hip=(-2,30),chest=(7,49),head=(15,61))),(1,B)),.032,lambda u:(0,260*(1-u*2) if u<.5 else 0),start=f1)
    rl=mix(cr,RUN[1],.5);put('landrun',tl(4,(0,mix(f1,rl,.8)),(1,RUN[3]),end=False),.03,(-v,60),start=f1)
    back=q(hip=(2,39),chest=(-1,61),head=(2,76),n=(-11,0),r=(13,0),look=0,**(dict(M=(-12,45),a=200,N=(14,55)) if C else dict(M=(-12,50),a=170,N=(15,62))))
    put('swap',tl(8,(0,q(hip=(-1,36),chest=(3,56),head=(7,69),look=-24)),(1,B)),.035,lambda u:(0,-200*(1-u)))
    if C:
        # ---- three blows. A short breath, the whole body behind it, and the blade arrives before the eye does
        w1=p_(ag,hip=(-8,42),chest=(-8,64),head=(-1,78),M=(-15,74),a=152,N=(13,64),look=-2);s1=p_(ag,hip=(4,38),chest=(12,58),head=(21,70),n=(-19,1),tn=-26,r=(21,0),M=(29,60),a=12,N=(-6,52),look=-8);t1=p_(s1,hip=(6,37),chest=(16,56),head=(25,67),M=(24,43),a=-34,N=(-10,50));e1=p_(t1,M=(17,40),a=-46,chest=(12,57),head=(20,69))
        w2=p_(t1,M=(4,36),a=-128,chest=(8,56),head=(17,68),N=(16,52),hip=(2,37));s2=p_(s1,hip=(6,40),chest=(12,62),head=(18,76),M=(30,66),a=24,N=(-8,54),look=4);t2=p_(s2,hip=(6,42),chest=(8,65),head=(13,80),M=(18,86),a=98,look=8);e2=p_(t2,M=(8,84),a=122)
        w3=p_(ag,hip=(-9,43),chest=(-11,66),head=(-6,81),M=(-14,86),a=168,N=(-6,82),n=(-17,0),r=(10,5),tr=14,look=6);s3=p_(s1,hip=(9,35),chest=(20,53),head=(30,62),M=(34,52),a=2,N=(26,48),r=(26,0),n=(-20,2),look=-14);t3=p_(s3,hip=(10,31),chest=(22,47),head=(32,54),M=(31,27),a=-28,N=(22,28));e3=p_(t3,M=(28,28),a=-24,hip=(8,32))
        put('cut1',tl(14,(0,mix(ag,w1,.7)),(.14,w1,'out'),(.26,s1,'in'),(.40,t1,'out'),(.62,e1),(1,mix(e1,B,.75))),.026,start=B);put('cut2',tl(14,(0,mix(e1,w2,.6)),(.14,w2,'out'),(.27,s2,'in'),(.42,t2,'out'),(.64,e2),(1,mix(e2,B,.75))),.026,start=e1);put('cut3',tl(16,(0,mix(e2,w3,.6)),(.18,w3,'out'),(.29,s3,'in'),(.40,t3,'out'),(.70,e3),(1,mix(e3,B,.7))),.028,start=e2)
        wu=p_(ag,hip=(-1,38),chest=(4,58),head=(10,71),M=(14,34),a=-60,N=(12,46),look=26);su=p_(ag,hip=(1,45),chest=(3,68),head=(7,83),M=(22,84),a=62,N=(-8,58),look=40);tu=p_(su,hip=(1,47),chest=(0,70),head=(2,86),M=(2,98),a=112,look=44);eu=p_(tu,M=(-8,93),a=136)
        wd=q(hip=(-1,49),chest=(3,70),head=(9,83),M=(-4,86),a=138,N=(8,80),n=(2,21),tn=-24,r=(13,23),tr=-10,look=-40);sd=p_(wd,M=(20,60),a=-24,chest=(8,68),head=(16,79));td=p_(wd,hip=(-3,50),chest=(6,69),head=(15,77),M=(7,40),a=-94,N=(-9,62),n=(-9,24),tn=-60,look=-56);ed=p_(td,M=(-3,41),a=-122)
        hw=p_(ag,hip=(-10,38),chest=(-14,60),head=(-9,76),M=(-14,82),a=176,N=(-7,79),n=(-19,0),r=(13,3),tr=12,look=4);hs=p_(s3,hip=(13,34),chest=(25,51),head=(35,60),M=(38,54),a=8,N=(31,52),r=(31,0),n=(-20,3),tn=-40);ht=p_(hs,hip=(13,28),chest=(27,41),head=(38,46),M=(34,19),a=-16,N=(26,22),look=-26)
        put('heavy',tl(20,(0,mix(ag,hw,.4)),(.26,hw,'out'),(.42,p_(hw,hip=(-12,37),M=(-16,84),a=184)),(.50,hs,'in'),(.56,ht,'out'),(.78,ht),(1,mix(ht,B,.7))),.031,start=B)
        g=p_(ag,hip=(-6,40),chest=(-4,62),head=(2,76),M=(14,58),a=98,N=(15,68),look=-2);put('parry',tl(9,(0,mix(ag,g,.6)),(.18,p_(g,M=(17,60),a=92),'out'),(.65,g),(1,mix(g,B,.7))),.047,start=B)
        put('roll',tumble(B,12,who),.03,(-250,0),start=cr);gr=q(hip=(-8,47),chest=(-2,68),head=(2,83),n=(9,28),tn=52,r=(9,12),tr=62,M=(12,86),a=70,N=(13,72),look=-10)
        put('wall',loop(gr,6,.6),.09,(0,120),True);sw=None
    else:
        ch1=p_(ag,hip=(-9,41),chest=(-10,62),head=(-4,76),M=(-14,62),a=4,N=(12,62),n=(-17,0),r=(10,0),look=-2);LG=lambda y,a,hy=0:p_(ag,hip=(10,33+hy),chest=(20,52+hy),head=(29,63+hy),n=(-24,2),tn=-34,r=(27,0),M=(47,y),a=a,N=(-9,58+hy),look=-4,flean=-1.2,hand=22)
        l1,l2,l3=LG(56,-1),LG(44,-5,-2),LG(66,5,1)
        for nm,l,y in(('cut1',l1,62),('cut2',l2,50),('cut3',l3,70)): c_=p_(ch1,M=(-14,y));o_=p_(l,M=(l['M'][0]-15,l['M'][1]),hip=(5,36),chest=(12,56),head=(20,68));put(nm,tl(14,(0,mix(ag if nm=='cut1' else o_,c_,.65)),(.14,c_,'out'),(.24,l,'in'),(.44,p_(l,M=(l['M'][0]+1,l['M'][1]))),(.7,o_),(1,mix(o_,B,.7))),.019,start=B)
        wu=p_(ag,hip=(-1,38),chest=(2,58),head=(6,71),M=(4,50),a=70,N=(13,50),look=24);su=p_(ag,hip=(1,46),chest=(3,69),head=(6,84),M=(12,92),a=84,N=(-12,58),look=44);tu=p_(su,M=(9,95),a=92);eu=p_(tu,M=(5,84),a=100)
        wd=q(hip=(-1,50),chest=(3,71),head=(8,84),M=(2,78),a=-88,N=(-12,74),n=(2,22),tn=-24,r=(13,24),tr=-10,look=-40);sd=p_(wd,M=(10,44),a=-84,chest=(6,69),head=(14,79),look=-56);td=p_(sd,M=(9,42),a=-88);ed=p_(td,M=(6,52))
        hw=p_(ag,hip=(-3,36),chest=(-4,56),head=(2,69),M=(-16,56),a=-160,N=(9,46),n=(-14,0),r=(12,0),fl=1.5,look=-24);hs=p_(ag,hip=(0,46),chest=(1,69),head=(3,85),M=(-22,72),a=160,N=(15,94),fl=2.1,look=28);ht=p_(ag,hip=(3,33),chest=(12,51),head=(22,60),M=(-14,60),a=170,N=(24,22),fl=1.7,look=-34,n=(-18,1),r=(19,0))
        put('heavy',tl(20,(0,mix(ag,hw,.4)),(.22,hw,'out'),(.42,hs),(.52,ht,'in'),(.78,ht),(1,mix(ht,B,.7))),.031,start=B);put('parry',tl(9,(0,ag),(1,B)),.047)
        d0=q(hip=(4,34),chest=(17,46),head=(29,52),n=(-19,4),tn=-50,r=(18,3),tr=-6,M=(-9,45),a=176,N=(33,33),look=-8,flean=-2.);d1=q(hip=(4,25),chest=(23,33),head=(37,37),n=(-37,13),tn=-84,r=(-24,7),tr=-78,M=(-9,31),a=178,N=(42,18),look=-4,flean=-2.4)
        put('dash',tl(10,(0,mix(B,d0,.7)),(.2,d1,'out'),(.72,d1),(1,mix(d1,RUN[1],.6))),.026,(-640,0),start=B);gl=q(hip=(-3,50),chest=(2,72),head=(8,86),n=(-10,9),tn=-52,r=(5,17),tr=-34,M=(-18,72),a=160,N=(25,76),fl=1.2,look=-14);put('glide',loop(gl,10,1.6),.08,(-190,170),True)
        cw=p_(ag,hip=(-6,42),chest=(-6,64),head=(0,78),N=(-1,62),fl=1.7,M=(-16,54),a=196,fz=18.);cs=p_(ag,hip=(4,40),chest=(9,61),head=(16,74),N=(35,66),fl=.7,M=(-14,58),a=176,n=(-17,0),r=(18,0),fz=18.);put('cast',tl(9,(0,mix(ag,cw,.6)),(.25,cw,'out'),(.42,cs,'in'),(.75,p_(cs,fl=.3)),(1,mix(cs,B,.7))),.04,start=B)
    put('cutup',tl(12,(0,mix(ag,wu,.6)),(.14,wu,'out'),(.27,su,'in'),(.42,tu,'out'),(.66,eu),(1,mix(eu,B,.75))),.028,start=B)
    put('airup',in_air(tl(12,(0,mix(ag,wu,.6)),(.14,wu,'out'),(.27,su,'in'),(.42,tu,'out'),(.66,eu),(1,mix(eu,ap,.6)))),.028,(-50,60),start=ap)
    put('airdown',tl(12,(0,mix(ap,wd,.6)),(.14,wd,'out'),(.26,sd,'in'),(.40,td,'out'),(.7,ed),(1,mix(ed,f0,.7))),.028,(-40,260),start=ap)
    bare=lambda nm:[{k:x for k,x in f.items() if k!='cloth'} for f in A[nm]]
    for nm in('cut1','cut2','cut3'): b=bare(nm);n=len(b);A[nm+'run']=dress(on_legs(b,.05 if nm=='cut1' else .55 if nm=='cut2' else .05,.5),who,.026,(-v*.62,0),False,RUN[1])
    for nm in('cut1','cut2'): A['air'+nm[3]]=dress(in_air(bare(nm)),who,.026,(-60,90),False,ap)
    pl=q(hip=(-3,54),chest=(1,74),head=(6,87),n=(-5,28),tn=-46,r=(7,32),tr=-32,M=(9,55),a=-90,N=(8,62),look=-50,hand=20.);put('plunge',loop(pl,4,.5),.04,(-20,420),True)
    dk=q(hip=(-2,42),chest=(-1,63),head=(2,78),look=14,**(dict(N=(14,80),M=(2,42),a=-60) if C else dict(N=(13,79),fl=.0,M=(-8,45))));put('drink',tl(12,(0,B),(.3,dk),(.75,p_(dk,look=22)),(1,B)),.055)
    ow=q(hip=(-6,43),chest=(-12,63),head=(-13,78),n=(-9,3),tn=-20,r=(11,7),tr=18,look=26,**(dict(M=(8,60),a=30,N=(8,72)) if C else dict(M=(-26,64),a=150,N=(8,70),fl=.5)));put('hurt',tl(6,(0,ow),(.5,p_(ow,chest=(-10,63),head=(-7,76),look=2)),(1,mix(ow,B,.5))),.05,(150,140),start=B)
    kn=q(hip=(-7,24),chest=(1,45),head=(9,57),n=(-21,2),tn=-64,r=(12,0),look=-34,**(dict(M=(17,40),a=-88,N=(15,45),len=40.) if C else dict(M=(-3,24),a=-150,N=(17,36),fl=.7)));put('kneel',tl(10,(0,mix(B,kn,.15)),(1,kn)),.05,start=B);A['pray']=dress(loop(kn,8,.7),who,.12,(-10,0),True)
    d2=q(hip=(-10,13),chest=(6,24),head=(16,29),n=(-26,3),tn=-80,r=(6,2),tr=-10,look=-54,**(dict(M=(25,6),a=-3,N=(18,5)) if C else dict(M=(20,5),a=-2,N=(23,8),fl=.3)));d3=q(hip=(-12,7),chest=(10,9),head=(23,10),n=(-37,4),tn=-86,r=(-30,3),tr=-88,look=-18,**(dict(M=(35,4),a=2,N=(29,4)) if C else dict(M=(28,4),a=0,N=(36,5),fl=0.)))
    put('die',tl(14,(0,ow),(.3,kn),(.5,kn),(.75,d2),(1,d3,'in')),.075,start=ow)
    c1=q(hip=(1,47),chest=(3,69),head=(7,84),n=(-4,8),tn=-14,r=(9,20),tr=-8,look=22,**(dict(M=(11,70),a=-96,N=(13,92)) if C else dict(M=(9,72),a=-100,N=(13,92),fl=.4)));c2=p_(c1,n=(4,20),r=(5,8),M=(10,90),N=(14,72));put('climb',[mix(c1,c2,.5-.5*np.cos(i/8*6.283)) for i in range(8)],.06,(0,-90),True)
    rp=q(hip=(-7,43),chest=(1,65),head=(6,79),n=(-20,16),tn=-64,r=(-9,18),tr=-52,look=30,**(dict(N=(17,97),M=(-7,54),a=-140) if C else dict(N=(17,97),fl=.0,M=(-15,56),a=-160)));put('reel',loop(rp,6,1.),.05,(-260,-260),True)
    fw_=p_(ag,hip=(-10,38),chest=(-10,60),head=(-3,74),M=(-18,62),a=6,N=(-6,60),n=(-19,0),r=(11,0),look=-4);fs=p_(ag,hip=(13,34),chest=(23,53),head=(32,65),M=(44,56),a=4,N=(36,55),n=(-20,3),tn=-36,r=(29,0),look=-6);fp_=p_(ag,hip=(-8,38),chest=(-6,60),head=(1,74),M=(-4,58),a=-2,N=(12,60),n=(-18,0),r=(14,0));fe=p_(ag,M=(16,44),a=-52,look=-20)
    put('finish',tl(28,(0,mix(ag,fw_,.5)),(.10,fw_,'out'),(.30,p_(fw_,hip=(-12,37))),(.325,fs,'in'),(.66,p_(fs,hip=(12,34))),(.70,fp_,'in'),(.82,fe,'out'),(1,mix(fe,B,.8))),.058,start=B)
    return A
def save(who):
    A=make(who);draw=knight if who=='caelen' else lady;fr=[];info={};st=A['idle'][0];rest=[st]*16;rest[8]=A['die'][7];rest[15]=A['pray'][0];fr=[f for f in rest]        # 0, 8 and 15 are used by the pictures between chapters
    for nm,ps in A.items(): info[nm]=[len(fr),len(ps)];fr+=ps
    rows=(len(fr)+7)//8;X=np.zeros((rows*H,8*W,4),np.uint8);Y=X.copy();memo={}
    for i,p in enumerate(fr):
        if id(p) not in memo: a,b=draw(p);a=a[:,::-1];b=b[:,::-1].copy();b[...,0]=255-b[...,0];b[a[...,3]==0]=0;memo[id(p)]=(a,b)
        a,b=memo[id(p)];y,x=i//8*H,i%8*W;X[y:y+H,x:x+W]=a;Y[y:y+H,x:x+W]=b
        if a[0,:,3].any() or a[:,0,3].any() or a[:,-1,3].any() or a[-1,:,3].any(): print(who,'touches the edge',[n for n,(s,c) in info.items() if s<=i<s+c],i)
    Image.fromarray(X).save(OUT+who+'.png');Image.fromarray(Y).save(OUT+who+'_n.png');json.dump(dict(rows=rows,anims=info),open(OUT+who+'.json','w'));print(who,len(fr),X.shape)
if __name__=='__main__':
    for who in (_a[2:] or ['caelen','elara']): save(who)
