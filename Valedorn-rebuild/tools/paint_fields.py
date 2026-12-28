"""The Starving Kingdom, room by room. python3 paint_fields.py [room ...]
Open sky, rolling earth and standing straw. The living see dust; the dead still see the harvest."""
import sys,numpy as np,paintkit as k
from paintkit import *
from flat import noise as smooth,hexes,save,mode
k.MOODS['fields']={WALL:'14120f 25211b 3a342a 544b3c 726753 95886d bfb292',TRIM:'12100d 231e18 38301f 53472f 746443 9c885c c9b484',STONE:'100c0a 20180f 362818 544025 7a6036 a88750 dcc182',DARK:'0a0807 120e0b 1c1611 291f17 382b1f 4b3a29 63503a',
 CLOTH:'1d1913 38322a 5b5345 7c7360 a0967e c4ba9d e4dbc0',LEAF:'17120b 2b2213 45371d 67532b 8d7440 b5995c dfc78a',WOOD:'0e0a08 1c1410 30231a 493628 664d39 866a4e ab8c69',BLUE:'1b1a16 35322a 545040 7c755c a59b78 cfc49b f3ebc8',GOLD:'2b1c08 50350f 7c5518 ab7c26 d3a544 f0cc74 fff0b8',BONE:'211d17 3b352a 5c5342 7f745d a5987b c9bd9d ebe2c6'}
def begin(*a):
    global G
    k.begin(*a)
    for n in 'H W xx yy B F R D S'.split(): globals()[n]=getattr(k,n)
    G=H-np.cumprod(S[::-1],0).sum(0).astype(float)          # where the ground is, column by column
def straw(P,x,y,h,lean=0.,mat=LEAF,t=0.,z=6,ear=True,r=.9):
    """one stalk, bowed at the head"""
    p=[(x+lean*h*u*u,y-h*u) for u in np.linspace(0,1,6)];seg(P,p,r,.6,mat,z,t)
    if ear:
        a,b=p[-1]
        for u in range(4): seg(P,[(a+lean*u*3,b-u*2.6),(a+lean*u*3+(2.6 if u%2 else -2.2),b-u*2.6-3)],1.2,.5,mat,z+2,t+.10)
def standing(x0,x1,h=34,seed=1,t=-.10,gaps=()):
    """the unreaped field behind the road: a wall of dead stalks, thinning where something has been through it"""
    n=smooth(H,W,40,900,seed)[0]+smooth(H,W,9,900,seed+1)[0]*.4;hh=h+n*9;top=G[None,:]-hh[None,:];on=(xx>=x0)&(xx<x1)
    for a,b in gaps: hh=np.where((np.arange(W)>a)&(np.arange(W)<b),4,hh)
    top=G[None,:]-hh[None,:]+3*np.sin(xx*1.7)+2*np.sin(xx*.63);z=on&(yy>top)&(yy<G[None,:]+3)
    st=np.sin(xx*1.9+smooth(H,W,5,24,seed+2)*2.6);B.put(z,3+st*1.3,LEAF,t-.12+.07*(st>.3)-np.clip((yy-top)/60,0,1)*.12)
    for i in range(int((x1-x0)/5)):
        x=R.uniform(x0,x1);
        if hh[int(min(W-1,x))]<8: continue
        straw(B,x,G[int(min(W-1,x))]-hh[int(min(W-1,x))]*.35,hh[int(min(W-1,x))]*R.uniform(.7,1.15),R.uniform(-.05,.3),LEAF,t+R.uniform(-.08,.10),7)
def soil(zone=None,things=()):
    """ploughed earth: a skin of roots and stubble, clods, then furrows that follow the hill down into the dark"""
    m=S if zone is None else S&zone;g=G[None,:];d=yy-g;s=k.SEED;sh=np.clip((np.arange(H)[:,None]-g+H).astype(int),0,2*H-1)
    def bend(a): return np.take_along_axis(a,np.clip(np.round(d).astype(int),0,H-1),0)       # lay a pattern along the slope
    ci,cg=rubble(s+61,15,8);ci,cg=bend(ci),bend(cg);tv=np.random.default_rng(s).normal(size=ci.max()+2)*.06
    wav=d+smooth(H,W,60,20,s+2)*7+smooth(H,W,12,8,s+3)*2.2;ln=(wav%17)/17.;F.put(m,2+2.6*np.sin(ln*np.pi),DARK,.05-np.clip(d-22,0,80)*.0024+np.where(ln<.10,-.12,0)+np.where((ln>.1)&(ln<.24),.07,0))
    fine=smooth(H,W,3,2,s+4);F.put(m&(fine>1.25)&(d>14),4,DARK,.16)
    ri,rg=rubble(s+71,30,19);rv=np.random.default_rng(s+9).random(ri.max()+1);cy=np.bincount(ri.ravel(),d.ravel())/np.maximum(1,np.bincount(ri.ravel()));st=m&((rv<.17)&(cy>24)&(cy<96))[ri]&(rg>1.6);F.put(st,2+np.minimum(rg,5)*1.2,STONE,-.10-np.clip(d-30,0,70)*.0016)
    clod=m&(d<13+smooth(H,W,14,900,s+5)*4);F.put(clod,4+np.minimum(cg,2.6)*1.4,STONE,tv[ci]-.09-np.clip(d,0,16)*.010+np.where(cg<.8,-.15,0));F.put(m&(d<4),9+np.sin(xx*.8)*.6,STONE,.05+np.where(d<1.5,.16,0)+smooth(H,W,6,900,s+6)*.03)
    for x,w,what in things:
        y=G[int(x)]+w
        if what=='ribs':                     # an ox that lay down in the furrow
            seg(F,[(x-34,y-2),(x-10,y-7),(x+18,y-6),(x+36,y)],2.2,1.4,BONE,6,-.12)
            for j in range(9): a=x-24+j*6.4;l=17-abs(j-4)*1.6;seg(F,[(a,y-5),(a+3,y+l*.5),(a-1,y+l)],1.5,.8,BONE,6,-.14)
            skull(F,x-42,y+1,5.4,-.06)
        elif what=='jars':                   # the seed nobody dug up again
            for j,(dx,s2) in enumerate(((-15,1.),(4,1.2),(22,.9))): q=np.hypot((xx-x-dx)/(8*s2),(yy-y)/(11*s2));F.put(q<1,4+7*np.sqrt(np.maximum(0,1-q*q)),STONE,-.06);F.put((abs(xx-x-dx)<4.4*s2)&(abs(yy-y+11*s2)<2),11,STONE,.0)
        elif what=='dead':                   # laid head to foot, close together
            for j in range(3): X=x-26+j*26;seg(F,[(X-10,y+j%2*4),(X+10,y+2+j%2*4)],3.4,2.4,CLOTH,4,-.16);skull(F,X-13,y-1+j%2*4,3.8,-.04)
        elif what=='hands':
            for j in range(5): X=x-24+j*12;l=R.uniform(16,26);seg(F,[(X,y+20),(X+2,y+20-l)],1.5,1.1,BONE,5,-.10);[seg(F,[(X+2,y+20-l),(X+2+e*3,y+14-l)],.9,.5,BONE,6,-.06) for e in(-1,0,1)]
    for x in range(6,W-6,9):                 # roots under every tuft, stubble over it
        if not m[int(min(H-1,G[x]+2)),x]: continue
        if R.random()<.5: roots(F,x,G[x]+3,1,R.uniform(10,34),WOOD,1.1,1.,-.06,m,.6)
        for _ in range(3): q=x+R.uniform(-5,5);seg(F,[(q,G[x]+2),(q+R.uniform(-2,3),G[x]-R.uniform(2,6))],.8,.5,LEAF,9,R.uniform(-.06,.10))
