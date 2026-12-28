"""The grand scenery: a dark arcade hung with chains, an aqueduct sinking into mist, rose columns, a crypt hall.
Also the stone shelves you stand on, ladders, coffins and tall candles. python3 make_vistas.py <art folder>"""
from carve import *
import carve as K
from flat import *
from flat import noise as smooth
RAMP['slate']=hexes('0e1019 191d2a 282e3f 3b4459 55617a 818d9c b9bfbc')
RAMP['dusk']=hexes('4a3b52 5c4a63 705b73 877083 a28a95 c2a9a8 e2cdbd')
RAMP['ash']=hexes('3f4148 54565b 6a6b6d 838280 9e9b94 bbb6a9 d8d2c0')
RAMP['rose']=hexes('2c2229 44343b 604a4f 80646a a0807f c0a096 dfc6b2')
RAMP['pitch']=hexes('08080b 0e0e13 16161c 211f26 302b31 4a4140 6e6053')
yx=lambda H,W:np.mgrid[0:H,0:W].astype(np.float32)
def put(h,m,a,v):
    """lay a shape over what is there"""
    h[a]=(v if np.isscalar(v) else np.broadcast_to(v,h.shape)[a]);m[a]=True
def dist(xx,c,W): return (xx-c+W/2)%W-W/2
def block(h,m,xx,yy,c,w,y0,y1,z,W,bevel=2):
    d=np.minimum(np.minimum(w/2-abs(dist(xx,c,W)),yy-y0),y1-yy);put(h,m,d>0,z+np.minimum(d,bevel)*1.2)
def beads(h,m,x0,y0,x1,y1,sag,z=16,step=7,r=2.1):
    """a hanging string of beads, like a rosary"""
    n=int(abs(x1-x0)/1.5);H,W=h.shape;pts=[]
    for i in range(n+1):
        u=i/n;pts.append((x0+(x1-x0)*u,y0+(y1-y0)*u+sag*4*u*(1-u)))
    stroke(h,m,pts,.8,.8,dep=z-4);run=0
    for a,b in zip(pts,pts[1:]):
        run+=np.hypot(b[0]-a[0],b[1]-a[1])
        if run>step: run=0;stroke(h,m,[b],r,r,dep=z)
    return pts
