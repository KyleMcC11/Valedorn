"""What lies under the floors. Every region buries something different, and no room shows the same thing twice running.
scene(k, x, half, top, foot, inside) paints into the plate k.F, only where `inside` allows."""
import numpy as np
import paintkit as k
WALL,TRIM,STONE,DARK,RED,BLUE,GOLD,WOOD,LEAF,IRON,BONE,CLOTH=range(12)
P=None;r=None
def seg(p,a,b,m,z=4.,t=-.10): k.seg(P,p,a,b,m,z,t)
def ball(x,y,a,b,m,z=3.,t=-.10,dep=6.): q=np.hypot((k.xx-x)/a,(k.yy-y)/b);P.put(q<1,z+dep*np.sqrt(np.maximum(0,1-q*q)),m,t)
def slab(x0,x1,y,h=4,m=DARK,t=.16): P.put(k.box(x0,y,x1,y+h),7,m,t);P.put(k.box(x0,y,x1,y+1),8,m,t+.14)
def spots(x,half,step,edge=8): n=max(1,int((2*half-2*edge)//step));return [x+(j-(n-1)/2)*step for j in range(n)]
def shelves(top,foot,gap):
    """where each shelf lies, from the lowest up"""
    out=[];y=foot-3
    while y-gap>top-6 or not out: out.append(y);y-=gap+int(r.integers(0,5))
    return out
# ---- the parish: its own dead, put away with care
def graves(x,half,top,foot):
    for j,y in enumerate(shelves(top,foot,25)):
        slab(x-half,x+half,y)
        if j==1 and r.random()<.6: ball(x+r.uniform(-.4,.4)*half,y-2,5,2.4,CLOTH,4,-.14);continue      # one place still kept free
        s=1 if (j+int(x))%2 else -1;u=((k.xx-x)*s+half*.8)/(half*1.6);h=np.interp(u,[0,.04,.13,.2,.4,.62,.92,.96,1],[0,8,9,6,10,8,6,9,0]);z=(u>0)&(u<1)&(k.yy>y-h)&(k.yy<y)
        P.put(z,5+h*.45+np.sin(k.xx*.55+k.yy*.35)*1.1,BONE,-.20)
        for q in(.3,.5,.7): a=x+s*half*(1.6*q-.8);P.put(z&(abs(k.xx-a)<1.3),12,CLOTH,-.12)
def coffins(x,half,top,foot):
    y=foot;n=0;w=min(34,half*.9)
    while y-17>top-4 and n<4:
        for a in spots(x+(8 if n%2 else 0),half,w*2+7,2):
            tilt=r.uniform(-.05,.05);Y=k.yy-y+(k.xx-a)*tilt;d=abs(k.xx-a)<w-np.clip(-Y-9,0,9)*.6;P.put(d&(Y>-16)&(Y<0),6+np.clip(-Y,0,9)*.4+np.sin(Y*1.5)*.7,WOOD,-.12);P.put(d&(abs(Y+10)<1),2,WOOD,-.24)
            P.put((abs(k.xx-a)<1.2)&(Y>-9)&(Y<-1.5),12,IRON,.02);P.put((abs(k.xx-a)<3.6)&(abs(Y+6.5)<1),12,IRON,.02)
        y-=18;n+=1
def skulls(x,half,top,foot):
    """few enough to have faces, laid over crossed thigh bones"""
    for y in shelves(top,foot,29):
        slab(x-half,x+half,y,3)
        for a in spots(x,half,19): seg([(a-8,y-1),(a+7,y-6)],1.5,1.5,BONE,4,-.20);seg([(a+8,y-1),(a-7,y-6)],1.5,1.5,BONE,5,-.18)
        for a in spots(x,half,19):
            if r.random()<.8: k.skull(P,a+r.uniform(-2,2),y-12+r.uniform(-.5,1),r.uniform(5.6,6.6),-.07+r.uniform(-.05,.04))
def rooted(x,half,top,foot):
    for a in spots(x,half,15,4): k.roots(P,a,top-14,1,(foot-top)*r.uniform(.6,1.25)+14,WOOD,r.uniform(1.6,3.),1.,-.08,None,.5)
    b=x+r.uniform(-.3,.3)*half;ball(b,foot-4,15,9,DARK,3,.16,4);k.skull(P,b,foot-13,6.2,-.05);seg([(b+4,foot-30),(b+9,foot-22),(b+8,foot-13),(b+12,foot-3)],1.7,1.,WOOD,13,-.05);seg([(b-3,foot-19),(b-9,foot-16),(b-12,foot-4)],1.2,.8,WOOD,9,-.05)
def kneel(x,half,top,foot):
    h=min(44,foot-top+8);s=1
    for j,a in enumerate(spots(x,half,h*.62)): k.mourner(P,a,foot,h*(.9+.1*np.sin(j*2.4)),DARK,.17,4);seg([(a+h*.2,foot-2),(a+h*.2,foot-7)],1.4,1.1,BONE,8,.02)
# ---- the citadel: what is left of an army
def blades(x,half,top,foot):
    l=min(54,foot-top+4);e=abs(k.xx-x)/half;h=(5+4*np.sin(k.xx*.13+x))*(1-e*e);P.put((k.yy>foot-h)&(e<1),5+np.sin(k.xx*.7)*.8,DARK,.10)
    for a in spots(x,half,13):
        L=l*r.uniform(.7,1.);g=r.uniform(-.16,.16);f=lambda q,o=0:(a+g*L*q+o,foot-4-L*q-o*g);seg([f(0),f(.66)],1.7,1.7,IRON,6,-.10);seg([f(.66,-5.),f(.66,5.)],1.5,1.5,IRON,8,-.02);seg([f(.66),f(.9)],1.3,1.3,WOOD,7,-.08);ball(*f(.94),2.4,2.4,GOLD,7,-.12)
        if r.random()<.35: seg([f(.62),f(.5,3),f(.34,1),f(.22,5)],2.,1.,RED,9,-.10)
def helms(x,half,top,foot):
    rows=max(1,min(4,int((foot-top+6)//15)))
    for j in range(rows):
        for a in spots(x,half-j*9,17,4):
            a+=r.uniform(-2,2);y=foot-8-j*14+r.uniform(-1,1);g=r.uniform(-.3,.3);u=(k.xx-a)*np.cos(g)+(k.yy-y)*np.sin(g);v=-(k.xx-a)*np.sin(g)+(k.yy-y)*np.cos(g);b=(abs(u)<7.4-np.clip(-v-2,0,9)*.75)&(v>-10)&(v<8);P.put(b,5+np.sqrt(np.maximum(0,58-u*u))*.8,IRON,-.14)
            P.put(b&(abs(v+1)<1.2)&(abs(u)<6),1,DARK,-.12);P.put(b&(abs(u)<.9)&(v>-9),13,IRON,.0);P.put(b&(v>2)&(v<6)&(abs(abs(u)-3)<.7),2,DARK,-.1)
def irons(x,half,top,foot):
    """a wall for those who would not march"""
    for j,a in enumerate(spots(x,half,24)):
        l=(foot-top)*(.34+.22*(j*7%3));k.chain(P,a,top-16,top+l,3.6,IRON);y=top+l+4;q=np.hypot((k.xx-a)/6.,(k.yy-y)/5.);P.put((q<1)&(q>.55),8,IRON,.0)
        if j%2: [seg([(a+e*1.4,y),(a+e*2.2,y+7),(a+e*2.6,y+11)],1.1,.6,BONE,9,-.08) for e in(-1,0,1)];seg([(a,y-9),(a,y+3)],1.6,1.6,BONE,9,-.12)
    for a in spots(x,half,31): seg([(a-9,foot-3),(a+6,foot-6)],1.5,1.3,BONE,5,-.16)
def shields(x,half,top,foot):
    h=min(21,(foot-top)*.5+4);ys=[foot-h-3] if foot-top<62 else [foot-h-3,foot-3*h-5]
    for j,y in enumerate(ys):
        for a in spots(x+(9 if j else 0),half,h*1.75,4):
            g=r.uniform(-.12,.12);u=(k.xx-a)+(k.yy-y)*g;v=(k.yy-y)/h;b=(abs(u)<h*.68*np.sqrt(np.clip(1-np.clip(v,0,1)**2.2,0,1)))&(v>-.82)&(v<1);red=r.random()<.55;P.put(b,6+5*np.sqrt(np.clip(1-(u/h)**2,0,1)),RED if red else IRON,-.12);z=b&((abs(u)<1.6)|(abs(v+.25)*h<1.6));P.put(z,14,GOLD if red else IRON,-.04)
            P.put(b&(abs(u)>h*.68*np.sqrt(np.clip(1-np.clip(v,0,1)**2.2,0,1))-1.8),13,IRON,-.05)
def wheels(x,half,top,foot):
    for a,R,s in((x-half*.45,min(half*.6,(foot-top)*.62+8),0),(x+half*.42,min(half*.42,(foot-top)*.45+6),1)):
        y=foot-R*.45 if s==0 else top+R*.7;q=np.hypot(k.xx-a,k.yy-y);an=np.arctan2(k.yy-y,k.xx-a);n=int(R*.42);tooth=np.sin(an*n)>0;P.put((q<R+3*tooth)&(q>R*.74),7,IRON,-.13);P.put((q<R*.8)&(np.abs(np.sin(an*2+s))*q<2.4),6,IRON,-.15);P.put(q<R*.2,10,IRON,-.05)
# ---- the fields: a harvest that never came up again
def jars(x,half,top,foot):
    for j,y in enumerate(shelves(top,foot,27)):
        slab(x-half,x+half,y,3,WOOD,-.10)
        for a in spots(x,half,17):
            w=r.uniform(5.4,7.6);h=r.uniform(8,10.5);broke=r.random()<.25;q=np.hypot((k.xx-a)/w,(k.yy-y+h)/h);z=(q<1)&(k.yy<y)&((k.yy>y-h*.9+np.sin(k.xx*1.3)*2) if broke else True);P.put(z,4+7*np.sqrt(np.maximum(0,1-q*q)),STONE,-.12)
            if not broke: P.put((abs(k.xx-a)<w*.55)&(abs(k.yy-y+2*h)<1.8),11,STONE,-.02);P.put((q<1)&(abs(k.yy-y+h*1.1)<1.2),12,WOOD,-.10)
def sheaves(x,half,top,foot):
    h=min(50,foot-top+2)
    for a in spots(x,half,24):
        g=r.uniform(-.12,.12)
        for j in range(11): o=(j-5)/5.;H=h*r.uniform(.8,1.);p=[(a+o*8,foot),(a+o*2.2+g*H*.45,foot-H*.45),(a+o*11+g*H,foot-H)];seg(p,1.1,1.,LEAF,6,-.16+.05*(j%3));ball(p[2][0],p[2][1],1.8,4,LEAF,8,-.06,2)
        seg([(a-4+g*h*.45,foot-h*.45),(a+4+g*h*.45,foot-h*.45)],1.8,1.8,WOOD,10,-.08)
def sacks(x,half,top,foot):
    """filled with sand, so that nobody would know"""
    y=foot;j=0
    while y-15>top-4 and j<4:
        for a in spots(x+(8 if j%2 else 0),half-j*8,25,4): ball(a,y-8,13,9,CLOTH if False else BONE,4,-.24,6);P.put((np.hypot((k.xx-a)/13,(k.yy-y+8)/9)<1)&(np.sin((k.xx-a)*.5+k.yy*.25)>.86),6,BONE,-.30);ball(a+10,y-13,3,3,WOOD,9,-.10,2)
        y-=14;j+=1
    seg([(x+half*.2,foot-10),(x+half*.24,foot-3)],1.4,2.6,GOLD,11,-.14);e=abs(k.xx-x-half*.24);P.put((k.yy>foot-6+e*.5)&(e<12),11,GOLD,-.16)
def bins(x,half,top,foot):
    """drawers of seed, every one of them pulled out and empty"""
    for j,y in enumerate(shelves(top,foot,17)):
        for i,a in enumerate(spots(x,half,23,2)):
            o=r.random();b=k.box(a-10,y-13,a+10,y);P.put(b,5,WOOD,-.18)
            if o<.4: P.put(k.box(a-8,y-11,a+8,y-2),0,DARK,-.12)
            elif o<.75: P.put(k.box(a-8,y-12,a+8,y-8),1,DARK,-.14);P.put(k.box(a-9,y-8,a+9,y+1),12,WOOD,-.05);ball(a,y-4,1.6,1.6,IRON,13,.02,2)
            else: P.put(k.box(a-8,y-11,a+8,y-2),7,WOOD,-.12);ball(a,y-6,1.6,1.6,IRON,8,.0,2)
# ---- the cathedral: prayers that were never answered
def bells(x,half,top,foot):
    """their tongues were taken out first"""
    for j,a in enumerate(spots(x,half,29,3)):
        h=min(34,(foot-top)*.8)*(1,.72,.88)[j%3];v=(foot-k.yy)/h;w=h*(.27+.24*np.clip(1-v,0,1)**2.2);b=(v>0)&(v<1)&(abs(k.xx-a)<w*np.sqrt(np.clip((1-v)*5,0,1)));P.put(b,5+np.sqrt(np.maximum(0,w*w-(k.xx-a)**2))*.7,GOLD,-.24);P.put(b&((abs(v-.16)<.03)|(abs(v-.7)<.03)),16,GOLD,-.14);ball(a,foot-h-2,3,3,GOLD,6,-.16,2)
def books(x,half,top,foot):
    for y in shelves(top,foot,23):
        slab(x-half,x+half,y,3,WOOD,-.10);a=x-half+5
        while a<x+half-6:
            w=r.uniform(3.4,6.);h=r.uniform(12,17)
            if r.random()<.14: a+=r.uniform(5,12);continue
            g=r.uniform(.18,.3) if r.random()<.14 else 0.;u=k.xx-a-(y-k.yy)*g;b=(u>=0)&(u<w)&(k.yy<y)&(k.yy>y-h);m=(CLOTH,BLUE,WOOD,WOOD,BONE)[int(r.integers(5))];P.put(b,8-abs(u-w/2)*.8,m,-.13);P.put(b&((abs(k.yy-y+h*.75)<.8)|(abs(k.yy-y+h*.25)<.8)),10,GOLD,-.14);a+=w+.8+g*10
def hands(x,half,top,foot):
    for a in spots(x,half,16,5):
        l=min(46,foot-top)*r.uniform(.55,.95);g=r.uniform(-.12,.12);w=(a+g*l,foot-l);seg([(a,foot+2),w],3.2,1.9,BONE,5,-.18);ball(w[0],w[1]-2,3.2,4,BONE,6,-.13,3)
        for e in(-2,-1,0,1): seg([(w[0]+e*1.4,w[1]-4),(w[0]+e*2.4+g*6,w[1]-10-(2-abs(e+.5)))],.95,.6,BONE,8,-.08)
        seg([(w[0]+2.4,w[1]),(w[0]+6,w[1]-4)],1.,.7,BONE,8,-.10)
def tapers(x,half,top,foot):
    for a in spots(x,half,9,5):
        h=min(38,foot-top)*r.uniform(.25,.95);P.put((abs(k.xx-a)<2.2)&(k.yy<foot)&(k.yy>foot-h),6+np.sin(k.yy*.3),BONE,-.15);ball(a,foot-1,4.6,3.4,BONE,6,-.16,3);seg([(a+1.6,foot-h),(a+2.2,foot-h+r.uniform(4,10))],1.2,.9,BONE,9,-.08);seg([(a,foot-h),(a+.6,foot-h-3)],.6,.5,DARK,6,-.1)
# ---- the Cradle: what she kept
def cots(x,half,top,foot):
    for j,y in enumerate(shelves(top,foot,31)):
        slab(x-half,x+half,y,3)
        for a in spots(x,half,36,2):
            if r.random()<.2: continue
            a+=r.uniform(-2,2)
            z=(abs(k.xx-a)<14+(y-k.yy)*.12)&(k.yy>y-14)&(k.yy<y-3);P.put(z,4,WOOD,-.24);P.put(z&(((k.xx-a)%5)<1.8),9,WOOD,-.04)
            for h in(14,4): P.put((abs(k.xx-a)<15.5)&(abs(k.yy-y+h)<1.4),11,WOOD,.0)
            seg([(a-13,y-6),(a-7,y-1),(a,y),(a+7,y-1),(a+13,y-6)],1.4,1.4,WOOD,10,-.05);P.put((abs(k.xx-a-14)<3)&(k.yy>y-23)&(k.yy<y-4),9,WOOD,-.08)
            if r.random()<.4: seg([(a-8,y-14),(a-2,y-12),(a+5,y-14),(a+9,y-9)],2.6,1.8,CLOTH,12,-.12)
def spools(x,half,top,foot):
    pts=[]
    for j,y in enumerate(shelves(top,foot,22)):
        slab(x-half,x+half,y,3)
        for a in spots(x,half,18):
            if r.random()<.22: continue
            a+=r.uniform(-1.5,1.5);f=r.random();z=(abs(k.xx-a)<5)&(k.yy<y-2)&(k.yy>y-14);P.put(z,5+np.sqrt(np.maximum(0,25-(k.xx-a)**2))*.8+np.sin(k.yy*2.1)*.7,RED if f<.62 else BONE,-.12 if f<.62 else -.2)
            for h in(1.4,15): P.put((abs(k.xx-a)<7)&(abs(k.yy-y+h)<1.5),11,WOOD,-.02)
            if f<.3: seg([(a+4,y-8),(a+9,y-2),(a+8,y+10),(a+12,y+20)],.7,.6,RED,12,.02)
def dolls(x,half,top,foot):
    for j,a in enumerate(spots(x,half,21)):
        y=top+(foot-top)*(.18,.42,.26)[j%3];seg([(a,top-20),(a,y)],.7,.7,RED,5,.02);ball(a,y+4,4,4.4,CLOTH if j%2 else BONE,7,-.12,4);seg([(a,y+8),(a,y+18)],3.,4.2,CLOTH if j%2 else BONE,5,-.16)
        for e in(-1,1): seg([(a,y+10),(a+e*7,y+14)],1.5,1.1,BONE,8,-.14);seg([(a+e*2,y+19),(a+e*3,y+26)],1.5,1.2,BONE,6,-.16);P.put(np.hypot(k.xx-a-e*1.6,k.yy-y-4)<.8,2,DARK,-.1)
    for a in spots(x,half,33): ball(a,foot-4,6,5,BONE,3,-.22,4)
def shoes(x,half,top,foot):
    """one pair for every name"""
    for y in shelves(top,foot,19):
        slab(x-half,x+half,y,3)
        for a in spots(x,half,19):
            if r.random()<.12: continue
            m=(WOOD,CLOTH,WOOD,BONE)[int(r.integers(4))]
            for e in(0,5): seg([(a-4+e,y-3),(a+2+e,y-2)],2.6,2.2,m,5+e*.4,-.12);seg([(a-4+e,y-4),(a-4+e,y-8)],2.3,1.9,m,5+e*.4,-.10)
WHERE={'dusk':(graves,rooted,skulls,kneel),'crypt':(skulls,graves,coffins,rooted),'ward':(coffins,graves,rooted),'roots':(rooted,graves),'forge':(blades,irons),'tower':(graves,kneel,skulls),
 'rampart':(blades,skulls,shields,helms),'keep':(shields,irons,helms,blades),'foundry':(wheels,helms,irons,blades),'fields':(jars,sheaves,sacks,bins),
 'silence':(bells,hands,books,tapers,graves),'cradle':(cots,spools,dolls,shoes)}
def hang(x,half,top,l):
    """a tall place is not left bare above what stands in it"""
    for j,a in enumerate(spots(x,half,27,6)):
        q=l*r.uniform(.35,.95)
        if k.MOOD in('rampart','keep','foundry','silence'): k.chain(P,a,top-20,top+q,3.2,IRON)
        elif k.MOOD=='cradle': seg([(a,top-20),(a+2,top+q)],.7,.6,RED,5,.0)
        else: k.roots(P,a,top-14,1,q+20,WOOD,r.uniform(1.4,2.4),1.,-.10,None,.4)
def scene(n,x,half,top,foot,inside):
    """n: how many this room has shown already"""
    global P,r
    P=k.Plate();r=np.random.default_rng(k.SEED*7+int(x)+int(foot)*3);w=WHERE[k.MOOD];f=w[(n+k.SEED)%len(w)]
    if foot-top>84 and f in(kneel,blades,helms,wheels,sheaves,sacks,bells,hands,tapers): hang(x,half,top,foot-top-62)
    f(x,half,top,foot);z=inside&(P.m>=0);k.F.put(z,P.h,0,P.t-.04);k.F.m[z]=P.m[z]