def tree(x,y,h,seed=0,lean=0.,fruit=()):
    """dead at the heart, and hung with the dolls they plaited for luck"""
    r=np.random.default_rng(seed);tips=[]
    def grow(p,a,l,w,n):
        q=[p]
        for _ in range(5): a+=r.normal()*.16;q.append((q[-1][0]+np.cos(a)*l/5,q[-1][1]+np.sin(a)*l/5))
        seg(B,q,w,w*.66,WOOD,8,-.04)
        if n==0: tips.append(q[-1]);return
        for s in(-1,1): grow(q[-1],a+s*r.uniform(.3,.72)+(-np.pi/2-a)*.12,l*r.uniform(.6,.8),w*.66,n-1)
        if n>2 and r.random()<.8: grow(q[3],a+r.choice((-1,1))*r.uniform(.8,1.2),l*.5,w*.45,1)
    grow((x,y),-np.pi/2+lean,h*.40,7.5,4)
    for s in(-1,1,.3): seg(B,[(x+s*3,y-14),(x+s*11,y-3),(x+s*24,y+3)],4,1.2,WOOD,7,-.05)
    return tips
def doll(x,y):
    """a corn dolly: a bound sheaf with arms"""
    seg(B,[(x,y-16),(x,y)],.7,.7,WOOD,7,.02);[seg(B,[(x,y),(x+j*1.6,y+17)],1.2,.7,LEAF,9,.03+.05*(j%2)) for j in range(-3,4)];seg(B,[(x-7,y+6),(x+7,y+6)],1.4,1.4,LEAF,12,.08);B.put(np.hypot(xx-x,yy-y)<3.2,13,LEAF,.10);B.put((abs(yy-y-9)<1)&(abs(xx-x)<4),14,RED,-.05)
def cottage(cx,half,foot,eave,ridge,seed=3,burnt=.55,door=0,chimney=1):
    """timber and daub on a stone footing; the thatch has slid off one side and the rafters stand bare"""
    h,m=courses(seed,9,14,14,28);a=abs(xx-cx);sl=(eave-ridge)/half;gab=ridge+a*sl;body=(a<half)&(yy>np.where(yy<eave,gab,0))&(yy<foot);loss=smooth(H,W,10,9,seed)*9+(xx-cx)*burnt;top=body&(yy>ridge+12+np.clip(loss,-8,60))
    pl=smooth(H,W,12,12,seed+3)>-.5;B.put(top,h,WALL,m-.14);z=top&(yy<foot-24)&pl;B.put(z,4+smooth(H,W,6,6,seed+4)*.3,WALL,-.02+np.round(smooth(H,W,12,16,seed+5)*2)*.03)
    if chimney: X=cx-half+10;c=(abs(xx-X)<10)&(yy>ridge-16)&(yy<foot);B.put(c,8+h*.8,WALL,m-.02);B.put((abs(xx-X)<13)&(yy>ridge-19)&(yy<ridge-14),14,TRIM,.05);smoke(X,ridge-20)
    for y in(foot-26,eave+2): B.put(top&(abs(yy-y)<2.6),9,WOOD,-.02)
    for j in range(-2,3): X=cx+j*half*.46;B.put(top&(abs(xx-X)<2.4),9.5,WOOD,.0)
    for s in(-1,1): B.put(top&(yy>eave)&(yy<foot-26)&(abs((xx-cx-s*half*.69)*s-(yy-(eave+foot-26)/2)*.55)<2),9,WOOD,-.04)
    X=cx+door;d=arch(X,11,foot-30,foot,1.2);B.put((d>0)&(d<4)&(yy<foot),11,WOOD,.04);B.put(d<=0,0,DARK,-.06);X=cx-half*.46+half*.23;w=box(X-7,eave+12,X+7,eave+28);B.put(box(X-10,eave+9,X+10,eave+31),10,WOOD,.03);B.cut(w);B.put(w&((abs(xx-X)<1)|(abs(yy-eave-20)<1)),6,WOOD)
    for j in range(9):                   # rafters
        u=j/8.;X=cx+half*u*1.08;Y=ridge+half*u*sl*1.08;seg(B,[(X-2,Y-3),(X+2,Y+20-6*u)],1.4,1.,WOOD,10,-.05)
    seg(B,[(cx,ridge-4),(cx+half*1.14,eave+9)],2.4,2.,WOOD,13,.03);seg(B,[(cx-half*1.16,eave+10),(cx+3,ridge-6)],2.4,2.4,WOOD,10,.0)
    th=(xx<cx+7)&(xx>cx-half*1.2)&(yy>gab-13)&(yy<gab+9+4*np.sin(xx*1.1)+smooth(H,W,4,900,seed)*3);st=np.sin(xx*1.5+yy*.9);B.put(th,14+st,LEAF,-.03+.06*(st>.2)-np.clip((yy-gab)/40,0,.2));B.put(th&(yy<gab-10),17,LEAF,.10)
