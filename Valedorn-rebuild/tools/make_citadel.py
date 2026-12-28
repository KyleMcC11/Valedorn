"""Scenery and furniture of the Crimson Citadel. python3 make_citadel.py <art folder>"""
from carve import *
RAMP['iron']=hexes('140d10 241619 3a2224 573432 7a4c40 a37053 cfa374');RAMP['steel']=hexes('100e12 1d1a1f 2e292d 463d3e 665650 8f7a68 c4ab87')
yy,xx=np.mgrid[0:360,0:1200].astype(np.float32)
def box(h,m,x0,y0,x1,y1,z,edge=2):
    x0,y0,x1,y1=map(int,(x0,y0,x1,y1));H,W=h.shape
    for x in range(x0,x1):
        X=x%W;e=min(edge,x-x0,x1-1-x);a=max(0,y0);b=min(H,y1);h[a:b,X]=np.maximum(h[a:b,X],z+e);m[a:b,X]=True
def disc(h,m,cx,cy,r,z,hole=0):
    H,W=h.shape;Y,X=np.mgrid[0:H,0:W];dx=abs(X-cx);dx=np.minimum(dx,W-dx);d=np.sqrt(dx**2+(Y-cy)**2);a=(d<r)&(d>=hole);h[a]=np.maximum(h[a],z+np.minimum(2.5,np.minimum(r-d,d-hole))[a]);m|=a
# ---- curtain wall and towers
h,m=blank(360,1200);g,tn=bricks(360,1200,13);top=205
a=yy>top;h[a]=(3-g*1.8)[a];m|=a
for x in range(0,1200,40): box(h,m,x,top-22,x+24,top+2,3)
box(h,m,0,top+16,1200,top+22,5)
for x,w,t in((150,92,60),(560,120,20),(930,84,84)):
    a=(abs(xx-x)<w/2)&(yy>t);r=np.sqrt(np.maximum(0,(w/2)**2-(xx-x)**2));h=np.where(a,r*.42+4-g*1.8,h);m|=a
    for k in range(-3,4): box(h,m,x+k*w/6-w/18,t-20,x+k*w/6+w/18,t+2,9+(3-abs(k))*2)
    ring(h,m,x,w/2+3,t+6,5);ring(h,m,x,w/2+1,t+30,2)
    for q,(ox,oy) in enumerate(((-w*.2,60),(w*.18,110),(-w*.05,170))): X=int(x+ox);Y=t+oy;h[Y:Y+22,X-2:X+3]=-6;h[Y+7:Y+10,X-5:X+6]=-6
carve('lay_rampart_mid',h,m,'iron',np.where(yy>top,tn,tn*.6)-.03)
# ---- the works: chimneys, wheels, pipes, crucibles
h,m=blank(360,1200)
def wheel(cx,cy,r,n):
    for i in range(n):
        t=i/n*2*np.pi;X,Y=cx+np.cos(t)*r,cy+np.sin(t)*r;disc(h,m,X,Y,r*.115,4)
    disc(h,m,cx,cy,r,5,r*.74);disc(h,m,cx,cy,r*.26,8,r*.09)
    for i in range(5): t=i/5*2*np.pi+.3;stroke(h,m,[(cx+np.cos(t)*q,cy+np.sin(t)*q) for q in np.arange(r*.2,r*.8,1)],r*.05,r*.05,dep=4)
for x,r in((90,30),(480,24),(860,34)): shaft(h,m,x,r,0,360);[ring(h,m,x,r,y,3) for y in(40,128,216,300)]
wheel(250,120,62,16);wheel(335,196,34,10);wheel(1010,150,78,20);wheel(690,70,40,12)
for y,x0,x1 in((58,90,480),(270,480,860),(38,860,1290)):
    for x in range(x0,x1): h[y-7:y+8,x%1200]=np.maximum(h[y-7:y+8,x%1200],np.sqrt(np.maximum(0,64-(np.arange(-7,8))**2)));m[y-7:y+8,x%1200]=True
    for x in range(x0+40,x1,70): box(h,m,x,y-10,x+7,y+11,9)
