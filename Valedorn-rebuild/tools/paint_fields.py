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
ALL=[harvest_road,sails,beyond]
if __name__=='__main__':
    for f in ALL:
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