def smoke(x,y): D.setdefault('smoke',[]).append([x,y])
def mill(cx,foot,top,r0=34,sails=112):
    """the tower of a windmill, its cap askew. The sails are their own picture, and turn"""
    h,m=courses(17,11,16,15,30);a=abs(xx-cx);w=r0+(yy-top)*.115;b=(a<w)&(yy>top)&(yy<foot+4);rd=np.sqrt(np.maximum(0,w*w-(xx-cx)**2));B.put(b,8+rd*.8+h*.8,WALL,m*.9-.07);pl=b&(smooth(H,W,16,16,8)>.35);B.put(pl,10+rd*.8,WALL,.0)
    y=foot-92;g=(abs(yy-y)<3)&(a<w+15);B.put(g,40,WOOD,.05)
    for j in range(-6,7): X=cx+j*10;B.put((abs(xx-X)<1.2)&(yy>y-17)&(yy<y)&(a<w+15),41,WOOD,.0);seg(B,[(X*.55+cx*.45,y+20),(X,y+2)],1.6,1.2,WOOD,30,-.12) if j%2==0 else None
    B.put((abs(yy-y+17)<1.4)&(a<w+15),42,WOOD,.06);d=arch(cx,14,foot-34,foot,1.3);B.put((d>0)&(d<7)&(yy<foot),40-abs(d-3)*.6,TRIM,.0);B.put(d<=0,3,DARK,-.06)
    for x,yq in((cx-9,foot-126),(cx+10,top+34)): B.put(box(x-8,yq-12,x+8,yq+12),42,TRIM,-.02);B.put(box(x-5,yq-9,x+5,yq+9),10,GOLD,-.10);B.put(box(x-5,yq-9,x+5,yq+9)&((abs(xx-x)<1)|(abs(yy-yq)<1)),14,WOOD,-.05);lamp(x,yq,64,.8,'fire')
    cap=(yy>top-34)&(yy<top+5)&(a<(yy-top+36)*1.18+3);st=np.sin((yy+a*.35)*1.05);B.put(cap,30-a*.35+st,WOOD,-.02-.08*(st>.7));B.put((abs(yy-top-3)<3)&(a<r0+12),34,WOOD,.05);seg(B,[(cx,top-34),(cx,top-48)],1.6,.8,IRON,30,.05)
    D.setdefault('gears',[]).append([cx,top-10,'sails',.16,.5])
def saint(x,foot,h=112):
    """Our Lady of the Sheaf, at the turn of the road. Somebody has taken the face to look for bread in it"""
    band(B,x-20,x+20,foot-16,((4,2),(6,0),(6,4)),TRIM,8);column(B,x,8,foot-h*.52,foot-14,TRIM,6,(foot-h*.3,),-.02,4);capital(B,x,8,foot-h*.56,TRIM,.02);mourner(B,x,foot-h*.56,h*.46,WALL,.06,12)
    for s in(-1,1): column(B,x+s*17,1.8,foot-h*1.0,foot-h*.54,TRIM,8,(),.0)
    y=foot-h*1.0;B.put((yy>y-26)&(yy<y+3)&(abs(xx-x)<(yy-y+29)*.86),13-abs(xx-x)*.2,TRIM,.02);B.put((yy>y-15)&(yy<y+1)&(abs(xx-x)<(yy-y+17)*.80),8,DARK,.02);seg(B,[(x,y-25),(x,y-42)],1.7,1.4,TRIM,14,.05);seg(B,[(x-7,y-35),(x+7,y-35)],1.5,1.5,TRIM,14,.05)
    for j in range(-4,5): seg(B,[(x+j*.8,foot-h*.70),(x+j*2.4,foot-h*.90)],.9,.6,LEAF,24,.08)
def hurdle(x0,x1,h=24,seed=1):
    r=np.random.default_rng(seed)
    for x in np.arange(x0,x1,24): y=G[int(min(W-1,x))];seg(B,[(x,y+3),(x+r.uniform(-4,4),y-h*r.uniform(.8,1.15))],2.2,1.7,WOOD,16,.02)
    for q in(.45,.8): p=[(x,G[int(min(W-1,x))]-h*q+r.uniform(-2,2)) for x in np.arange(x0-6,x1+4,12)];seg(B,p,1.6,1.4,WOOD,18,.05)
# ================================================================ the road out of the dark
def harvest_road():
    begin('Harvest Road','fields',301)
    standing(90,W,40,5,-.12,((90,150),(300,440),(700,850),(1040,1170)))
    # the gate you came through, in what is left of the parish wall
    h,m=courses(41,12,19,20,42);e=64+smooth(H,W,30,30,6)*14+(xx-20)*1.05+np.round(smooth(H,W,9,900,7)*4)*3;z=(xx<172)&(yy>e)&(yy<304);B.put(z,h,WALL,m-.10);B.put(z&(yy<e+3),6,WALL,.12);pl=z&(smooth(H,W,22,20,8)>.45);B.put(pl,4.4,WALL,.0)
    deep(62,30,232,300,0.,1.3,True,9);band(B,14,118,176,((3,3),(5,1),(3,4)),TRIM,6)
    # and the first wall of the mill yard, where the road goes on
    e=74+smooth(H,W,30,30,16)*12+(1280-xx)*1.3+np.round(smooth(H,W,9,900,17)*4)*3;z=(xx>1196)&(yy>e)&(yy<304);B.put(z,h,WALL,m-.10);B.put(z&(yy<e+3),6,WALL,.12);d=arch(1250,25,238,300,1.3);surround(d,1250,25,238,300,8);B.cut(d<=0)
    cottage(766,64,222,150,92,12,.75,14);hurdle(610,690,24,3);hurdle(850,960,24,4);hurdle(170,250,22,5)
    saint(372,242,122);tips=tree(530,284,176,14,.06);
    for i in(1,4,7,10,13):
        if i<len(tips): doll(tips[i][0],tips[i][1]+15)
    mill(1112,302,122,34)
    footing();soil(yy>=G[None,:],((262,46,'dead'),(470,52,'jars'),(760,52,'ribs'),(1020,40,'hands'),(1190,46,'dead')))
    F.m[(yy<G[None,:]-1)&(F.m==STONE)]=WALL
    ivy(F,14,60,90,None,LEAF,-.05);debris((22,60,300,9),(150,180,300,5),(1240,1262,300,6))
    crows((372,242-164,0),(tips[3][0],tips[3][1]-2,0),(tips[8][0],tips[8][1]-2,0),(690,197,0),(884,226,0),(760,86,0))
    D['ropes']=[[tips[5][0],tips[5][1],44,0]];D['shafts']=[[180,-20,360,-20,-150,330,.8],[560,-20,700,-20,-150,330,.6],[900,-20,1010,-20,-150,330,.7]];lamp(320,120,330,.5);lamp(740,110,320,.5);lamp(1110,120,330,.6)
    near(('wheat',30,0,13,120),('wheat',560,0,9,84),('wheat',930,0,14,120),('wheat',1340,0,9,90),('wheat',1700,0,14,130));finish()
def boards(x0,x1,y0,y1,t=0.,P=None,w=11,mat=WOOD,z=3):
    """upright planking, some of it sprung or gone"""
    P=P or B;n=np.floor((xx-x0)/w);r=np.random.default_rng(int(x0+y0));tv=r.normal(size=400)*.045;top=y0+r.uniform(0,5,400)[np.clip(n,0,399).astype(int)];e=((xx-x0)%w);m=(xx>=x0)&(xx<x1)&(yy>=top)&(yy<y1)
    P.put(m,z+np.minimum(np.minimum(e,w-e),2)*.8+smooth(H,W,1.2,26,int(x0)+3)*.35,mat,tv[np.clip(n,0,399).astype(int)]+t+np.where(e<1,-.14,0));return m
