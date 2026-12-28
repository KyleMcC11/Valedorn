"""The garrison of the Crimson Citadel, drawn with the same joints and cloth as Caelen: the Iron Guard, and the Headless General.
python3 garrison.py <art folder> [guard|general]"""
import sys
from heroes import *
from heroes import _a as ARGS
from atlas import pack
OUT=ARGS[1]
PAGE=dict(guard=(220,136,(112,112),.67),general=(330,230,(176,196),1.02))
G=p_(B0,hip=(-2,42),chest=(2,64),head=(8,78),n=(-12,0),r=(12,0),M=(14,49),a=58,N=(13,56),look=-6)
def stride(B,n,step,lift,bend=0.,arm=1.):
    """a soldier's walk, the weight coming down on each foot"""
    o=[]
    for i in range(n):
        p=i/n;L,b=legs(p,step,lift);b*=.7;s=np.sin(p*6.283+.35);o.append({**B,**L,'hip':(B['hip'][0]+1,B['hip'][1]-1.2+b),'chest':(B['chest'][0]+3+bend+s*.6,B['chest'][1]-1.6+b),'head':(B['head'][0]+5+bend+s*.4,B['head'][1]-2.2-np.cos(p*12.566-1.4)*1.7),'M':(B['M'][0]+s*2.4*arm,B['M'][1]-1+b-abs(s)*.8),'a':B['a']+s*4*arm,'N':(B['N'][0]-s*3*arm,B['N'][1]-1+b)})
    return o