def drop(h,m,x,y,l,z=16):
    """a short chain with a lantern of iron on its end"""
    for j in range(0,l,4): stroke(h,m,[(x,y+j)],1.5 if j//4%2 else .9,1,dep=z)
    H,W=h.shape;yy,xx=yx(H,W);d=abs(dist(xx,x,W));Y=y+l
    put(h,m,(d<(yy-Y)*1.1)&(yy>Y)&(yy<Y+6),z+4-d*.5);put(h,m,(d<6)&(yy>=Y+6)&(yy<Y+19),z+1);put(h,m,(d<7)&(abs(yy-Y-19)<1.6),z+5);put(h,m,(abs(d-5.5)<1.1)&(yy>Y+5)&(yy<Y+20),z+5);put(h,m,(d<2)&(yy>Y+20)&(yy<Y+25),z+3)

# ---- the dark arcade. Row 360 is the floor; the rest is its footing
def grand(name,ramp,seed,span=260,mods=5,light=0,crown=172,fall=()):
    H,W=480,span*mods;K.R=np.random.default_rng(seed);R=K.R;h,m=blank(H,W);yy,xx=yx(H,W);g,tn=bricks(H,W,13);tone=np.zeros((H,W),np.float32);spring=crown+58
    c=(np.floor(xx/span)+.5)*span;rx=xx-c;half=span/2-27;d=np.sqrt(rx**2+(np.minimum(0,yy-spring)*half/58.)**2)-half;k=58./half
    wall=(d>0)&(yy<spring);put(h,m,wall,3-g*1.7);tone=np.where(wall,tn-.12,tone)
    ang=np.arctan2((spring-yy)*half/58.,rx)   # wedge stones round the arch
    w=(d>0)&(d<17)&(yy<spring+1);cut=abs(((ang/np.pi*17)%1)-.5)>.455;put(h,m,w,np.where(cut,1,7-np.minimum(2.2,abs(d-8.5)*.28)));tone=np.where(w,((np.floor(ang/np.pi*17)*7.3)%1-.5)*.2+.02,tone)
    put(h,m,(abs(d-18.5)<1.8)&(yy<spring+1),9.5)
    for q in range(mods):  # keystone
        x=q*span+span/2;put(h,m,(abs(dist(xx,x,W))<11-(yy-crown+30)*.07)&(yy>crown-32)&(yy<crown+7),11-abs(dist(xx,x,W))*.12);put(h,m,(abs(dist(xx,x,W))<4)&(yy>crown-22)&(yy<crown+3),13.5);block(h,m,xx,yy,x,28,crown-38,crown-30,11,W)
    for y0,y1,z in((crown-46,crown-40,8),(crown-40,crown-37,11),(crown-52,crown-46,5)): put(h,m,(yy>=y0)&(yy<y1),z)
    # a coffered vault above, carried on pendants
    up=yy<crown-52;hx=np.minimum(xx%span,span-xx%span);rib=np.sqrt((hx-span/2)**2*.42+(yy-crown+52)**2*1.0);put(h,m,up,1+(np.minimum(abs((rib%26)-13),5))*.35);tone=np.where(up,-.2+tn*.4,tone)
    e=up&(abs(np.sqrt((hx-span/2)**2+((yy-(crown-50))*1.35)**2)-span/2+16)<9);put(h,m,e,6);tone=np.where(e,tn*.5-.04,tone)
    for q in range(mods):
        x=q*span
        block(h,m,xx,yy,x,42,crown-66,crown-52,9,W);d2=abs(dist(xx,x,W));put(h,m,(d2<17-np.maximum(0,yy-crown+30)*.55)&(yy>=crown-37)&(yy<crown-6),9-d2*.25);tone[(d2<21)&(yy<crown-52)&(yy>crown-66)]=.16
    for q in range(mods):  # columns
        x=q*span;d2=dist(xx,x,W);a=abs(d2)
        put(h,m,(a<14)&(yy>spring+30),np.sqrt(np.maximum(0,196-d2**2))*.95+np.cos(d2*1.25)*.8)
        f=np.clip((spring+40-yy)/30.,0,1);bw=15+15*f**1.7;put(h,m,(a<bw)&(yy>spring+8)&(yy<spring+40),np.sqrt(np.maximum(0,bw*bw-d2**2))*.6+4+2.6*np.sin(d2*.55)*np.sin((yy-spring)*.42)+2*np.sin(abs(d2)*.9+yy*.3))
        block(h,m,xx,yy,x,68,spring-2,spring+5,15,W);block(h,m,xx,yy,x,58,spring+5,spring+10,12,W);tone=np.where((a<34)&(yy>spring-2)&(yy<spring+5),.12,tone)
        for y,t,g2 in((spring+42,2,17),(326,2,17),(334,4,20)): ring(h,m,x,g2,y,t,2)
        block(h,m,xx,yy,x,50,340,348,14,W);block(h,m,xx,yy,x,58,348,362,16,W);tone=np.where((a<15)&(yy>spring+40)&(yy<326),-.04+smooth(H,W,3,9,seed+q)*.03,tone)
    foot=yy>=362;put(h,m,foot,3-g*1.7);tone=np.where(foot,tn-.2,tone)
    for q in fall:   # an arch that has lost its crown
        jag=smooth(H,W,5,5,seed+30+q)*13;gone=(np.sqrt(((xx-q*span-span*.42)/1.25)**2+(yy-crown-4)**2)+jag<62)&(yy<spring+8);h[gone]=0;m[gone]=False
    for q in range(mods):
        x=q*span;s=[22,40,30,16,34][q%5]
        if q in fall: continue
        p=beads(h,m,x+20,spring+4,x+span-20,spring+2+(q%2)*12,s);beads(h,m,x+26,spring-22,x+span-34,spring-16,s*.55)
        if q%2==0: a,b=p[int(len(p)*.72)];drop(h,m,a,b,14+q*3)
        if q%3==1: beads(h,m,x-60,crown-40,x+60,crown-40,34)
    for q in(1,3):   # dead ivy climbing a shaft
        x=q*span
        for s in(-1,1): stroke(h,m,[(x+np.sin(j*.09+s)*13,350-j) for j in range(0,86+20*q)],1.5,.8,dep=15)
        for _ in range(26): j=R.uniform(0,90);stroke(h,m,[(x+np.sin(j*.09)*13+R.normal()*3+i*.5,350-j+i*.6) for i in range(5)],1.6,.8,dep=15)
    K.R=np.random.default_rng(seed);carve_out(name,h,m,ramp,tone+light)
def carve_out(name,h,m,ramp,tone,**k): carve.__globals__['OUT']=OUT;K.carve(name,h,m,ramp,tone,**k)
grand('van_arcade','slate',3);grand('van_arcade_rose','rose',8,fall=(1,3),light=-.03);grand('van_arcade_iron','chapel',12,fall=(2,),light=-.06)

# ---- far away: a causeway on tall arches, belfries and a palace, dissolving below
def aqueduct(name,ramp,seed,flip=False):
    H,W=300,1400;K.R=np.random.default_rng(seed);h,m=blank(H,W);yy,xx=yx(H,W);g,tn=bricks(H,W,6);tone=np.zeros((H,W),np.float32)
    road=lambda x:np.interp(x%W,(0,180,560,700,1130,1400),(74,74,150,150,96,74))
    top=road(xx)
    def finial(x,y,s=1.):   # a slim spire with a ball and point
        a=abs(dist(xx,x,W));put(h,m,(a<4*s)&(yy>y-16*s)&(yy<y+4),6-a);put(h,m,(a<5.5*s)&(abs(yy-y+16*s)<1.6),8);put(h,m,(a<(yy-(y-34*s))/(18*s)*3.6*s)&(yy>y-34*s)&(yy<=y-16*s),6-a);put(h,m,(a<1)&(yy>y-42*s)&(yy<=y-32*s),5)
    # arches step down with the road
    n=20;w=W/n
    for i in range(n):
        c=(i+.5)*w;y0=road(c)+26;a=dist(xx,c,W);hw=w/2-9;d=np.where(yy<y0+hw,np.sqrt(a**2+(yy-y0-hw)**2)-hw,abs(a)-hw);hit=abs(a)<=w/2+.5
        b=hit&(yy>top+7)&(d>0);put(h,m,b,np.where(d<4,5.5-abs(d-2)*.7,2.5-g*.9));tone=np.where(b&(d>=4),tn*.7,tone)
        a2=dist(xx,i*w,W);put(h,m,(abs(a2)<5)&(yy>top+7),6-abs(a2)*.35)
    put(h,m,(yy>top)&(yy<top+4),8);put(h,m,(yy>=top+4)&(yy<top+8),5);put(h,m,(yy>top-7)&(yy<=top)&((xx%6)<3),4);put(h,m,(yy>top-9)&(yy<=top-6),6)
    for i in range(n):
        if i%2==0: finial(i*w,road(i*w)-6,.8)
    def tower(x,wd,y,dome=True,rows=2):
        a=dist(xx,x,W);r=wd/2
        put(h,m,(abs(a)<r)&(yy>y),4+np.where(abs(abs(a)-r+5)<4,3,0)-g*.7);tone[(abs(a)<r)&(yy>y)]=(tn*.5+np.where(a<0,.05,-.06))[(abs(a)<r)&(yy>y)]
        for q in range(rows+1):
            yb=y+q*62;put(h,m,(abs(a)<r+5)&(abs(yy-yb)<3),9);put(h,m,(abs(a)<r+3)&(yy>yb+3)&(yy<yb+7),6)
            hw=wd*.2;yc=yb+26;hole=np.where(yy<yc,np.sqrt(a**2+(yy-yc)**2)-hw*1.12,abs(a)-hw)
            put(h,m,(hole<4)&(yy<yb+54)&(yy>yb+7),8);z=(hole<0)&(yy<yb+54);h[z]=0;tone[z]=-.6
        if dome:
            put(h,m,(abs(a)<r*.72)&(yy>y-26)&(yy<=y-2),5);tone[(abs(a)<r*.72)&(yy>y-26)&(yy<=y-2)]=np.where(a<0,.06,-.05)[(abs(a)<r*.72)&(yy>y-26)&(yy<=y-2)]
            q=np.sqrt((a/(r*.8))**2+((yy-y+25)/(r*.95))**2);z=(q<1)&(yy<=y-25);put(h,m,z,np.sqrt(np.maximum(0,1-q**2))*r*.8+np.cos(a/r*7)*1.2);put(h,m,(abs(a)<r*.84)&(abs(yy-y+25)<2),9);finial(x,y-25-r*.9,.7)
            for s in(-1,1): finial(x+s*(r-3),y,.75)
        else:
            z=(yy<=y)&(yy>y-wd*2.1)&(abs(a)<(yy-(y-wd*2.1))/4.2);put(h,m,z,6-a*.25);finial(x,y-wd*2,.55)
    tower(92,96,62,True,3);tower(26,40,92,False,3);tower(163,34,84,False,3);tower(628,74,78,True,3);tower(1132,50,58,False,3);tower(880,30,112,False,2)
    if flip: h=h[:,::-1].copy();m=m[:,::-1].copy();tone=tone[:,::-1].copy()
    carve_out(name,h,m,ramp,tone+.08,k=.72)
aqueduct('van_aqueduct','dusk',21);aqueduct('van_aqueduct_ash','ash',22,True)

# ---- pale broken masonry with scrolled heads, and smooth round columns wound with dead vine
def ruins(name,ramp,seed):
    H,W=360,1300;K.R=np.random.default_rng(seed);R=K.R;h,m=blank(H,W);yy,xx=yx(H,W);g,tn=bricks(H,W,14);tone=np.zeros((H,W),np.float32)
    for x,wd,y in((120,92,120),(470,70,196),(820,110,92),(1130,80,170)):
        a=dist(xx,x,W);r=wd/2;b=(abs(a)<r)&(yy>y);put(h,m,b,np.where(abs(a)<r-9,1.5-g*1.6,6));tone=np.where(b,tn*.8-.12,tone)
        for yb in(y+120,y+240): put(h,m,(abs(a)<r+3)&(abs(yy-yb)<4),9)
        nich=np.where(yy<y+66,np.sqrt(a**2+(yy-y-66)**2)-r*.42,abs(a)-r*.42);put(h,m,(abs(nich)<3)&(yy<y+104)&(yy>y+30),8);z=(nich<-3)&(yy<y+104);tone[z]=-.3
        for s in(-1,1):    # scroll brackets that open outward under the cornice
            for t0 in np.linspace(0,1,150):
                an=t0*np.pi*2.6;rad=(1-t0)*r*.56+2;cx,cy=x+s*(r+12),y+24;stroke(h,m,[(cx+s*np.cos(an+2.2)*rad,cy-np.sin(an+2.2)*rad*.92)],3.4*(1-t0*.6),2,dep=9)
            for t0 in np.linspace(0,1,70): stroke(h,m,[(x+s*(r+22-24*t0**.6),y+30+t0*66)],4.6*(1-t0*.7),1,dep=7)
        block(h,m,xx,yy,x,wd+r*1.9+20,y-8,y+3,14,W,3);block(h,m,xx,yy,x,wd+r*1.9+6,y+3,y+8,11,W);block(h,m,xx,yy,x,wd+r*1.9+30,y-13,y-8,17,W)
        e=smooth(H,W,6,4,seed+x)*7;top=(abs(a)<r+r*.95+14)&(yy>y-26+e+abs(a)*.12)&(yy<=y-13);put(h,m,top&(e<4),5)
    for x,r,y in((300,25,-1),(660,27,64),(1000,24,-1)):
        a=dist(xx,x,W);e=np.interp(xx,np.arange(0,W,6),R.normal(size=len(np.arange(0,W,6)))*7);b=(abs(a)<r)&(yy>y+e*(y>0));put(h,m,b,np.sqrt(np.maximum(0,r*r-a**2))*.9);tone=np.where(b,.1+smooth(H,W,5,16,seed+x)*.045,tone)
        for yb in(110,226): cr=abs(yy-yb-smooth(H,W,7,2,seed+yb)*3)<1.2;h=np.where(b&cr,h-5,h)
        for q,t0 in((334,5),(342,6),(322,2)): ring(h,m,x,r+t0,q,3,3)
        block(h,m,xx,yy,x,r*2+26,346,360,22,W)
        for s in(-1,1): stroke(h,m,[(x+np.sin(j*.05+s*1.2)*(r-1),346-j) for j in range(0,int(R.integers(130,250)))],2.2,.8,dep=r)
        for _ in range(13): j=R.uniform(20,230);limb(h,m,x+np.sin(j*.05)*r,346-j,R.uniform(-2.8,-.3),1.5,R.uniform(9,24),1,.12,.4,.02,r)
        put(h,m,(abs(a)<r-1)&(yy>358),20)
    carve_out(name,h,m,ramp,tone)
ruins('van_ruins','rose',31)

# ---- a hall under the earth: huge banded columns, nearly lost in the dark
def hall(name,ramp,seed):
    H,W=360,1240;K.R=np.random.default_rng(seed);h,m=blank(H,W);yy,xx=yx(H,W);g,tn=bricks(H,W,16);tone=np.zeros((H,W),np.float32)
    put(h,m,yy>=0,2-g*1.1);tone=tn*.45-.24
    for c in(150,460,770,1080):   # altar gables between the columns, faint
        a=dist(xx,c,W);z=(abs(a)<62)&(yy>210);put(h,m,z,3);tone[z]=-.17
        for o,s in((0,1.),(-42,.6),(42,.6)):
            b=abs(a-o);gab=yy-(214-52*s)-b*1.5;put(h,m,(gab>0)&(gab<6)&(b<30*s),7);d=np.where(yy<262,np.sqrt(b**2+(yy-262)**2)-19*s,b-19*s);put(h,m,(abs(d)<2.2)&(yy<340)&(yy>200),7);finial_y=214-52*s;put(h,m,(b<1.5)&(yy>finial_y-14)&(yy<finial_y+4),8)
        put(h,m,(abs(a)<70)&(abs(yy-342)<5),8)
    for c in(0,310,620,930):
        a=dist(xx,c,W);r=40;b=(abs(a)<r);z=np.sqrt(np.maximum(0,r*r-a**2))*.62+np.cos(np.arcsin(np.clip(a/r,-1,1))*11)*2.4+12;put(h,m,b&(yy<300),z);tone=np.where(b,.08+np.where(a>8,-.08,0),tone)
        for y in range(26,300,56): put(h,m,b&(abs(yy-y)<1.2),z-5);put(h,m,(abs(a)<r+1)&(yy>y+1)&(yy<y+3.4),z+2)
        for w,y0,y1,q in((r*2+14,298,308,34),(r*2+4,308,330,30),(r*2+22,330,340,37),(r*2+34,340,361,40)): block(h,m,xx,yy,c,w,y0,y1,q,W,3);tone=np.where((abs(a)<w/2)&(yy>y0)&(yy<y1),.03,tone)
        put(h,m,(abs(a)<34)&(yy>313)&(yy<326)&((xx%9)<5),33)
    carve_out(name,h,m,ramp,tone,k=.7)
hall('van_hall','pitch',44)

# ---- what hangs close to the eye: torn black cloth above, thin grass below. The middle is left clear
def rags(name,seed,grass=True):
    H,W=360,1700;r=np.random.default_rng(seed);h,m=blank(H,W);yy,xx=yx(H,W);K.R=r
    for x,w,l in((150,120,74),(640,70,52),(1010,150,88),(1420,90,60)):
        e=np.interp(xx[0],np.arange(0,W,5),r.uniform(-26,16,len(np.arange(0,W,5))))+l*(1-((xx[0]-x)/(w*.62))**2);put(h,m,(abs(xx-x)<w/2)&(yy<e[None,:]),4+np.sin(xx*.35)*2)
        for _ in range(9): X=int(x+r.uniform(-.48,.48)*w);L=int(l+r.uniform(-10,34));put(h,m,(abs(xx-X-np.sin(yy*.08)*1.5)<max(1,r.uniform(.8,2.4)))&(yy<L),5)
    if grass:
        for c in(330,820,1250,1600):
            for _ in range(26): limb(h,m,c+r.normal()*34,364,-1.57+r.normal()*.3,1.5,r.integers(8,28),0,.04,.3)
    carve_out(name,h,m,'front',.1*np.ones((H,W),np.float32))
rags('fore_rags',5)

# ---- shelves of flagstone. The two ends are drawn, the middle repeats out of sight
from make_ground import stones,shade,normal as nrm
RAMPS=dict(chapel='120d13 2a2028 49373c 6f5650 98796a c4a288 e6cda8',sanctuary='0e0e11 24221f 443d31 6b5e45 948260 bfa97c e0cf9f',roots='0d0f0c 20241a 3b3f29 5c5b3a 81794e a99b67 cbbf8c',cathedral='0e1017 222737 3e465b 616b80 8a95a3 b5bfc4 dde2dc',iron='0e0a0c 261a1d 43292a 66403a 8d5f4c b98a66 e0bd8c',gold='1c120c 3a2413 6a4420 9c6b30 cc9a4c efca7c fff0bc',ice='0b1520 16303f 285567 43829a 74b4c4 aedde2 e6fbf8')
def shelf(name,ramp,seed):
    H,W=31,240;T=hexes(ramp);idx,gap=stones(W,H,21,9.5,seed);t=shade(idx,gap,seed);yy,xx=yx(H,W);r=np.random.default_rng(seed)
    n=idx.max()+1;end=np.minimum(xx,W-1-xx);cy=np.array([yy[idx==i].mean() if (idx==i).any() else 99 for i in range(n)]);ex=np.array([end[idx==i].mean() if (idx==i).any() else 0 for i in range(n)])
    keep=np.array([1 if cy[i]<12 else (r.random()<(.8 if cy[i]<19 else .32) and ex[i]>10+cy[i] and yy[idx==i].max()<H-1) for i in range(n)]);m=(keep[idx]>0)&(yy>=2+(((xx//11)*7)%3>1))&(end>=((yy//4)%2))
    t=t-np.clip((yy-11)//7,0,2).astype(int);t=np.where(m&~np.roll(m,1,0),5,t);t=np.where(m&~np.roll(m,-1,0),1,t).clip(1,6).astype(int)
    save(f'{OUT}/{name}',T[t],m,nrm(t.astype(np.float32),2))
for i,(k,v) in enumerate(RAMPS.items()): shelf({'gold':'plank_gold','ice':'plank_ice'}.get(k,'shelf_'+k),v,60+i)
for k in('chapel','sanctuary','roots','cathedral','iron'):   # the column that carries a shelf
    RAMP['p']=hexes(RAMPS[k]);h,m=blank(120,46);yy,xx=yx(120,46);a=abs(xx-22.5);f=np.clip((26-yy)/22.,0,1);bw=9+12*f**1.6
    put(h,m,a<bw,np.sqrt(np.maximum(0,bw*bw-a*a))+np.where(yy<26,2*np.sin((xx-22.5)*.7)*np.sin(yy*.5),np.cos((xx-22.5)*1.4)*.8));put(h,m,(a<22)&(yy<4),14);put(h,m,(a<11.5)&(abs(yy-28)<2),14);put(h,m,(a<9)&(abs(yy-80)<1),4)
    carve_out('post_'+k,h,m,'p',-.1*np.ones((120,46),np.float32))

# ---- things that stand on the ground
def thing(name,H,W,ramp,f,tone=0.):
    h,m=blank(H,W);yy,xx=yx(H,W);t=np.zeros((H,W),np.float32)+tone;f(h,m,yy,xx,t);RAMP['p']=hexes(ramp);carve_out(name,h,m,'p',t)
def coffin(h,m,y,x,t):
    top=(y>8+abs(x-46)*.02)&(y<=17)&(x>6+(17-y)*.7)&(x<84+(17-y)*.5);put(h,m,top,8);t[top]=.2;s=(y>17)&(y<44)&(x>9)&(x<82);put(h,m,s,4);t[s]=-.08
    put(h,m,(abs(y-18)<2)&(x>5)&(x<86),9);put(h,m,(y>41)&(y<48)&(x>5)&(x<86),8);put(h,m,((abs(x-45)<2)&(abs(y-30)<8))|((abs(y-28)<2)&(abs(x-45)<6)),8);put(h,m,(abs(x-12)<2)&(y>18)&(y<42),7);put(h,m,(abs(x-79)<2)&(y>18)&(y<42),7)
thing('coffin',48,92,'0f0c12 1d1820 302834 473b48 635460 8a7780 b8a5a4',coffin)
def pall(h,m,y,x,t): z=(x>8+np.sin(y*.3)*2-(y>28)*(y-28)*.4)&(x<30+np.sin(y*.2)*2+(y>30)*(y-30)*.5)&(y<47);put(h,m,z,5+np.sin(x*.42+y*.03)*2.2);t[z]=(np.where(y<9,.1,-.1)-np.where((y>9)&(y<12),.12,0))[z]
thing('pall',47,40,'1a0a10 34101a 561722 7d222b a63a38 cc6a55 e8a888',pall)
def ladder(h,m,y,x,t):
    for c in(4,17): put(h,m,abs(x-c)<2,4-abs(x-c))
    put(h,m,((y%10)<3)&(x>2)&(x<19),5);t[(y%10<3)&(x>6)&(x<15)]=.06
thing('ladder',40,22,'140c0c 2d1a16 4c2b20 70432d 96633f bd8d5c dfba84',ladder)
def tall(h,m,y,x,t):
    c=abs(x-8);put(h,m,(c<1.6)&(y>14)&(y<86),4);put(h,m,(c<5)&(abs(y-15)<1.5),6);put(h,m,(c<(y-80)*.8)&(y>82)&(y<92),5);put(h,m,(c<3.2)&((abs(y-30)<2)|(abs(y-60)<2)|(abs(y-80)<2)),6);z=(c<2)&(y>4)&(y<=13);put(h,m,z,5);t[z]=.55
thing('tallcandle',92,17,'1a1008 3a2413 6a4420 9c6b30 cc9a4c efd08c fff4d0',tall)
r=np.random.default_rng(9);b0=[(r.uniform(6,90),r.uniform(0,1)) for _ in range(26)]
def bones(h,m,y,x,t):
    for X,k in b0:
        Y=26-k*14*(1-((X-48)/48)**2)
        if k>.45: q=((x-X)/5.)**2+((y-Y)/4.4)**2;put(h,m,q<1,7-q*3);e=((abs(x-X-2)<1.2)|(abs(x-X+2)<1.2))&(abs(y-Y)<1.4);h[e]=0;t[e]=-.7
        else: s=(k*5-1);put(h,m,(abs((y-Y)-(x-X)*s*.4)<1.5)&(abs(x-X)<10),5)
    put(h,m,(y>25)&(abs(x-48)<44),3);t[t==0]=.16
thing('bones',30,96,'16120f 2f2820 4e4433 72654a 9a8a66 c2b48c e8ddb8',bones)