def beam(x0,y0,x1,y1,r=4.,t=0.,P=None,z=12): seg(P or B,[(x0,y0),(x1,y1)],r+1.2,r+1.2,WOOD,z-2,t-.12);seg(P or B,[(x0,y0),(x1,y1)],r,r,WOOD,z,t)
def truss(cx,half,y,rise,foot,t=0.):
    """a pair of rafters, a tie beam, and posts to carry them"""
    beam(cx-half,y,cx+half,y,4.5,t);beam(cx-half,y,cx,y-rise,4,t);beam(cx,y-rise,cx+half,y,4,t);beam(cx,y-rise,cx,y,3.4,t-.02)
    for s in(-1,1): beam(cx+s*half,y,cx+s*half,foot,5,t);beam(cx+s*half,y+34,cx+s*(half-32),y,3,t-.03);B.put(box(cx+s*half-9,foot-10,cx+s*half+9,foot),16,TRIM,-.03)
def stage(x0,x1,y,posts=(),foot=None):
    """a timber landing: planks across bearers, on legs braced to the ground"""
    for p in posts:
        beam(p,y+6,p,foot,4.2,-.08,F,6);[beam(p,y+44,e,y+8,2.6,-.10,F,6) for e in(p-30,p+30) if x0+4<e<x1-4]
    on=(xx>=x0)&(xx<x1);u=(xx-x0)%16;F.put(on&(yy>=y+8)&(yy<y+15),10,WOOD,-.14);[F.put(box(X-4,y+7,X+4,y+19),13,WOOD,-.06) for X in np.arange(x0+9,x1,27)]
    F.put(on&(yy>=y-1)&(yy<y+9),14+np.minimum(np.minimum(u,16-u),1.5)+smooth(H,W,14,1.4,int(x0+y))*.4,WOOD,.05-np.clip(yy-y-2,0,8)*.02+np.where(yy<y+1,.20,0)+np.where(u<1,-.16,0))
def sacks(x,foot,n=3,P=None,t=0.):
    P=P or B;spots=[(0,0,1.),(25,0,.95),(12,-17,.9),(-24,0,.9),(-12,-17,.85),(0,-33,.8)]
    for dx,dy,s in spots[:n]:
        u,v=(xx-x-dx)/(13*s),(yy-foot-dy+10*s)/(11*s);q=(abs(u)**2.6+abs(v)**2.6);P.put(q<1,8+8*np.sqrt(np.maximum(0,1-q))+np.sin(xx*.9+yy*.3)*.5,CLOTH,-.12+t);P.put((abs(xx-x-dx-2)<3*s)&(yy>foot+dy-25*s)&(yy<foot+dy-19*s),13,CLOTH,-.04+t);P.put((abs(xx-x-dx-2)<4*s)&(abs(yy-foot-dy+20*s)<1.2),15,WOOD,.02)
def pots(x,foot,n=3,P=None):
    P=P or B
    for j in range(n):
        X=x+j*19-(n-1)*9.5;s=[1.,.78,.9,.7][j%4];u,v=(xx-X)/(8.5*s),(yy-foot+12*s)/(12.5*s);q=np.hypot(u,v);P.put((q<1)&(yy<foot),8+8*np.sqrt(np.maximum(0,1-q*q)),STONE,-.04);P.put((abs(xx-X)<5*s)&(yy>foot-27*s)&(yy<foot-22*s),13,STONE,.05);P.put((abs(yy-foot+13*s)<1)&(abs(xx-X)<8*s),17,DARK,.0)
def bin_(x0,x1,y,foot,fill=.5):
    """a corn bin as deep as a man; what is in it now is mostly husks"""
    z=(xx>=x0-3)&(xx<x1+3)&(yy>y-fill*20*np.sin(np.clip((xx-x0)/(x1-x0),0,1)*np.pi)+smooth(H,W,4,3,int(x0))*1.4)&(yy<y+12);B.put(z,8+smooth(H,W,1.6,1.4,int(x1))*1.2,LEAF,.0);m=boards(x0,x1,y,foot,.0,B,12,WOOD,14)
    for q in(y+9,foot-12): B.put(box(x0-3,q-2.5,x1+3,q+2.5),19,IRON,.0)
def shelf(x0,x1,y,what='pots'):
    B.put(box(x0,y,x1,y+4),12,WOOD,.05);[B.put(box(X-2,y+4,X+2,y+11),10,WOOD,-.04) for X in(x0+8,x1-8)];x=x0+12
    while x<x1-8: pots(x,y,1) if R.random()<.7 else skull(B,x,y-5,4.4,-.02);x+=R.uniform(17,24)
def guest(x,foot,s=1.,seed=0):
    """they were asked to wait for the first course"""
    r=np.random.default_rng(seed);h=94*s;d=arch(x,15*s,foot-h*.72,foot,1.25);B.put((d<=0),8,WOOD,-.10);B.put((d>-3.4)&(d<=0),13,WOOD,.06);[B.put(np.hypot(xx-x-q*15*s,yy-foot+h*.74)<3*s,15,WOOD,.10) for q in(-1,1)];B.put(np.hypot(xx-x,yy-foot+h*1.0)<3.6*s,15,WOOD,.08)
    lean=r.uniform(-3,3);w=(8+np.clip((yy-foot+h*.62)/(h*.5),0,1)*6)*s;b=(abs(xx-x-lean*.3)<w)&(yy>foot-h*.62)&(yy<foot-4);B.put(b,15+np.sin((xx-x)*.8)*1.2,CLOTH if seed%3 else RED,-.20);skull(B,x+lean,foot-h*.70+r.uniform(0,3),6*s,-.02)
    for q in(-1,1): seg(B,[(x+q*8*s,foot-h*.56),(x+q*12*s,foot-h*.40),(x+q*5*s,foot-h*.33)],1.7*s,1.2*s,BONE,18,-.10)