def rests(W,B,put):
    for q in range(4): w=W[q*len(W)//4];put('set'+(str(q) if q else ''),tl(6,(0,w),(1,B)),.03,(-45,0),start=w)
def common(who,B,put,A,q,ow,kn,d2,d3):
    put('hurt',tl(8,(0,ow),(.22,p_(ow,chest=(ow['chest'][0]-1.5,ow['chest'][1]),head=(ow['head'][0]-2,ow['head'][1]+1))),(1,mix(ow,B,.85))),.04,(150,140),start=B)
    A['kneel']=dress(loop(kn,14,1.2),who,.11,(-10,0),True);st=p_(kn,chest=(kn['chest'][0]-8,kn['chest'][1]+3),head=(kn['head'][0]-12,kn['head'][1]+6),look=26);put('impaled',tl(8,(0,p_(st,look=34)),(.4,st),(1,mix(st,kn,.55))),.035,(120,60),start=kn)
    put('death',tl(22,(0,ow),(.25,kn),(.45,p_(kn,look=-46,head=(kn['head'][0]+1,kn['head'][1]-3))),(.74,d2,'in'),(1,d3,'in')),.055,start=ow)
def build(who):
    A={};B=p_(G,**(dict(who='guard',page=PAGE['guard'],len=47.,broad=1.15) if who=='guard' else dict(who='general',page=PAGE['general'],len=66.,broad=1.7)));q=lambda **k:p_(B,**k)
    def put(name,ps,dt,air=(0,0),lp=False,start=None): A[name]=dress(ps,'caelen',dt,air,lp,start)
    ow=q(hip=(-7,42),chest=(-13,62),head=(-15,76),n=(-15,0),r=(9,5),tr=16,M=(10,62),a=34,N=(4,70),look=26);kn=q(hip=(-7,24),chest=(4,44),head=(14,55),n=(-21,2),tn=-64,r=(12,0),look=-38,M=(20,42),a=-84,N=(17,47),len=43.)
    d2=q(hip=(-10,13),chest=(6,24),head=(16,29),n=(-26,3),tn=-80,r=(6,2),tr=-10,look=-54,M=(25,6),a=-3,N=(18,5));d3=q(hip=(-12,7),chest=(10,9),head=(23,10),n=(-37,4),tn=-86,r=(-30,3),tr=-88,look=-18,M=(33,4),a=2,N=(27,4))
    w1=q(hip=(-8,41),chest=(-9,63),head=(-2,77),n=(-16,0),r=(12,2),M=(-15,74),a=150,N=(12,64),look=-2);w1b=p_(w1,hip=(-10,40),chest=(-12,61),M=(-19,73),a=163,r=(12,4),tr=8)
    s1=q(hip=(5,37),chest=(14,57),head=(23,68),n=(-20,1),tn=-28,r=(22,0),M=(31,58),a=8,N=(-6,52),look=-10);t1=p_(s1,hip=(7,35),chest=(18,54),head=(27,64),M=(26,41),a=-38 if who=='guard' else -29,N=(-10,50));e1=p_(t1,M=(20,38),a=-46) if who=='guard' else p_(t1,M=(22,42),a=-33)
    w2=p_(t1,M=(2,36),a=-132,chest=(8,56),head=(17,68),N=(18,50),hip=(1,37));w2b=p_(w2,M=(-4,36),a=-146,chest=(6,54),head=(15,66));s2=p_(s1,hip=(7,39),chest=(13,61),head=(19,75),M=(31,65),a=22,N=(-8,54),look=4);t2=p_(s2,hip=(6,42),chest=(7,65),head=(12,80),M=(17,86),a=100,look=8);e2=p_(t2,M=(8,84),a=120)
    w3=q(hip=(-9,43),chest=(-11,66),head=(-6,81),M=(-14,86),a=166,N=(-6,82),n=(-17,0),r=(10,6),tr=14,look=6);w3b=p_(w3,hip=(-11,42),chest=(-15,64),head=(-10,79),M=(-19,84),a=178);s3=p_(s1,hip=(10,34),chest=(21,52),head=(31,61),M=(35,52),a=0,N=(27,48),r=(27,0),n=(-20,2),look=-14);t3=p_(s3,hip=(11,30),chest=(23,46),head=(33,53),M=(32,24),a=-26 if who=='guard' else -15,N=(23,26));e3=p_(t3,M=(29,25),a=-22 if who=='guard' else -14,hip=(9,31))
    if who=='guard':
        put('idle',loop(B,16,1.2),.11,(-14,0),True);WK=stride(B,18,.62,.5);put('walk',WK,.05,(-90,0),True);rests(WK,B,put)
        g=q(hip=(-6,39),chest=(-5,60),head=(2,73),M=(15,56),a=99,N=(16,68),look=-6,n=(-15,0),r=(14,0));put('block',tl(9,(0,mix(B,g,.5)),(.5,g,'out'),(1,p_(g,M=(14,55)))),.04,start=B);put('clang',tl(8,(0,p_(g,hip=(-10,38),chest=(-12,59),head=(-5,73),M=(7,60),a=118,look=4)),(.35,p_(g,M=(9,57),a=108,chest=(-9,59))),(1,g)),.027,(120,40),start=g)
        put('windup',tl(14,(0,mix(B,w1,.12)),(.55,w1,'out'),(1,w1b)),.036,start=B);put('strike',tl(12,(0,mix(w1b,s1,.35)),(.14,s1,'in'),(.34,t1,'out'),(1,e1)),.026,(-90,0),start=w1b)
        put('windup2',tl(12,(0,mix(e1,w2,.2)),(.6,w2,'out'),(1,w2b)),.034,start=e1);put('strike2',tl(12,(0,mix(w2b,s2,.4)),(.15,s2,'in'),(.38,t2,'out'),(1,e2)),.024,(-60,0),start=w2b)
        lw=q(hip=(-12,34),chest=(-10,56),head=(-3,70),M=(-18,55),a=4,N=(8,60),n=(-21,0),r=(11,0),look=-4);lwb=p_(lw,hip=(-15,32),chest=(-14,53),head=(-6,67),M=(-23,53));ls=q(hip=(12,33),chest=(22,52),head=(31,64),M=(42,55),a=1,N=(-6,58),n=(-22,3),tn=-38,r=(29,0),look=-6);put('windup3',tl(16,(0,mix(B,lw,.12)),(.55,lw,'out'),(1,lwb)),.037,start=B);put('lunge',tl(12,(0,mix(lwb,ls,.25)),(.1,mix(lwb,ls,.7)),(.2,ls),(1,p_(ls,hip=(11,33),M=(40,54),a=-2))),.026,(-330,0),start=lwb)
        lz=p_(ls,hip=(11,33),M=(40,54),a=-2);put('recover3',tl(16,(0,lz),(.3,p_(lz,hip=(8,33),chest=(15,52),head=(24,63),M=(30,47),a=-14)),(1,B)),.042,start=lz)
        put('recover',tl(16,(0,p_(e1,hip=(6,35))),(.3,p_(e1,chest=(16,53),head=(25,62),M=(18,37))),(1,B)),.042,start=e1);common('caelen',B,put,A,q,ow,kn,d2,d3)
    else:
        B=q(M=(12,53),a=-49,N=(10,56),hip=(-2,43),chest=(1,66),head=(7,81));q=lambda **k:p_(B,**k);put('idle',loop(B,18,1.3),.11,(-22,0),True)
        tired=q(hip=(-3,41),chest=(7,60),head=(15,71),look=-22,M=(19,45),a=-40,N=(14,47));put('weary',loop(tired,16,2.),.08,(-20,0),True)
        WK=stride(B,20,.8,.55,1.);put('walk',WK,.05,(-120,0),True);rests(WK,B,put);R=[p_(x,M=(18+3*np.sin(i/16*6.283),48+x['hip'][1]-42),a=2+4*np.sin(i/8*6.283),N=(12,50),hand=20.) for i,x in enumerate(run(B,16,'caelen',1.25))];put('run',R,.05,(-330,0),True)
        rd=q(hip=(-4,41),chest=(-3,63),head=(4,77),M=(6,70),a=112,N=(13,62),n=(-14,0),r=(13,0));put('ready',tl(14,(0,mix(B,rd,.15)),(.4,rd,'out'),(.75,w1,'io'),(1,w1b)),.042,start=B)
        put('cut1',tl(13,(0,mix(w1b,s1,.35)),(.2,s1,'in'),(.42,t1,'out'),(1,e1)),.026,(-130,0),start=w1b);put('back2',tl(7,(0,mix(e1,w2,.3)),(.7,w2,'out'),(1,w2b)),.028,start=e1);put('cut2',tl(13,(0,mix(w2b,s2,.4)),(.2,s2,'in'),(.45,t2,'out'),(1,e2)),.026,(-110,0),start=w2b)
        put('back3',tl(10,(0,mix(e2,w3,.3)),(.65,w3,'out'),(1,w3b)),.034,start=e2);put('cut3',tl(14,(0,mix(w3b,s3,.4)),(.22,s3,'in'),(.42,t3,'out'),(1,e3)),.03,(-60,0),start=w3b)
        bc=q(hip=(-9,33),chest=(-3,53),head=(6,64),n=(-21,0),r=(13,0),M=(-6,50),a=6,N=(14,47),look=-10);put('brace',tl(14,(0,mix(B,bc,.12)),(.5,bc,'out'),(1,p_(bc,hip=(-13,31),chest=(-8,50),M=(-11,48)))),.05,start=B)
        cr=q(hip=(-4,29),chest=(6,48),head=(15,59),n=(-14,0),r=(15,0),M=(4,46),a=150,N=(8,42),look=-16);crb=p_(cr,hip=(-5,25),chest=(6,43),head=(16,53),M=(0,42),a=162);put('crouch',tl(12,(0,mix(B,cr,.15)),(.55,cr,'out'),(1,crb)),.04,start=B)
        r1=q(hip=(2,49),chest=(6,72),head=(11,87),n=(-13,8),tn=-58,r=(9,20),tr=-20,M=(-6,92),a=132,N=(0,88),look=8);r2=p_(r1,hip=(0,50),chest=(-1,73),head=(2,88),n=(-10,20),tn=-46,r=(12,26),tr=-12,M=(-14,92),a=166,N=(-6,90));fl=p_(r2,hip=(3,49),chest=(9,71),head=(17,84),M=(18,96),a=96,N=(14,92),n=(-13,16),r=(14,18),look=-24);fb=p_(fl,chest=(13,68),head=(23,79),M=(30,78),a=34,N=(25,75),look=-34)
        put('rise',tl(10,(0,mix(crb,r1,.75)),(.3,r1),(1,r2)),.035,lambda u:(-120,-420*(1-u)),start=crb);put('fall',tl(12,(0,mix(r2,fl,.15)),(.55,fl),(1,fb,'in')),.036,lambda u:(-120,460*u),start=r2)
        sl=q(hip=(6,25),chest=(18,42),head=(28,48),n=(-20,1),tn=-24,r=(24,0),M=(33,17),a=-14,N=(25,20),look=-34);put('slam',tl(15,(0,mix(fb,sl,.8)),(.1,p_(sl,hip=(6,22),chest=(19,38),head=(29,44),M=(33,12))),(.55,sl),(1,mix(sl,cr,.8))),.034,lambda u:(0,320*max(0,1-u*4)),start=fb)
        tu=q(hip=(-5,42),chest=(-5,65),head=(0,80),N=(6,93),M=(8,54),a=-46);tub=p_(tu,hip=(-9,41),chest=(-11,63),head=(-7,78),N=(-10,95),n=(-18,0),r=(11,3));put('throw_up',tl(15,(0,mix(B,tu,.15)),(.5,tu,'out'),(1,tub)),.044,start=B)
        th=q(hip=(6,38),chest=(16,58),head=(25,69),N=(38,66),M=(-12,58),a=-158,n=(-20,1),tn=-26,r=(22,0));put('throw',tl(13,(0,mix(tub,th,.4)),(.22,th,'in'),(.45,p_(th,N=(33,50),chest=(18,55),head=(27,65))),(1,mix(th,tired,.7))),.031,(-60,0),start=tub)
        cl=q(hip=(-2,45),chest=(-2,69),head=(1,84),M=(12,98),a=90,N=(-10,60),look=20);put('call',tl(14,(0,mix(B,cl,.15)),(.45,cl,'out'),(1,p_(cl,hip=(-2,46),M=(12,101),a=92,chest=(-3,70)))),.05,start=B);put('hail',loop(p_(cl,hip=(-2,46),M=(12,101),a=92,chest=(-3,70)),12,1.4),.07,(-40,90),True)
        wl=p_(ow,M=(4,56),a=60);put('wall',tl(12,(0,wl),(.3,p_(wl,hip=(-10,38),chest=(-15,57),head=(-16,70))),(1,mix(wl,tired,.85))),.032,(200,60),start=R[2])
        put('rest',tl(16,(0,e3),(.35,p_(e3,chest=(22,44),head=(32,51))),(1,B)),.06,start=e3);common('caelen',B,put,A,q,ow,kn,d2,d3)
    return A
for who in ARGS[2:] or ['guard','general']:
    A=build(who);fr=[];info={};pts=[];w,h,foot,k=PAGE[who]
    for nm,ps in A.items():
        info[nm]=dict(start=len(fr),count=len(ps))
        for p in ps: hip,ch,hd,up,fw=frame_of(p);nk=ch+up*13+fw*.8;pts.append([round(float(foot[0]-nk[0]*k),1),round(float(foot[1]-nk[1]*k),1)]);fr.append(knight(p))
    pack(OUT,who,fr,w,h,foot,info,**(dict(points=pts) if who=='general' else {}))
