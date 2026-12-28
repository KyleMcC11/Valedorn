"""Arcades, vaults, trees, spires and foreground shapes. python3 make_layers.py <art folder>"""
from carve import *
# ---- architecture
arcade('lay_chapel_mid','chapel',300,1,trace=(2,),broken=(1,),cap=176)
arcade('lay_chapel_far','chapel',168,.55,mods=5,cap=150,trace=(0,2,4),broken=(3,))
arcade('lay_sanctuary_mid','sanctuary',280,1.05,'round',cap=168,broken=(2,))
arcade('lay_sanctuary_far','sanctuary',150,.55,'round',mods=5,cap=150)
arcade('lay_cathedral_mid','cathedral',320,1,cap=190,trace=(0,2))
arcade('lay_cathedral_far','cathedral',150,.5,mods=6,cap=140,trace=(0,1,3,4))
arcade('lay_ward_mid','roots',290,.95,cap=180,broken=(3,),trace=(1,))
arcade('lay_nave_mid','chapel',470,1.05,cap=196,mods=3,broken=(0,))
arcade('lay_ruin_mid','chapel',250,.95,cap=150,mods=5,broken=(0,1,2,3,4),stumps=True)
# ---- woodland
def wood(name,trees,W,crowns,n,sx,tone):
    h,m=blank(360,W);L=np.zeros((360,W),int)
    for x,r,a in trees:
        limb(h,m,x,372,-1.57+a,r,150,3,.03,.66,0)
        if r>12:
            for s in(-1,1): limb(h,m,x+s*r*.5,338,np.pi/2-s*1.15,r*.45,46,1,.05,.3)
    h=bark(h,m,1.1)
    for x,y,k in crowns: leaves(h,m,L,x,y,int(n*k),sx*k**.5,sx*.42*k**.5)
    carve(name,h,m,'roots',tone,leaf=L)
wood('lay_roots_mid',((130,19,.06),(560,25,-.05),(900,16,.1)),1100,((60,60,1),(150,26,1.3),(230,72,.8),(330,30,.6),(470,54,1.1),(560,20,1.6),(660,64,1.1),(760,34,.6),(850,70,.9),(930,28,1.3),(1030,60,.9)),420,44,.02)
wood('lay_roots_far',((60,8,.05),(200,6,-.08),(330,10,.04),(510,7,.1),(650,9,-.04),(800,6,.06)),900,tuple((x,int(R.integers(20,90)),R.uniform(.5,1.2)) for x in range(20,900,58)),260,34,.05)
# ---- a skyline of spires on broken ground
h,m=blank(300,1200);yy,xx=np.mgrid[0:300,0:1200];ground=238+14*np.sin(xx/1200*2*np.pi*3)+9*np.sin(xx/1200*2*np.pi*7+1)+np.convolve(R.normal(size=1212),np.ones(13)/13*3,'valid')[None,:]*3
m|=yy>ground;h=np.where(m,4+noise(300,1200,4)*1.6,h)
for x,w,H in((90,26,150),(128,14,98),(60,12,84),(360,18,120),(385,10,70),(610,34,196),(650,18,140),(572,16,122),(690,12,84),(930,22,138),(962,12,92),(1120,16,104)):
    top=250-H;a=(abs(xx-x)<w/2)&(yy>top)&(yy<262);g,_=bricks(300,1200,6);h=np.where(a,np.sqrt(np.maximum(0,(w/2)**2-(xx-x)**2))*.6+2-g*.6,h);m|=a
    cone=(yy<=top)&(yy>top-w*1.9)&(abs(xx-x)<(yy-(top-w*1.9))/3.8+.6);h=np.where(cone,3+(x-xx)*.25,h);m|=cone
    m[int(top-w*1.9)-7:int(top-w*1.9)+1,x]=True;m[int(top-w*1.9)-5,x-2:x+3]=True
    for yk in range(int(top)+9,246,20): h[yk:yk+8,x-1:x+2]=-5