# ================================================================ inside the mill
def broken_mill():
    begin('Broken Mill','fields',302);wall(.55,1.7,-.03)
    # up on the leads there is no wall, only sky under the eaves
    B.cut(box(372,40,640,124));[beam(x,36,x,122,4.4,.02) for x in(388,470,552,626)];beam(362,46,640,46,4,.0);[beam(x,66,x+s*20,46,2.6,-.02) for x in(388,470,552,626) for s in(-1,1)]
    window(98,34,120,206,None,.0,1.3,10,False,1.,-.2);slit(310,64,112,10,1.)
    for y in(214,360,470,580): beam(20,y,362,y,5,-.03)
    for x in(26,172,268,352): beam(x,40,x,662,5,-.05)
    beam(26,250,60,216,3.4);beam(172,250,138,216,3.4)
    # the great spindle runs the whole height of the tower and still tries to turn
    column(B,310,8,120,664,WOOD,22,[150,300,440,560],.02,3)
    for x,y,r,sp,ph in((310,250,56,.30,0),(216,250,34,-.5,.1),(128,250,34,.5,.0),(310,430,56,-.30,.1),(96,430,34,.5,0)): D.setdefault('gears',[]).append([x,y,'cog_%d'%r,sp,ph])
    for y,s in((300,1.),(520,1.1)):           # millstones, one cracked across
        w=44*s;B.put((abs(xx-310)<w)&(yy>y-1)&(yy<y+15),30+np.sqrt(np.maximum(0,w*w-(xx-310)**2))*.3,TRIM,-.02);B.put((abs(xx-310)<w)&(abs(yy-y-7)<1),24,DARK,.0);B.put((abs(xx-310)<w)&(abs(((xx-310)/7)%1-.5)>.42)&(yy>y)&(yy<y+15),28,TRIM,-.12);beam(310-w,y+18,310+w,y+18,3.4,-.04)
    window(98,26,420,470,None,.0,1.3,8,False,.7,-.3);boards(24,176,590,660,-.10);shelf(30,168,546);shelf(30,168,506);sacks(140,300,5);sacks(56,660,3);pots(152,660,3);sacks(330,660,2);cracks(8)
    skirt=(yy>640)&(yy<661)&(yy>652-7*np.sin(xx*.045)**2)&(xx<360);B.put(skirt,20+smooth(H,W,4,2,5)*.6,BONE,-.16)     # flour, and then dust
    footing(((500,60,210,330,'skulls'),(500,50,420,560,96),(220,28,400,540,'skulls'),(220,24,80,180,66),(500,60,620,712,'skulls'),(120,40,306,352,0)));corbels(24,178,360,24);debris((22,50,300,8),(160,178,660,8),(262,290,660,7),(366,400,120,8),(230,256,300,6))
    for x,y,n in((196,200,40),(376,300,60),(376,480,70)): ivy(F,x,y,n,None,LEAF,-.08)
    D['ropes']=[[284,44,170,0],[340,44,250,0],[60,44,60,0],[340,366,150,0],[60,366,40,0]];D['cloths']=[[172,60,70,0],[268,380,80,0]];crows((470,34,0),(98,206,0),(552,120,1));D['drips']=[];D['embers']=[];lamp(310,250,200,.6);lamp(96,600,160,.7,'fire');lamp(310,600,170,.6,'fire');smoke(600,30)
    near(('chain',180,210,220),('chain',196,170,180),('chain',330,640,330),('wheat',30,0,8,80),('wheat',820,0,10,110),('pillar',846,0,15));finish()
# ================================================================ the fields themselves
def fields_of_want():
    begin('Fields of Want','fields',303);standing(24,W-22,44,6,-.12,((0,60),(520,660),(1040,1170),(1340,1500),(1700,1900)))
    h,m=courses(43,12,19,20,42);e=346+smooth(H,W,30,30,6)*14+xx*.9+np.round(smooth(H,W,9,900,7)*4)*3;z=(xx<150)&(yy>e)&(yy<486);B.put(z,h,WALL,m-.10);B.put(z&(yy<e+3),6,WALL,.12);hurdle(170,340,26,3);hurdle(690,830,26,4);hurdle(1500,1600,26,5)
    saint(398,562,128);cottage(584,60,522,446,384,14,.75,12)
    tips=tree(884,624,220,21,.10);[doll(tips[i][0],tips[i][1]+15) for i in(0,3,6,9,12,15) if i<len(tips)]
    mill(1102,562,372,36)
    # the hoist that used to lift the harvest up to the king's store
    for x in(1390,1490): beam(x,250,x,642 if x<1430 else 604,5,-.02)
    for a,b,c,d in((1390,330,1490,440),(1490,330,1390,440),(1390,450,1490,560),(1490,450,1390,560)): beam(a,b,c,d,3,-.06)
    beam(1350,250,1560,250,5,.02);beam(1390,284,1352,252,3);beam(1490,284,1540,252,3);chain(B,1552,254,352,3.6,IRON);sacks(1552,384,1);sacks(1450,320,3)
    # the granary stands on arches, out of reach of the rats and of everyone else
    h,m=courses(47,12,19,20,42);B.put((xx>1700)&(yy>338)&(yy<662),h,WALL,m-.12)
    for cx in(1764,1856): d=arch(cx,34,440,662,1.25);surround(d,cx,34,440,662,9);B.cut(d<=0)
    band(B,1700,1920,392,((3,4),(6,1),(3,4)),TRIM,7);g=(xx>1752)&(yy>150)&(yy<302);boards(1752,1920,150,302,-.02);[beam(x,150,x,300,4) for x in(1756,1836,1912)];beam(1740,226,1920,226,4);beam(1730,166,1840,92,5);beam(1836,92,1920,150,5);th=(yy>96+abs(xx-1838)*.68-14)&(yy<96+abs(xx-1838)*.68+10+3*np.sin(xx*1.1))&(xx>1726);B.put(th,16+np.sin(xx*1.5+yy*.9),LEAF,.0)
    d=arch(1884,20,250,300,1.2);B.put((d>0)&(d<5)&(yy<300),15,WOOD,.05);B.put(d<=0,2,DARK,.0);lamp(1884,270,90,.9,'fire')
    footing();soil((yy>=G[None,:]-1)&~((xx>1700)&(yy<345)),((90,60,'dead'),(300,64,'ribs'),(420,58,'jars'),(560,58,'dead'),(740,70,'hands'),(880,56,'dead'),(1000,64,'ribs'),(1100,60,'hands'),(1260,66,'jars'),(1370,48,'ribs'),(1540,60,'dead'),(1680,60,'hands'),(1810,40,'dead')))
    F.m[((xx<20)|(xx>1700))&(yy<G[None,:]-1)&(F.m==STONE)]=WALL
    stage(1220,1320,500,(1270,),628);stage(1380,1500,320,(),0);corbels(1724,1896,340,24)
    debris((22,60,480,10),(560,640,520,6),(1730,1760,300,7),(1850,1890,660,8));crows((398,398,0),(tips[2][0],tips[2][1]-2,0),(tips[7][0],tips[7][1]-2,0),(tips[11][0],tips[11][1]-2,0),(584,378,0),(1400,245,0),(1500,245,0),(1838,84,0),(1740,300,1))
    D['ropes']=[[1360,254,60,0],[tips[4][0],tips[4][1],44,0]];D['shafts']=[[x,-20,x+w,-20,-300,690,s] for x,w,s in((300,190,.7),(760,150,.6),(1180,130,.6),(1640,170,.7))]
    [lamp(x,y,330,.5) for x,y in((300,400),(700,420),(1000,460),(1440,460),(1780,520),(1500,200),(1840,200))];near(('wheat',60,0,12,120),('wheat',700,0,9,100),('wheat',1240,0,12,130),('wheat',1800,0,9,100),('wheat',2330,0,13,130));finish()
