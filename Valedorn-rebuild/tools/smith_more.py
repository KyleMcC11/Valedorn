"""Three more who will not lie down: the Gallows Hound, the Last Arbalest, and the Unwed. python3 smith_more.py <art folder>"""
import sys,numpy as np
if len(sys.argv)<3: sys.argv+=['hound','archer','unwed']
from smith import *
LOOK.update(
 # bone, hide, mane, iron, tongue, dark, ember, rope
 hound=[hx('1b1412 3a2c26 624e41 8d7461 b69c82 d9c5a6 f6ecd2'),hx('0e0a0c 1d1519 32252a 4c3a3b 6a534e 8c7265 b09a85'),hx('0a080b 150f14 251b21 3a2a2e 55403e 756055 998370'),hx('0e0f14 23252e 3f434f 646a76 9095a0 bfc2c6 eeeee6'),hx('220a0d 4a141a 7a2428 a83b38 cc6150 e6937a fac8ac'),hx('060405 090506 0d0708 120a0a 1a0e0c 26140f 321a12'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('1d130c 3c2918 624627 8b683b b28d55 d2b27b eed8ab')],
 # bone, coat, scarf, steel, wood, dark, ember, leather
 archer=[hx('1a1413 392d28 614f43 8c7563 b59c83 d8c3a5 f5ead0'),hx('0b0a10 171520 272434 3b374c 545066 757086 a19ba9'),hx('19060b 380d14 611a1f 8f2c2b b94a3b db7d5b f5bd8d'),hx('0e0f14 23252e 3f434f 646a76 9095a0 bfc2c6 f2f2ea'),hx('150d0b 2b1b13 452c1c 624129 82593a a47a52 c49d72'),hx('060405 090506 0d0708 120a0a 1a0e0c 26140f 321a12'),hx('7a2408 b8420c e8741a ff9d2e ffc45a ffe49a ffffff'),hx('140d0b 291a14 432b1f 62432e 836043 a5815e c8a883')],
 # bone, gown, veil, gold, hair, dark, light, ribbon
 unwed=[hx('1c1f2a 3d4452 666e78 929a9d bcc1bb dfe0d2 fbfaec'),hx('141a28 28344a 42536e 657994 8fa2b5 bccad2 eef4f0'),hx('1c2638 36475f 566c86 7f96aa a9bcc6 d3dfe0 ffffff'),hx('1c0f08 402511 704619 a87328 d9a342 f5d077 fff4c4'),hx('07080f 0e111d 191e2f 282f45 3c4660 566280 7a87a4'),hx('04050a 070912 0b0e1a 111524 192033 253049 36455f'),hx('2a4c7a 4a7ab0 7fb0dc b5daf2 dcf0fa f4fbff ffffff'),hx('2a060c 5a0f1a 921c28 c93440 ee5a58 ff9484 ffd2c0')])
V=lambda *q:np.array(q,float)
low=lambda p:V(p[0],max(p[1],2.))
def beast(P,w,h,foot,k,who):
    """a hound cut down from the gallows with the rope still on it"""
    HIDE,MANE,IRON,TNG,ROPE=ROBE,STRAW,STEEL,WOOD,SKIN;c=Cel(w,h,foot,k);A=lambda n:np.array(P[n],float);hp,ch,hd=A('hip'),A('chest'),A('head');d=(ch-hp)/np.hypot(*(ch-hp));n=V(-d[1],d[0]);L=np.hypot(*(ch-hp));ar=P.get('arch',0.);sw=P.get('sway',0.);R=np.random.default_rng(4)
    spine=[hp+d*L*u+n*(5+ar*np.sin(u*np.pi)) for u in np.linspace(0,1,9)]
    # legs, the far pair first
    for i,(f,front,z) in enumerate(((P['f2'],1,-6),(P['b2'],0,-6),(P['f1'],1,8),(P['b1'],0,8))):
        F=V(*f);t=-.10 if z<0 else .02
        if front: s=ch-n*3+d*(1 if z>0 else 4);E=knee(s,F+[-1,8],13,13,-1);c.limb(s,E,4.4,2.7,HIDE,z,t);c.limb(E,F+[-1,7],2.4,1.6,BONE if z>0 else HIDE,z,t);c.limb(F+[-1,7],F+[1,2],1.6,1.8,HIDE,z,t)
        else: s=hp-n*1-d*1;K=knee(s,F+[-4,11],14,14,1);c.limb(s,K,5.6,3.2,HIDE,z,t);c.limb(K,F+[-5,11],2.8,1.7,HIDE,z,t);c.limb(F+[-5,11],F+[0,2],1.7,1.7,BONE if z>0 else HIDE,z,t)
        for j in range(3): c.limb(F+[0,2],F+[5+j*.4,.9+j*.9],1.3,.7,BONE,z+1,t)
    # tail: a whip of bone
    T=np.radians(P.get('tail',160));q=[spine[0]+V(np.cos(T+u*.5),np.sin(T+u*.5))*u*24+V(0,-sw*u*3) for u in np.linspace(0,1,8)];c.path(q,2.2,.7,BONE,0,-.04)
    # the barrel: ribs through the hide
    c.path([a-n*6 for a in spine],5.2,9.4,HIDE,1.);c.path([hp+d*L*u-n*(5+3*u) for u in np.linspace(.35,1,7)],5.5,7.6,VOID,2.2)
    for j in range(6): b=hp+d*L*(.42+j*.105)+n*(3+ar*.8);wd=9+j*1.1;c.path([b+d*(2.6*np.sin(v*2.6))-n*(wd*1.7*v) for v in np.linspace(0,1,7)],1.35,1.,BONE,10.5+j*.12,-.04)
    for j in range(7): v=j/6.;b=hp+d*L*v*.52-n*3;c.limb(b,b-n*(7+((j*3)%4)*2)-[sw*1.4,0],3.2,1.2,HIDE,9-abs(v-.5)*2,(.03 if j%2 else -.05))     # torn flank
    for a in spine: c.ball(a+n*1.2,1.9,1.9,BONE,12,.04)
    # mane
    for j in range(12): v=j/11.;b=spine[-1]+(hd-spine[-1])*v*.7-d*(1-v)*7+n*(2-v*1);dr=n*.7-d*.9;dr/=np.hypot(*dr);c.limb(b,b+dr*(9+((j*5)%4)*2)-[sw,0],2.6,.6,MANE,13+(j%2),(.05 if j%2 else -.07))
    c.limb(ch+n*2,hd-V(2,2),6.6,4.4,HIDE,12,-.02);c.limb(ch-n*6+d*4,ch-n*12+d*2-[sw,0],4,1.4,MANE,11,-.06)
    # the noose
    m=ch+(hd-ch)*.52;u=(hd-ch)/np.hypot(*(hd-ch));e=V(-u[1],u[0]);c.path([m+e*6.6*np.cos(v)+u*2.*np.sin(v) for v in np.linspace(0,np.pi,9)],1.7,1.7,ROPE,20,.03);b=m-e*6;c.path([b,b+V(-1-sw,-5),b+V(-3-sw*2,-11),b+V(-6-sw*3,-15)],1.5,1.2,ROPE,20,.0);c.ball(b+V(-6-sw*3,-15.5),1.8,2.2,ROPE,20,.05)
    # the skull
    a=np.radians(P.get('look',-10));f=V(np.cos(a),np.sin(a));g=V(-f[1],f[0]);jw=P.get('jaw',.1);ja=a-jw*.75;jf=V(np.cos(ja),np.sin(ja));jg=V(-jf[1],jf[0])
    c.limb(hd-g*3,hd-g*3+jf*13,2.6,1.4,BONE,15,-.06);[c.limb(hd-g*2.+jf*(4+j*2.4),hd-g*2+jf*(4+j*2.4)+jg*2.6,.8,.4,BONE,16,.12) for j in range(4)];jw>.3 and c.limb(hd-g*2.6+jf*3,hd-g*2.6+jf*(9+jw*3),1.6,1.1,TNG,14.5)
    c.ball(hd,6.,5.4,BONE,19,.0,-a);c.path([hd+f*2+g*.6,hd+f*8+g*.2,hd+f*14.5-g*.6],4.,2.1,BONE,19,.02);c.ball(hd+f*15.4+g*.4,1.5,1.5,VOID,24)
    for j in range(5): c.limb(hd+f*(5+j*2.2)-g*2.2,hd+f*(5+j*2.2)-g*(5.4-(j%2)*1.2),.9,.4,BONE,21,.14)
    c.ball(hd+f*3.4+g*1.2,2.3,1.9,VOID,26);c.ball(hd+f*3.8+g*1.2,1.15,1.05,EMBER,30,.1);c.limb(hd+f*7+g*1,hd+f*12+g*.3,.6,.5,VOID,24)
    for s in(0,1): c.limb(hd-f*(2+s*2)+g*3.6,hd-f*(8+s*2)+g*(8-s*3+P.get('ear',0)),2.6,.5,HIDE,18+s*3,-.04+s*.07)
    return c.done(LOOK[who])
def shot(P,w,h,foot,k,who):
    """a soldier who was told to hold the wall, and was never told to stop"""
    COAT,SCRF,STL,LTH=ROBE,STRAW,STEEL,SKIN;c=Cel(w,h,foot,k);A=lambda n:np.array(P[n],float);hip,ch,hd,M=A('hip'),A('chest'),A('head'),A('M');sw=P.get('sway',0.);up=(ch-hip)/np.hypot(*(ch-hip));fw=V(up[1],-up[0]);a=np.radians(P['a']);D=V(np.cos(a),np.sin(a));S=V(-D[1],D[0]);dw=P.get('draw',1.);dp=P.get('dep',20)
    # the arbalest
    c.limb(M-D*17-S*2.5,M-D*6,2.6,2.4,WOOD,dp);c.limb(M-D*6,M+D*22,2.3,1.9,WOOD,dp);c.limb(M-D*4+S*2,M+D*21+S*2,.8,.8,STL,dp+3,.05);n0=M+D*21
    for s in(-1,1): c.path([n0+S*s*q-D*(q*q*(.030+.022*dw)) for q in np.linspace(0,19,9)],2.3,1.2,STL,dp+2,.04)
    e=[n0+S*s*19-D*(361*(.030+.022*dw)) for s in(-1,1)];nk=M+D*(21-10-9*dw);[c.limb(q,nk+S*2,.6,.6,SCRF,dp+3,.2) for q in e];c.path([n0+D*2-S*3,n0+D*7-S*2,n0+D*7+S*2,n0+D*2+S*3],1.,1.,STL,dp+1)
    if dw>.5: c.limb(nk+S*2.4,n0+D*7+S*2.4,1.,.9,WOOD,dp+5,.1);c.limb(n0+D*7+S*2.4,n0+D*13+S*2.4,2.1,.3,STL,dp+6,.18);c.limb(nk+S*2.4,nk+D*4+S*4.6,1.2,.5,SCRF,dp+6,.1)
    # legs in cracked boots
    for i,F in enumerate((A('f1'),A('f2'))): z=5 if i==0 else -4;t=0 if i==0 else -.09;s=hip+fw*(3 if i==0 else -3);K=knee(s,F+[0,6],25,24,1);c.limb(s,K,5,3.8,COAT,z,t);c.limb(K,F+[0,4],4.2,3.4,LTH,z+1,t);c.limb(F+[-2,2.4],F+[9,1.8],3,2.2,LTH,z+1,t);c.ball(K,3.6,4,STL,z+3,t);c.limb(K-[2,6],K-[-2,6],1.,1.,LTH,z+4,-.1)
    # the skirts of a long coat, burnt at the hem
    for i in range(13): u=i/12.;v=u*2-1;t0=hip+fw*v*8+up*5;l=30-abs(v)*3+((i*5)%4)*3;x1=hip[0]+v*15-3-sw*(2+abs(v)*3);y1=max(5,hip[1]-l);c.path([t0+(V(x1,y1)-t0)*[q**.8,q]+[np.sin(q*4+i+sw)*.8,0] for q in np.linspace(0,1,7)],3.7,1.6,COAT,(6-abs(v)*7+(i%2)*2.2)*k*1.3 if abs(v)<.35 or v<0 else 7-abs(v)*5,(-.07 if i%2 else .02)-.05*(v<-.3))
    c.limb(hip,ch,8.5,10,COAT,3);c.ball(ch-up*5+fw*2.5,7.5,10.5,STL,6,-.10,np.arctan2(up[1],up[0])*-1+np.pi/2);[c.limb(ch-up*(q)+fw*8.5,ch-up*(q+1)-fw*4,.7,.7,VOID,15,.05) for q in(4,9)]
    c.limb(hip-fw*9+up*4,hip+fw*9+up*3,2.,2.,LTH,13,.02);c.ball(hip+fw*4+up*3.4,2.2,2.2,STL,16,.1)
    # quiver on the hip
    q0=hip-fw*7+up*2;q1=q0+V(-9,-17);c.limb(q0+V(2,4),q1,3.8,3.,LTH,12,-.04);[c.limb(q0+V(2+j*1.8,5),q0+V(5+j*2.2,14-j%2*2),1.,.9,SCRF if j%2 else BONE,11.5,.06) for j in range(-1,3)]
    # arms
    for i,(sh,hn,z) in enumerate(((ch-fw*3-up*2,M+D*9-S*2.4,2.),(ch+fw*5-up*2,M-D*7-S*2.5,dp-2))):
        if P.get('fall') is not None and i==0: hn=np.array(P['fall'],float)
        E=knee(sh,hn,19,18,-1);c.limb(sh,E,4.6,3.7,COAT,z,-.07*(i==0));c.limb(E,hn,3.6,2.8,LTH,z+1,-.05*(i==0));c.ball(hn,2.7,2.5,LTH,z+4,.03);i and [c.limb(sh+up*(3-j*3)-fw*3,sh+up*(2-j*3)+fw*5,3.2-j*.5,2.6-j*.5,STL,z+7-j,.03-.04*j) for j in range(3)]
    # scarf, jaw, kettle hat
    for i in range(3): c.path([ch+up*4-fw*3,ch+up*3-fw*(11+i*2)-[sw,i*1.],ch+up*(1-i*3)-fw*(20+i*3)-[sw*2.4,-np.sin(sw+i)*3]],2.8,.9,SCRF,10-i,-.05*i)
    c.limb(ch+up*3-fw*4,ch+up*4+fw*7,4.6,4.4,SCRF,15,.02);b=np.radians(P.get('look',0));f=V(np.cos(b),np.sin(b));g=V(-f[1],f[0])
    c.ball(hd,6.6,7,BONE,17,-.04);c.limb(hd+f*2-g*5,hd+f*6-g*6,2.6,1.8,BONE,17,-.05);c.ball(hd+f*4.6-g*.2,1.9,1.7,VOID,25);c.ball(hd+f*5+g*-.2,.9,.8,EMBER,29,.1);c.limb(hd+f*6-g*3.6,hd+f*3-g*4.4,.8,.7,VOID,24)
    c.limb(hd+g*2.8-f*11.5,hd+g*2.2+f*12,1.6,1.5,STL,27,.06);c.ball(hd+g*4.4,7.8,6.8,STL,24,-.02,-b);c.limb(hd+g*10.6-f*6,hd+g*10.6+f*5,.9,.9,STL,30,.14)
    return c.done(LOOK[who])
def bride(P,w,h,foot,k,who):
    """she died on the way to the church; the train of the gown has never touched the ground"""
    GWN,VEI,GLD,HAIR,RIB=ROBE,STRAW,STEEL,WOOD,SKIN;c=Cel(w,h,foot,k);A=lambda n:np.array(P[n],float);hip,ch,hd,M,N=(A(q) for q in('hip','chest','head','M','N'));sw=P.get('sway',0.);bt=P.get('beat',0.);up=(ch-hip)/np.hypot(*(ch-hip));fw=V(up[1],-up[0]);tr=P.get('trail',0.);cl=P.get('claw',0.)
    # the train, streaming
    for i in range(15):
        u=i/14.;v=u*2-1;t0=hip+fw*v*7+up*3;L=40+((i*7)%5)*4-abs(v)*7;dr=V(-tr*(1.0+.35*(1-u))-.10*v*-1.6,-1.+tr*.75);dr/=np.hypot(*dr);e=V(-dr[1],dr[0]);pts=[low(t0+dr*L*q+e*(v*9*q**.7+np.sin(q*5+i*1.1+bt)*2.4*q)) for q in np.linspace(0,1,10)]
        c.path(pts,4.3,.8,GWN,8-abs(v)*8+(i%2)*2.4,(-.10 if i%2 else .02)-.08*(v<-.3))
        if i%4==1: q=pts[-3];c.path([q,q+dr*7+[sw,0],q+dr*12+[sw*2,1]],1.1,.5,GWN,9,.05)
    c.limb(hip,ch-up*4,6.2,7.4,GWN,5,-.02);[c.limb(hip+up*(3+j*4.6)+fw*(-5),hip+up*(3.6+j*4.6)+fw*6.4,.7,.7,VOID,13.5,.05) for j in range(5)];c.path([hip+up*2+fw*3,ch-up*5+fw*4],1.,1.,RIB,15,.0)
    c.ball(ch-up*1.5,8.4,5.,BONE,6,-.04);[c.limb(ch+up*2-fw*(1-j*.4),ch-up*(3+j*.6)+fw*(3+j*2.2),.9,.7,BONE,13,.06) for j in range(3)]
    # sleeves with nothing much in them
    for i,(sh,hn,z) in enumerate(((ch-fw*5,N,1.),(ch+fw*5,M,18.))):
        t=-.08*(i==0);ln=max(21.,np.hypot(*(hn-sh))*.5+1);E=knee(sh,hn,ln,ln,-1 if hn[1]<sh[1]+12 else 1);d=(hn-E)/max(.1,np.hypot(*(hn-E)));p=V(-d[1],d[0]);c.ball(sh,5.2,4.6,GWN,z+1,t);c.limb(sh,E,3.2,2.2,GWN,z,t);c.limb(E,hn,1.9,1.4,BONE,z,t)
        for j in range(4): q=E+d*(j*4);c.limb(q,q-[1+sw,9+((j*3)%4)*3],2.2,.6,VEI,z-1,t-.04*(j%2))
        for j in range(4): b=j-1.5;q=hn+d*(3+cl*3)+p*b*(1.3+cl*1.6);c.limb(hn,q,1.1,.9,BONE,z+3,t);c.limb(q,q+d*(3+cl*7)+p*b*cl*1.4,.9,.3,BONE,z+3,t+.06)
        if i==0: c.path([hn-d*2,hn+V(-3-sw,-6),hn+V(-7-sw*2,-9),hn+V(-9-sw*3,-17)],1.1,.7,RIB,z+4,.05)
    if P.get('posy',1.)>.5:       # what is left of the flowers
        b=N+V(3,3);[c.limb(b,b+V(np.cos(a)*9,np.sin(a)*9),.8,.6,HAIR,20,.12) for a in np.linspace(.2,2.6,6)];[c.ball(b+V(np.cos(a)*(8+j%2*3),np.sin(a)*(8+j%2*3)),2.2,2.,(RIB if j%3==1 else VEI),22+j%2,-.05*(j%2)) for j,a in enumerate(np.linspace(.1,2.7,7))]
    # hair, skull, veil, a crown of dry myrtle
    b=np.radians(P.get('look',0));f=V(np.cos(b),np.sin(b));g=V(-f[1],f[0]);c.limb(ch+up*2,hd-g*3,2.4,2.2,BONE,8)
    for i in range(7): p=hd-f*(2+i*.9)+g*(5-i*1.3);c.path([p,p-f*5-g*8-[tr*8,0],p-f*(6+i)-g*(20+i*2)-[sw+tr*22,-tr*14]],3.,.8,HAIR,9+(i%2),(.04 if i%2 else -.04))
    c.ball(hd,6.2,6.8,BONE,18);sg=P.get('sing',0.);c.limb(hd+f*2.4-g*(5+sg*1.6),hd+f*5.2-g*(6.2+sg*2.2),2.4,1.6,BONE,18,-.04);sg>.4 and c.ball(hd+f*5-g*(4.4+sg*.6),1.4,1.9,VOID,22);c.ball(hd+f*4.4+g*.4,1.9,2.2,VOID,25);c.ball(hd+f*.4+g*.3,1.2,1.7,VOID,25);c.ball(hd+f*4.7+g*.4,.85,.85,EMBER,30,.1);c.ball(hd+f*6.6-g*2,.6,.9,VOID,25)
    for i in range(11):
        v=i/10.;p=hd-f*(v*8-3)+g*(7.4-v*3.2);L=34+v*22+((i*5)%3)*5;dr=V(-.34-tr*1.3,-1.+tr*.7);dr/=np.hypot(*dr);e=V(-dr[1],dr[0]);c.path([p,p-f*(3+v*3)-g*5,low(p-f*4+dr*L*.5+e*np.sin(bt+i)*2),low(p-f*(5+v*5)+dr*L+e*np.sin(bt+i*.7+1)*4-[sw*2,0])],3.,.7,VEI,14-v*4+(i%2)*1.5,(.05 if i%2 else -.10))
    for i in range(9): a=i/8.*np.pi;p=hd+f*np.cos(a)*7.2+g*(3.4+np.sin(a)*3.6);c.ball(p,1.7,1.4,GLD if i%2 else HAIR,27,.02)
    return c.done(LOOK[who])
osc=lambda i,n,ph=0.:np.sin(i/n*6.283+ph)
def sway(B,n,keys,am=1.2,beat=1.): return [{**B,**{q:(B[q][0]+osc(i,n,-j*.5)*am*.3,B[q][1]+osc(i,n,-j*.5)*am) for j,q in enumerate(keys)},'sway':B.get('sway',0)+osc(i,n,-1)*1.2,'beat':i/n*6.283*beat} for i in range(n)]
def go(name,*a,**k): sheet(name,*a,**k)
# ---- the hound
H0=dict(hip=(-19,29),chest=(12,30),head=(29,37),f1=(14,0),f2=(20,0),b1=(-22,0),b2=(-15,0),look=-14,jaw=.12,tail=200,arch=2.,sway=0.)
hq=lambda **q:{**H0,**q}
def gallop(n):
    o=[]
    for i in range(n):
        p=i/n*6.283;s=np.sin(p);ft=lambda c0,a,ph:(c0+a*np.cos(p+ph),max(0.,8*np.sin(p+ph)));o.append(hq(hip=(-19-s*2,29+np.cos(p)*3),chest=(13+s*3,30-np.cos(p)*2.6),head=(32+s*4,36-np.cos(p+.5)*2),f1=ft(17,18,0),f2=ft(17,18,.7),b1=ft(-17,18,3.0),b2=ft(-17,18,3.7),look=-10+s*6,jaw=.35,tail=180+s*14,arch=3-s*6,sway=3.))
    return o
hc=hq(hip=(-22,26),chest=(4,20),head=(20,23),f1=(14,0),f2=(20,0),b1=(-20,0),b2=(-13,0),look=2,jaw=.6,arch=6,tail=150);hl=hq(hip=(-18,30),chest=(15,37),head=(34,45),f1=(34,30),f2=(40,34),b1=(-38,12),b2=(-32,8),look=4,jaw=1.2,arch=-2,tail=195,sway=4,ear=-3);hb=hq(hip=(-16,31),chest=(14,25),head=(33,24),f1=(24,0),f2=(30,0),b1=(-16,0),b2=(-8,0),look=-30,jaw=.0,tail=140,sway=2)
ho_=hq(hip=(-22,27),chest=(5,33),head=(16,44),f1=(6,0),f2=(12,0),look=40,jaw=.9,arch=-3,tail=230,sway=4);hd_=hq(hip=(-20,14),chest=(10,15),head=(28,14),f1=(26,1),f2=(30,1),b1=(-12,0),b2=(-5,0),look=-16,jaw=.2,tail=205,arch=1);hi_=hq(hip=(-20,18),chest=(9,24),head=(22,36),f1=(18,0),f2=(24,0),b1=(-14,0),b2=(-7,0),look=46,jaw=1.1,tail=215);hz=hq(hip=(-20,8),chest=(11,8),head=(29,5),f1=(30,1),f2=(34,4),b1=(-34,2),b2=(-29,4),look=-6,jaw=.7,tail=184,arch=0)
kb=('chest','head');go('hound',150,90,(74,82),.92,dict(idle=sway(H0,8,kb,1.2),walk=gallop(10),windup=seq(6,H0,hc),strike=seq(6,hc,hl,hl),bite=seq(4,hl,hb),recover=seq(5,hb,H0),hurt=[ho_,mix(ho_,H0,.4)],kneel=sway(hd_,8,kb,.9),impaled=[hi_,mix(hi_,hd_,.3),mix(hi_,hd_,.6)],death=seq(9,hi_,hd_,hz)),fn=beast)
# ---- the arbalest
A0=dict(hip=(0,46),chest=(2,72),head=(6,89),M=(17,56),a=-22,f1=(9,0),f2=(-9,0),look=-4,sway=0.,draw=1.,dep=20)
aq=lambda **q:{**A0,**q}
aw=[aq(f1=f,f2=g,hip=(0,44+b),chest=(4,70+b),head=(9,87+b),M=(19,54+b),sway=2+osc(i,10)) for i in range(10) for p in(i/10,) for f in(((14*(1-4*p) if p<.5 else 14*(-1+4*(p-.5))),0. if p<.5 else 6*np.sin((p-.5)*6.283)),) for q in((p+.5)%1,) for g in(((14*(1-4*q) if q<.5 else 14*(-1+4*(q-.5))),0. if q<.5 else 6*np.sin((q-.5)*6.283)),) for b in(abs(np.sin(p*6.283))*2,)]
am_=aq(hip=(-3,42),chest=(1,68),head=(8,84),M=(20,74),a=0,f1=(15,0),f2=(-13,0),look=-2);ar_=aq(hip=(-6,43),chest=(-5,69),head=(0,86),M=(12,76),a=10,f1=(14,0),f2=(-15,0),look=2,draw=0.,sway=4);al=aq(hip=(-2,40),chest=(8,62),head=(18,74),M=(17,30),a=-84,f1=(12,0),f2=(-10,0),look=-46,draw=0.)
ah=aq(hip=(-5,44),chest=(-9,69),head=(-9,86),M=(10,60),a=24,f1=(8,0),f2=(-15,0),look=20,draw=0.,sway=5);ak=aq(hip=(-3,20),chest=(6,45),head=(15,58),M=(19,22),a=-56,f1=(15,0),f2=(-22,2),look=-34,draw=0.);ai=aq(hip=(-4,23),chest=(0,49),head=(2,66),M=(17,28),a=-40,f1=(15,0),f2=(-22,2),look=28,draw=0.);a1=aq(hip=(-3,14),chest=(12,32),head=(25,38),M=(28,12),a=-14,f1=(17,0),f2=(-24,2),look=-44,draw=0.);a2=aq(hip=(-6,7),chest=(17,10),head=(33,9),M=(38,5),a=-2,f1=(15,1),f2=(-28,2),look=-20,draw=0.)
kc=('chest','head','M');go('archer',150,110,(64,102),.70,dict(idle=sway(A0,8,kc,1.2),walk=aw,aim=seq(6,A0,am_),hold=sway(am_,4,kc,.5),loose=seq(5,ar_,mix(ar_,am_,.6)),load=seq(8,{**mix(ar_,am_,.6),'draw':0.,'dep':20},al,al,A0),hurt=[ah,mix(ah,A0,.4)],kneel=sway(ak,8,kc,.9),impaled=[ai,mix(ai,ak,.3),mix(ai,ak,.6)],death=seq(9,ai,a1,a2)),fn=shot)
# ---- the unwed
U0=dict(hip=(0,58),chest=(3,80),head=(8,97),M=(20,66),N=(16,68),look=-10,sway=0.,beat=0.,trail=.12,claw=0.,posy=1.,sing=0.)
uq=lambda **q:{**U0,**q}
uw=uq(hip=(-4,58),chest=(5,78),head=(14,94),M=(24,66),N=(19,66),trail=.42,sway=3,look=-14);uu=uq(hip=(-6,62),chest=(-9,85),head=(-6,103),M=(6,116),N=(-26,108),trail=.05,claw=1.,posy=0.,sing=1.,look=10,sway=-2);ud=uq(hip=(-10,64),chest=(12,70),head=(28,74),M=(52,64),N=(46,54),trail=1.05,claw=1.,posy=0.,sing=1.,look=-14,sway=2);ue=uq(hip=(-3,52),chest=(6,72),head=(15,86),M=(28,48),N=(20,46),trail=.3,claw=.5,posy=0.,look=-24)
us=uq(hip=(0,60),chest=(1,83),head=(5,101),M=(28,104),N=(-22,102),trail=.0,claw=.4,posy=0.,sing=.8,look=16);uh=uq(hip=(-5,56),chest=(-10,77),head=(-12,94),M=(14,84),N=(-20,86),trail=-.2,look=24,claw=.6,posy=0.,sway=4);uk=uq(hip=(-2,24),chest=(6,44),head=(14,58),M=(19,28),N=(12,26),look=-40,trail=.35,posy=0.);ui=uq(hip=(-3,30),chest=(1,53),head=(4,71),M=(20,58),N=(-14,56),look=28,trail=.2,claw=.5,posy=0.);u1=uq(hip=(-3,16),chest=(9,32),head=(20,42),M=(24,14),N=(18,12),look=-46,trail=.5,posy=0.);u2=uq(hip=(-6,8),chest=(14,11),head=(29,11),M=(36,5),N=(33,5),look=-20,trail=1.0,posy=0.)
ku=('chest','head','M','N');go('unwed',190,140,(92,126),.86,dict(idle=sway(U0,10,ku,1.4),walk=sway(uw,10,ku,1.4),windup=seq(6,U0,uu),launch=seq(6,uu,mix(uu,ud,.75),ud),lull=[ud,{**ud,'beat':1.5},{**ud,'beat':3.},{**ud,'beat':4.5}],recover=seq(6,{**ud,'beat':0.},mix(ud,ue,.8),ue,U0),turn=seq(6,U0,us,us,U0),hurt=[uh,mix(uh,U0,.4)],kneel=sway(uk,8,ku,.8),impaled=[ui,mix(ui,uk,.3),mix(ui,uk,.6)],death=seq(9,ui,u1,u2)),fn=bride)