carve('lay_spires',h,m,'cathedral',.0)
# ---- shapes that pass in front of the player
def chain(h,m,x,y0,y1,s=1):
    for y in range(y0,y1):
        k=(y//int(5*s))%2;w=int(3*s) if k else int(1*s);shaft(h,m,x,max(1,w),y,y+1)
h,m=blank(360,1400)      # columns and chains
def bigcol(x,s): 
    pier(h,m,x,s,0,360,64)
bigcol(180,1.6)
for x,l in((520,84),(548,52),(735,60),(1240,60),(1262,96)): chain(h,m,x,0,l,1.4)
yy,xx=np.mgrid[0:360,0:1400]
for x,y in((520,84),(1262,96)):   # censers
    a=((xx-x)/13.)**2+((yy-y-14)/15.)**2<1;h=np.where(a,9,h);m|=a;b=(abs(xx-x)<17)&(abs(yy-y-14)<2);m|=b;h=np.where(b,12,h)
a=(abs(xx-735)<20)&(yy>60)&(yy<114)&((xx-735)%8<2)|((abs(xx-735)<21)&((abs(yy-60)<3)|(abs(yy-114)<3)));m|=a;h=np.where(a,6,h)  # a cage
carve('fore_stone',h,m,'front',.1)
h,m=blank(360,1400);L=np.zeros((360,1400),int)      # branches above, thicket below
for x,a,r in((-10,.35,11),(330,.9,7),(700,2.7,10),(760,.5,7),(1150,2.4,9),(1390,2.9,8)): limb(h,m,x,-8,a,r,150,3,.05,.35,0)
for x in range(0,1400,7):
    l=int(R.integers(8,34) if R.random()>.25 else R.integers(30,56));limb(h,m,x,364,-1.57+R.normal()*.25,1.6,l,0,.03,.3)
for x in range(20,1400,170): limb(h,m,x,362,-1.1 if (x//170)%2 else -2.0,5,70,2,.09,.3)
carve('fore_wild',h,m,'front',.1)
h,m=blank(360,1400)      # an iron fence and rubble along the bottom
for x in range(0,1400,14):
    if (x//14)%23 in(5,6,14): continue
    t=316+(x*7%5);shaft(h,m,x,1.5,t,360);ring(h,m,x,2.6,t+3,2);m[t-6:t,x%1400]=True
for y in(328,346): m[y:y+3,:]|=(np.arange(1400)//14%23!=5)[None,:];h[y:y+3]=np.maximum(h[y:y+3],3)
for x,l in((90,120),(620,70),(655,150),(1100,100)): chain(h,m,x,0,l,1.4)
carve('fore_iron',h,m,'front',.1)
h,m=blank(360,1400)      # hanging roots
for x in range(10,1400,34):
    if R.random()>.3: limb(h,m,x,-6,1.57+R.normal()*.2,R.uniform(1.5,6),R.integers(30,130),1,.06,.2,0)
for x in range(0,1400,120): limb(h,m,x,366,-1.57+R.normal()*.4,4,R.integers(20,60),2,.08,.3)
carve('fore_roots',h,m,'front',.1)

# ---- a balustrade that stands behind the walk
h,m=blank(44,480);m[0:9]=True;m[36:44]=True;h[0:9]=6;h[1:3]=9;h[36:44]=6;h[37:39]=9;h[7:9]=2
for x in range(10,480,20):
    if x in(150,170,390): continue
    for y in range(9,36): r=[3,3,4,5,6,7,7,6,5,4,3,2.5,2.5,3,4][min(14,int((y-9)/27*15))];shaft(h,m,x,r,y,y+1,2)
for x in(80,320):
    m[0:44,x-9:x+10]=True;h[0:44,x-9:x+10]=np.maximum(h[0:44,x-9:x+10],9);h[4:40,x-6:x+7]=7
m[0:36,144:177]=False;m[0:30,384:397]=False
for nm,rp in(('chapel','chapel'),('cathedral','cathedral'),('sanctuary','sanctuary')): carve('rail_'+nm,h.copy(),m.copy(),rp)