# ================================================================ what they starved beside
def the_granary():
    begin('The Granary','fields',304);boards(20,620,36,302,-.10,B,17);n=smooth(H,W,8,30,4)
    for x,w in((86,30),(330,44),(486,26)):       # where boards have gone, the light comes in
        z=(abs(xx-x)<w+n*5)&(yy>70+n*14)&(yy<176+n*16)&(((xx-20)%17)>2.5);B.cut(z);D['shafts'].append([x-w,90,x+w,90,-60,210,1.1]);lamp(x,130,130,.7);glow(x,130,60,.10)
    for y in(70,190): beam(20,y,620,y,3.4,-.04)
    for cx,hf in((140,112),(364,112),(588,112)): truss(cx,hf,92,46,300)
    bin_(40,118,214,300,.7);bin_(132,212,226,300,.4);bin_(250,330,196,262,.9);bin_(340,410,204,262,.5);bin_(436,520,232,300,.3)
    shelf(536,616,250);shelf(536,616,214);sacks(228,300,2);sacks(440,300,2);sacks(596,300,5)
    chain(B,292,96,150,3.4,IRON);sacks(292,182,1);chain(B,206,96,126,3.4,IRON);sacks(206,158,1)
    footing(((110,46,310,352,'skulls'),(330,56,284,346,0),(330,40,296,346,'skulls'),(540,40,310,352,'skulls')));stage(460,560,200,(510,),300)
    haunch(20,40,1,44,44);haunch(620,40,-1,44,44);debris((22,44,300,7),(424,450,300,7),(596,618,300,8));crows((250,87,0),(478,87,0),(364,42,0));D['ropes']=[[420,96,50,0],[60,96,40,0]];D['embers']=[];lamp(330,230,170,.6,'fire');lamp(560,250,130,.8,'fire')
    near(('chain',40,170,180),('rags',500,0,90,56),('wheat',20,0,9,80),('wheat',620,0,9,90));finish()
# ================================================================ the king at his table
def the_empty_table():
    begin('The Empty Table','fields',305);wall(.5,1.8,-.02);S2=(96,320,544)
    for x in S2: window(x if x!=96 else 152,44 if x==320 else 38,112 if x==320 else 122,214,None,.0,1.3,11,False,1.2,-.25)
    broken_top(46,14,4,24,616)
    band(B,20,620,228,((3,4),(6,1),(3,5)),TRIM,7);arcade(24,616,18,242,262,(),-.06)
    for x in(30,232,408,610): shaft(x,8,100,262,-.02,5,92)
    for x in(66,): niche(x,18,140,214,0)
    for a,b in((30,232),(232,408),(408,610)): m=(a+b)/2;rib(a,92,m-18,44,2.0,3.4,-.02);rib(b,92,m+18,44,2.0,3.4,-.02)
    [beam(x,58+q,x+34,10+q,3.4,-.04) for x,q in((60,0),(120,6),(420,2),(500,8),(570,0))]
    # his chair, plaited from the last sheaves; and those who were invited
    for j in range(21): a=-np.pi/2+(j-10)*.115;l=88-abs(j-10)*3.4;c,s=np.cos(a),np.sin(a);straw(B,320+c*18,220+s*14,0.01,0,LEAF,0,16,False);seg(B,[(320+c*18,222+s*16),(320+c*l,222+s*l)],2.2,1.,LEAF,14+j%2*2,-.04+j%2*.06);[seg(B,[(320+c*(l-u*4),222+s*(l-u*4)),(320+c*(l-u*4)-s*4*q+c*5,222+s*(l-u*4)+c*4*q+s*5)],1.4,.6,LEAF,17,.10) for u in range(4) for q in(-1,1)]
    B.put(box(294,170,346,262),24,WOOD,-.10);B.put(box(300,178,340,232),17,RED,-.10+.05*np.sin(xx*.8));B.put(box(288,226,352,236),30,WOOD,.04);[(B.put(box(320+q*30-5,196,320+q*30+5,262),28,WOOD,-.02),skull(B,320+q*30,190,6,.0)) for q in(-1,1)]
    seg(B,[(306,168),(290,150),(286,128),(296,112)],4,1.2,BONE,30,-.02);seg(B,[(334,168),(350,150),(354,128),(344,112)],4,1.2,BONE,30,-.02);skull(B,320,164,9,.02)
    for i,x in enumerate((92,130,190,272-12,392,440,500,552)): guest(x,264,.86,i+1)
    for x,s in((66,1.),(574,1.)): sacks(x,264,1)
    cracks(5);footing(((110,50,308,352,'skulls'),(320,60,306,352,'skulls'),(530,50,308,352,'skulls')));F.m[(yy<290)&(F.m==STONE)]=WALL;debris((22,48,300,9),(590,618,300,10))
    D['cloths']=[[232,112,90,0],[408,112,90,1]];D['ropes']=[[200,30,40,0],[470,30,50,0]];crows((190,212,0),(500,50,0),(232,88,0));lamp(320,190,200,.8,'fire');D['embers']=[[320,262,260]]
    near(('wheat',10,0,13,110),('wheat',330,0,5,60),('wheat',640,0,13,120),('rags',0,0,70,60),('chain',610,70,90));finish()