def chain(x,y0,y1,s=1.2):
    for y in range(y0,y1): shaft(h,m,x,max(1,int(3*s) if (y//int(5*s))%2 else 1),y,y+1)
for x,l in((620,170),(1130,120)):
    chain(x,0,l)
    for y in range(l,l+56): w=34-((y-l)/56)**2*15;shaft(h,m,x,w,y,y+1)
    ring(h,m,x,34,l+4,4);ring(h,m,x,31,l+26,2)
for x in(180,560,780): chain(x,0,60+x%90)
box(h,m,0,336,1200,360,5);[box(h,m,x,328,x+10,360,7) for x in range(0,1200,75)]
carve('lay_foundry_mid',h,m,'steel',.02)
arcade('lay_keep_mid','iron',300,1.02,cap=172,mods=4,trace=(1,3))
# ---- in front: pikes and torn banners
h,m=blank(360,1400);xq,yq=np.meshgrid(np.arange(1400),np.arange(360))
for x,l,t in((60,92,.1),(84,120,-.12),(112,80,.2),(690,110,-.1),(716,84,.14),(1240,100,.06),(1262,128,-.09)):
    p=[(x+np.sin(t)*i,366-i) for i in range(l)];stroke(h,m,p,2.2,2.2);X,Y=p[-1];stroke(h,m,[(X+np.sin(t)*i,Y-i) for i in range(16)],4,.6)
for x,w,l in((330,46,96),(980,60,120)):
    e=l+12*np.sin(xq*.6)+8*np.sin(xq*1.7);a=(abs(xq-x)<w/2)&(yq<e);h=np.where(a,4+3*np.sin((xq-x)*.4),h);m|=a
chain(520,0,120,1.4);carve('fore_pikes',h,m,'front',.1)
# ---- furniture
def item(name,W,H,ramp,draw,tone=.05):
    global h,m;h,m=blank(H,W);draw(W,H);carve(name,h,m,ramp,tone);a=np.array(Image.open(f'{OUT}/{name}.png'));b=np.array(Image.open(f'{OUT}/{name}_n.png'));k=a[...,3]>0;e=(cv2.dilate(k.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0)&~k;a[e]=(13,8,12,255);b[e]=(128,128,255,255);Image.fromarray(a).save(f'{OUT}/{name}.png');Image.fromarray(b).save(f'{OUT}/{name}_n.png')
def brazier(W,H):
    for y in range(4,16): shaft(h,m,W/2,14-(y-4)*.75,y,y+1)
    ring(h,m,W/2,14,5,2);shaft(h,m,W/2,2.4,16,H-2);[stroke(h,m,[(W/2+s*i*.9,H-13+i) for i in range(12)],1.6,1.4) for s in(-1,1)]
item('brazier',36,42,'steel',brazier)
def beacon(W,H):
    for y in range(6,30): shaft(h,m,W/2,40-((y-6)/24)**2*18,y,y+1)
    ring(h,m,W/2,40,9,4);ring(h,m,W/2,34,20,2);box(h,m,W/2-13,30,W/2+13,H-12,6);box(h,m,W/2-24,H-13,W/2+24,H-1,8)
    for x in range(int(W/2-36),int(W/2+37),12): stroke(h,m,[(x,8-i) for i in range(8)],2,1)
item('beacon',92,76,'steel',beacon)
def anvil(W,H):
    box(h,m,8,3,W-4,12,6);stroke(h,m,[(9-i*.6,7) for i in range(10)],4,1);box(h,m,W/2-7,12,W/2+7,20,4);box(h,m,W/2-13,20,W/2+13,H-1,6)
item('anvil',44,28,'steel',anvil)
def rack(W,H):
    box(h,m,3,10,W-3,14,5);box(h,m,3,34,W-3,38,5);box(h,m,4,8,8,H-1,6);box(h,m,W-8,8,W-4,H-1,6)
    for x in(16,26,36,46): shaft(h,m,x,1.6,4,H-3);stroke(h,m,[(x,7-i*.5) for i in range(12)],3.4,.6)
item('rack',62,50,'iron',rack)
def ballista(W,H):
    stroke(h,m,[(14+i,30-i*.18) for i in range(66)],3.6,3);stroke(h,m,[(66+np.sin(i/30*3.1)*9,4+i*1.25) for i in range(31)],2.6,2);stroke(h,m,[(6+i,23-i*.18) for i in range(84)],1.2,1.2)
    [stroke(h,m,[(40+s*i*.7,30+i) for i in range(22)],2.6,2.4) for s in(-1,1)];disc(h,m,26,45,8,4,3);disc(h,m,56,45,8,4,3)
item('ballista',96,54,'iron',ballista)
def ringer(W,H): disc(h,m,W/2,H/2+2,8,6,4);box(h,m,W/2-3,0,W/2+3,7,6)
item('anchor',24,24,'steel',ringer,.25)
def grate(W,H): box(h,m,0,0,W,3,6);box(h,m,0,H-3,W,H,6);[box(h,m,x,0,x+3,H,5) for x in range(1,W,6)]
item('vent',40,10,'steel',grate)
def bars(W,H): [box(h,m,x,0,x+5,H,6) for x in(3,12)];box(h,m,0,4,W,8,8);box(h,m,0,14,W,18,8)
item('grille',20,20,'steel',bars)
# ---- war's banner
W,H=54,150;q,p=np.meshgrid(np.arange(W),np.arange(H));fold=np.sin((q-W/2)*.42);end=128-abs(q-W/2)*.55+4*np.sin(q*1.3);a=(p>5)&(p<end)&(abs(q-W/2)<23);C=hexes('2a0a12 4a121c 74202a 9c3034 d9a95c');t=np.where(fold>.5,3,np.where(fold>-.5,2,1));t=np.where(abs(abs(q-W/2)-19)<1,4,t)
sw=((abs(q-W/2)<2)&(p>38)&(p<92))|((abs(p-50)<2)&(abs(q-W/2)<9))|((abs(q-W/2)<3)&(p>34)&(p<39));t=np.where(sw,4,t);a|=(abs(p-4)<3);t=np.where(abs(p-4)<3,0,t)
Image.fromarray(np.dstack([C[t],a*255]).astype(np.uint8)).save(f'{OUT}/warbanner.png');Image.fromarray(np.dstack([np.full((H,W),128),np.full((H,W),128),np.full((H,W),255),a*255]).astype(np.uint8)).save(f'{OUT}/warbanner_n.png')