# ================================================================ off the road: what was kept back
def the_seed_vault():
    begin('The Seed Vault','fields',306);wall(.45,1.7,-.05)
    # a cellar cut under the mill, dry as a bone, where next year's harvest was locked away from this year's hunger
    for x0,x1 in((40,240),(700,800),(830,1240)):
        n=max(1,int((x1-x0)/110))
        for j in range(n): cx=x0+(j+.5)*(x1-x0)/n;deep(cx,38,168,298,-.03,1.1,True,8)
    for x in(26,252,690,816,1010,1256): column(B,x,13,70,300,TRIM,8,(200,),-.03,0);capital(B,x,13,66,TRIM,.0);base(B,x,13,300,TRIM,-.02)
    for a,b in((26,252),(252,690),(816,1010),(1010,1256)): m=(a+b)/2;rib(a,68,m,30,2.3,3.4,-.03);rib(b,68,m,30,2.3,3.4,-.03)
    # bins and jars, sealed with wax and with threats
    for a,b,y,f in((880,960,218,.8),(1080,1160,206,.5),(290,380,230,.25)): bin_(a,b,y,300,f)
    shelf(60,220,150);shelf(840,980,134);shelf(1040,1220,150);shelf(700,790,150)
    sacks(1000,300,3);sacks(1200,300,5);sacks(150,300,3);sacks(724,300,2);pots(206,300,3);pots(790,300,2);pots(410,300,1)
    for x,y in((470,210),(560,196)): chain(B,x,20,y,3.6,IRON);sacks(x,y+34,1)
    # the collapsed middle: the floor went, and the grain ran out through it for a whole winter
    z=(xx>420)&(xx<600)&(yy>150-18*np.sin((xx-420)/180*np.pi)+smooth(H,W,8,8,4)*7)&(yy<340);B.cut(z&(yy>400));pile=(xx>430)&(xx<590)&(yy>330-34*np.sin((xx-430)/160*np.pi))&(yy<342);B.put(pile,14+smooth(H,W,1.6,1.4,9)*1.4,LEAF,-.05)
    for x in(424,596): roots(B,x,40,4,120,WOOD,2.6,1.,-.05)
    footing(((110,60,306,352,'skulls'),(330,56,306,352,0),(720,60,306,352,'skulls'),(1010,60,306,352,'skulls')));corbels(420,600,40,21);cracks(10);debris((400,419,300,8),(600,632,300,9),(1240,1262,300,6),(22,40,300,5))
    D['ropes']=[[880,40,70,0],[1120,40,90,0],[330,40,80,0]];D['drips']=[[512,40,330]];D['embers']=[]
    [lamp(x,y,r,e,q) for x,y,r,e,q in((60,250,170,.7,'fire'),(200,130,170,.7,'fire'),(510,180,230,.8,'sky'),(750,230,150,.6,'fire'),(900,170,200,.9,'fire'),(1130,170,220,1.,'fire'),(330,180,180,.6,'sky'))];glow(1130,170,80,.07);glow(510,180,90,.05);glow(150,170,70,.05)
    near(('chain',150,170,220),('wheat',620,0,8,70),('chain',1180,150,200),('rags',1440,0,70,70));finish()
def the_dry_canal():
    begin('The Dry Canal','fields',307)
    # the lock wall behind, with the mark where the water used to stand
    h,m=courses(51,13,21,22,46);e=92+smooth(H,W,30,30,6)*12+np.round(smooth(H,W,9,900,7)*4)*3;z=(yy>e)&(yy<306);B.put(z,h,WALL,m-.10);B.put(z&(yy<e+3),6,WALL,.12)
    wet=z&(yy>206+smooth(H,W,40,900,8)*3);B.t[wet]-=.09;B.put(z&(abs(yy-205-smooth(H,W,40,900,8)*3)<1.6),6,LEAF,.02)
    for cx in(250,560,1150): deep(cx,46,190,304,-.04,1.15,True,10)
    for x in(120,400,700,1000,1230): column(B,x,12,96,304,TRIM,8,(200,),-.04,0);capital(B,x,12,92,TRIM,.0)
    # a lock gate, sprung from its hinges
    boards(822,936,120,304,-.02,B,15,WOOD,9);[beam(818,y,940,y,5,.0,B,16) for y in(140,210,280)];beam(822,284,936,140,4,-.02,B,17);[B.put(np.hypot(xx-820,yy-y)<5,22,IRON,.05) for y in(140,280)]
    # boats, on their sides like cattle
    for cx,foot,l,a in((330,303,86,-.10),(640,302,74,.12),(1080,303,92,-.05)):
        u=(xx-cx)/l;hull=(abs(u)<1)&(yy>foot-40*(1-abs(u)**2.6)-8+(xx-cx)*a)&(yy<foot-10*abs(u)**3);n=((yy-foot)-(xx-cx)*a)%9;B.put(hull,10+8*np.sqrt(np.maximum(0,1-u*u))+np.minimum(n,9-n)*.4,WOOD,-.06+np.where(n<1,-.14,0));seg(B,[(cx+q*l,foot-40*(1-abs(q)**2.6)-8+q*l*a) for q in np.linspace(-1,1,21)],2.6,2.6,WOOD,22,.06)
        for q in(-.5,-.1,.3,.65): seg(B,[(cx+q*l,foot-40*(1-abs(q)**2.6)-6+q*l*a),(cx+q*l+6,foot-70*(1-abs(q)**2.6)-10+q*l*a)],1.8,1.1,WOOD,12,-.02)
    seg(B,[(330,262),(348,120)],3.,1.8,WOOD,20,.0);[seg(B,[(348,122),(348+q*46,196+abs(q)*30)],.7,.7,WOOD,18,.02) for q in(-1,.2,1)];B.put((xx>350)&(xx<350+34*np.clip((yy-128)/60,0,1)+4*np.sin(yy*.2))&(yy>128)&(yy<196+6*np.sin(xx*.5)),15+np.sin(xx*.5)*1.4,CLOTH,-.06)
    for x in(150,520,980): standing(x-30,x+34,22,int(x),-.12)
    footing();soil(yy>=G[None,:],((150,48,'hands'),(420,46,'ribs'),(620,44,'jars'),(900,56,'dead'),(1140,46,'ribs')))
    F.m[(yy<G[None,:]-1)&(F.m==STONE)]=WALL
    debris((240,262,300,9),(340,364,300,8),(740,760,300,8),(1002,1024,300,9));ivy(F,14,60,80,None,LEAF,-.05)
    crows((330,210,0),(880,118,0),(1000,90,0),(640,252,0));D['shafts']=[[180,-20,360,-20,-120,330,.8],[620,-20,760,-20,-120,330,.7],[1060,-20,1200,-20,-120,330,.7]];D['ropes']=[[560,40,80,0],[1000,40,60,0]]
    lamp(300,130,330,.55);lamp(700,120,320,.5);lamp(1100,120,330,.55)
    near(('wheat',40,0,11,110),('chain',760,160,240),('wheat',1100,0,8,90),('wheat',1680,0,13,120));finish()
# ================================================================ what turns, and what lies beyond
def sails():
    k.begin('Harvest Road','fields',9);r=112;k.canvas(r*2+12,r*2+12)
    for n in 'H W xx yy'.split(): globals()[n]=getattr(k,n)
    P=Plate();c=r+5.5
    for j in range(4):
        a=j*np.pi/2+.2;v=np.array([np.cos(a),np.sin(a)]);n=np.array([-v[1],v[0]]);O=np.array([c,c]);at=lambda u,w:tuple(O+v*u+n*w);end=[r-2,r-2,r*.72,r-6][j];seg(P,[at(0,0),at(end,0)],2.8,1.7,WOOD,9,.02);seg(P,[at(26,17),at(end-3,17)],1.4,1.2,WOOD,8,.0)
        U=(xx-c)*v[0]+(yy-c)*v[1];Q=(xx-c)*n[0]+(yy-c)*n[1];cl=(U>28)&(U<end-4)&(Q>1)&(Q<16);tear=smooth(H,W,7,7,20+j)+smooth(H,W,3,3,30+j)*.3;P.put(cl&(tear<[.1,-.5,-.2,.35][j]),5+np.sin(Q*.9)*.8,CLOTH,-.02+.05*np.sin(U*.2))
        for u in range(28,int(end),11): seg(P,[at(u,0),at(u,17)],1.1,.9,WOOD,8,.03)
    q=np.hypot(xx-c,yy-c);P.put(q<8,14-q*.5,IRON,.0);P.put(q<3,14,IRON,.12);P.save('sails')
def cogs():
    for r in(56,34):
        k.begin('Harvest Road','fields',9);k.canvas(r*2+16,r*2+16)
        for n in 'H W xx yy'.split(): globals()[n]=getattr(k,n)
        P=Plate();c=r+7.5;q=np.hypot(xx-c,yy-c);a=np.arctan2(yy-c,xx-c);n=int(r*.44);P.put((q<r+6)&(q>r*.8)&(np.cos(a*n)>.25),7,WOOD,.05);P.put((q<r)&(q>r*.76),10+np.sin(a*8+q*.3)*.5,WOOD,-.02+.04*(np.floor(a/np.pi*4)%2));P.put((q>r*.86)&(q<r*.89),7,WOOD,-.12)
        for j in range(3): t=j*np.pi/3;d=abs((xx-c)*np.sin(t)-(yy-c)*np.cos(t));P.put((d<r*.07)&(q<r*.78),12+j,WOOD,.0)
        P.put(q<r*.2,16,IRON,-.02);P.put(q<r*.08,17,IRON,.12);P.save('cog_%d'%r)
def beyond():
    O=k.HERE+'/../art/'
    def sky(tones,seed,sun,clear):
        h,w=470,836;y=np.linspace(0,1,h)[:,None];x=np.linspace(0,1,w)[None,:];C=hexes(tones);n=len(C);v=smooth(h,w,70,9,seed)*.5+smooth(h,w,26,5,seed+1)*.34+smooth(h,w,10,2.6,seed+2)*.2+smooth(h,w,5,1.5,seed+3)*.08
        s=np.exp(-(((x-sun)/.36)**2+((y-.42)/.30)**2));disc=np.hypot((x-sun)*w,(y-.40)*h);bank=np.clip(v-clear,0,2);u=.12+y*.36+s*.30+bank*(.20 if clear>.3 else -.12);lit=np.clip(np.roll(v,5,0)-v,-.4,.4)*.5*(v>clear)
        t=np.clip((u+lit)*(n-1)+.5,0,n-1).astype(int);t=np.where((disc<27)&(v<clear+.5),n-2,t);t=np.where((disc<24)&(v<clear+.3),n-1,t);return C[mode(t,3,1)]
    save(O+'bg_fields_living',sky('26241f 34312a 454036 575042 6c6350 83785f 9b8e6f b3a582 cbbe98 e2d8b4',71,.30,.0));save(O+'bg_fields_dead',sky('3f7194 4f83a4 6496b2 7da9bd 99bcc6 b7cecb d3dccb e9e6c9 f7ecc4 fffadf',71,.30,.42))
    def land(name,seed,tones,ranks,w,big):
        h=355;Y,X=np.mgrid[0:h,0:w].astype(np.float32);r=np.random.default_rng(seed);C=[np.array([int(c[i:i+2],16) for i in(0,2,4)]) for c in tones.split()];out=np.zeros((h,w,4),np.uint8)
        def fill(m,c): out[m,:3]=C[c];out[m,3]=255
        for i,(base,amp,n) in enumerate(ranks):
            th=X/w*2*np.pi;top=base+amp*(np.sin(th*n+i*1.7)+.5*np.sin(th*(n+2)+i*4.));T=top[0]
            def house(x,s):
                y=T[int(x)%w]+3;fill((abs(X-x)<9*s)&(Y>y-8*s)&(Y<y+2),0);fill((X-x>4*s)&(X-x<9*s)&(Y>y-8*s)&(Y<y+2),1);rf=(Y>y-17*s)&(Y<y-7*s)&(abs(X-x)<(Y-y+18*s)*1.15);fill(rf,1);fill(rf&(X>x),2)
            def windmill(x,s):
                y=T[int(x)%w]+3;b=(abs(X-x)<(5+(Y-y+34*s)*.09)*s)&(Y>y-34*s)&(Y<y+2);fill(b,0);fill(b&(X>x+1.5*s),1);fill((abs(X-x)<(Y-y+43*s)*.8)&(Y>y-42*s)&(Y<y-33*s),1);cy=y-35*s;g=r.uniform(.1,1.4)
                for q in range(4):
                    a=g+q*np.pi/2;u=(X-x)*np.cos(a)+(Y-cy)*np.sin(a);v=-(X-x)*np.sin(a)+(Y-cy)*np.cos(a);L=26*s;fill((u>0)&(u<L)&(abs(v)<.8),0);fill((u>6*s)&(u<L)&(v>0)&(v<5.5*s)&(((u%(4*s))<1.1)|(abs(v-5*s)<.8)),0)
            for _ in range(int(w/230)): (windmill if r.random()<.45 else house)(r.uniform(40,w-40),r.uniform(.8,1.25)*(1.5 if big else .9)*(1+.25*i))
            for x in np.arange(0,w,23): 
                if r.random()<.35: fill((abs(X-x)<.8)&(Y>T[int(x)]-r.uniform(5,9))&(Y<T[int(x)]+2),0)
            m=Y>=top;fill(m,min(2,1+i%2));d=Y-top;fr=(d**.8+np.sin(X*.02+i)*2)%(5+d*.06);fill(m&(fr<1.3+d*.012),0);fill(m&(d<1.4),3)
            tuft=np.sin(X*2.3+i)*1.6+np.sin(X*.9)*1.2;fill((Y>=top-2-np.maximum(0,tuft))&(Y<top),2)
            if big:
                for x in np.arange(3,w,5.): t=T[int(x)]+r.uniform(-1,3);l=r.uniform(8,17);fill((abs(X-x-(t-Y)*.12)<.7)&(Y>t-l)&(Y<t+4),r.integers(0,3))
        Image.fromarray(out).save(O+name+'.png');Image.fromarray(np.dstack([np.full((h,w),128,np.uint8),np.full((h,w),128,np.uint8),np.full((h,w),255,np.uint8),out[...,3]])).save(O+name+'_n.png')
    from PIL import Image
    land('van_fields_far',11,'4f4a3a 6a6249 847a5a a89c74',((148,9,3),(176,11,2)),1100,False);land('van_fields_mid',23,'211b13 33291b 483a25 7a6642',((206,14,2),(246,12,3)),1300,True);print('fields beyond')
ALL=[harvest_road,broken_mill,fields_of_want,the_granary,the_empty_table,the_seed_vault,the_dry_canal,sails,cogs,beyond]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
