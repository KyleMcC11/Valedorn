"""Skies and the farthest scenery, painted in a handful of flat tones. python3 make_far.py <v0.9.1 folder> <art folder>"""
import sys,numpy as np,cv2
from PIL import Image
from flat import *
S,O=sys.argv[1],sys.argv[2]+'/'
def load(f): return np.array(Image.open(f'{S}/{f}').convert('RGB')).astype(np.float32)
nave,crypt,lands=load('nave.png'),load('crypt.png'),load('lands.png')
quad=lambda a,i:a[(i//2)*471:(i//2)*471+470,(i%2)*836:(i%2)*836+836]
land=lambda i:cv2.resize(lands[(i//3)*418+3:(i//3)*418+415,(i%3)*418+3:(i%3)*418+415],(836,836),interpolation=cv2.INTER_CUBIC)[240:710]
def poster(a,tones,smooth=1.,accent=None,gamma=1.,k=5):
    """a painting reduced to flat shapes in one family of colour"""
    q=a.astype(np.uint8)
    q=cv2.pyrMeanShiftFiltering(q,max(2,int(9*smooth)),max(6,int(20*smooth)),maxLevel=1)
    for _ in range(2 if smooth>.8 else 1): q=cv2.bilateralFilter(q,7,30,5)
    L=q.astype(np.float32)@np.array([.35,.5,.15],np.float32);lo,hi=np.percentile(L,[3,98]);u=np.clip((L-lo)/(hi-lo),0,1)**gamma
    R=hexes(tones);t=mode((u*(len(R)-1)+.5).astype(int),k,1);t=mode(t,3,1);rgb=R[t]
    if accent:   # one strong colour may survive, such as the red of a window
        f=q.astype(np.float32);red=(f[...,0]-np.maximum(f[...,1],f[...,2]))>accent[1];red=cv2.morphologyEx(red.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
        A=hexes(accent[0]);k=mode((np.clip(u*1.5,0,1)*(len(A)-1)+.5).astype(int),3,2);rgb=np.where(red[...,None],A[k],rgb)
    return rgb
def out(name,living,dead): save(O+f'bg_{name}_living',living);save(O+f'bg_{name}_dead',dead)
COLD='0d1722 142433 1d3546 2a4a5c 3c6474 578390 7ea6ac adc9c6'
def pair(name,a,warm,cold=COLD,b=None,**k): out(name,poster(a,warm,**k),poster(a if b is None else b,cold,**{x:y for x,y in k.items() if x!='accent'}))
pair('nave',quad(nave,0),'130e14 1d161c 2a2026 3a2d31 4f3d3d 6a534c 8c705f',b=quad(nave,2),smooth=.45,k=3,gamma=1.15,accent=('2e0d16 4d1620 74222a 9e3834 c9694a',26))
pair('reliquary',quad(crypt,0),'12100f 1d1a18 2b2621 3d352b 554a38 74664a 9a895f',cold='0c141c 13202b 1b2f3c 274252 375a69 4f7884 719aa0',smooth=.45,k=3,gamma=1.1)
pair('vault',quad(crypt,3),'0f1311 171d19 212a24 2f3a31 434f40 5e6951 828966',cold='0b151b 11212a 19303b 23434f 305a67 467683 6b9da4',smooth=.5,k=3)
def sky(name,tones,seed,disc=None,base=.62,H=470,W=836):
    R=hexes(tones);n=len(R);y=np.linspace(0,1,H)[:,None];v=noise(H,W,70,9,seed)*.55+noise(H,W,24,4,seed+1)*.32+noise(H,W,9,2.4,seed+2)*.14
    u=y*base+.16+v*.115;t=mode(np.clip(u*(n-1)+.4,0,n-1).astype(int),3,2)
    if disc: x0,y0,r,c=disc;yy,xx=np.mgrid[0:H,0:W];d=np.sqrt((xx-x0)**2+(yy-y0)**2);k=d<r+noise(H,W,3,1.5,seed+4)*1.2;t=np.where(k&(v<.9),n-1,np.where((d<r*1.5)&(v<.4),np.maximum(t,n-2),t))
    return R[t]
def ridge(rgb,col,y0,amp,seed,rough=1.,towers=(),fade=None):
    H,W,_=rgb.shape;f=lambda s,k:noise(1,W,s,.1,k)[0]
    e=y0-(f(60,seed)*amp+f(18,seed+1)*amp*.38*rough+f(5,seed+2)*amp*.13*rough);e=np.round(e/2)*2;yy,xx=np.mgrid[0:H,0:W];m=yy>e[None,:]
    for x,w,h in towers:
        b=e[int(x)%W];a=(abs(xx-x)<w/2)&(yy>b-h)&(yy<b+30);c=(yy<=b-h)&(abs(xx-x)<(yy-(b-h-w*1.6))/3.3);win=(abs(xx-x)<max(1,w*.09))&(((yy-int(b-h))%17)>8)&(yy<b-4)&(yy>b-h+6);m|=(a|c)&~win;m|=(abs(xx-x)<w/2+2)&(abs(yy-(b-h))<2)
    c=hexes(col);k=np.zeros((H,W),int)
    if len(c)>1:   # it dissolves into haze lower down, in steps
        d=(yy-e[None,:])/(fade or 70)+noise(H,W,14,3,seed+7)*.12
        k=np.clip((d*len(c)).astype(int),0,len(c)-1);k=mode(k,3,1)
    return np.where(m[...,None],c[k],rgb)
def scene(name,s,layers,cold_s,cold):
    a=s
    for l in layers: a=ridge(a,*l[0],**l[1])
    b=cold_s
    for l,c in zip(layers,cold): b=ridge(b,c,*l[0][1:],**l[1])
    out(name,a,b)
T1=((90,26,96),(126,14,60),(60,12,52),(470,34,140),(512,18,96),(436,16,84),(760,24,104),(792,12,62));T2=((250,20,70),(280,11,40),(640,22,84),(610,12,50))
ice='1c3444 274557 345a6b 487483 65949d 8fb7b8 bcd6d0'
scene('bridge',sky('b','8d4a4c a85a55 c06e60 d2866f e09f82 ebba98 f4d7b4',5,(560,190,34,None)),[(('b9776d c68977 d29c84',250,20,9),dict(towers=T2,fade=60)),(('925a5c a56a65 b97d70',296,16,21),dict(towers=T1,fade=80)),(('6a4048 7d4f52 93605c',362,13,33),dict(rough=1.8,fade=90))],
 sky('b',ice,5,(560,150,26,None)),['54808e 6793a0 7da6ae','3c6474 4b7585 5f8996','264655 325868 406c7b'])
scene('belltower',sky('t','6d6a70 7f7b7f 928e8f a6a29f b9b5ae cbc8bd dcdacd',15),[(('918d8f a19d9c b0aca8',258,22,40),dict(towers=T1,fade=60)),(('747177 85828600 95919200'.replace('00','') ,330,16,52),dict(towers=T2,rough=1.5,fade=80))],
 sky('t',ice,15),['54808e 6793a0 7da6ae','3a6071 497383 5b8592'])
scene('cathedral',sky('c','8f8580 a5988c baab99 cdbea7 dfd1b6 ede2c7 f7efda',25,(620,150,30,None)),[(('ab9f95 bcafa1 ccbfae',236,14,61),dict(towers=tuple((x,w*1.5,h*1.5) for x,w,h in T1),fade=80)),(('83797a 958a86 a99c94',318,14,75),dict(towers=T2,fade=80))],
 sky('c',ice,25,(620,150,26,None)),['54808e 6793a0 7da6ae','3a6071 497383 5b8592'])
scene('tree',sky('r','595a6d 696a7d 7b7b8d 8e8d9c a29fab b7b3bb cbc7ca',35),[(('8b899a 9997a6 a7a4b1',210,26,80),dict(rough=2.6,fade=70)),(('6d6c80 7c7b8e 8c8a9b',290,20,92),dict(rough=2.2,fade=90))],
 sky('r',ice,35),['54808e 6793a0 7da6ae','3a6071 497383 5b8592'])

# ---- indoor walls, built rather than painted
W,H=836,470;yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
SKULL=["..11111..",".1333331.","133333331","133333331","130031003","130031003","133313331",".1331331.","..13131..","..10101.."]
def stamp(t,x,y,art,add=0,flip=False):
    for j,r in enumerate(art):
        for i,c in enumerate(r[::-1] if flip else r):
            if c!='.' and 0<=y+j<H: t[y+j,(x+i)%W]=max(0,int(c)+add)
def wall(seed,bay=209,arch=True,cap=150,niche=False,windows=(),shafts=False,banners=(),heap=False):
    """tones: 0 joint, 1 shadow, 2 wall, 3 lit edge, 4 bright; 5-7 daylight; 8-10 cloth"""
    r=np.random.default_rng(seed);t=np.full((H,W),1,int)
    for _ in range(46):   # patches where the plaster has gone
        x,y=int(r.integers(0,W)),int(r.integers(0,H))//11*11
        for k in range(int(r.integers(1,4))):
            w=int(r.integers(14,26));xs=np.arange(x+k*3,x+k*3+w)%W;y0=y+k*11
            if y0+10<H: t[y0,xs]=2;t[y0+10,xs]=0;t[y0:y0+10,xs[0]]=2;t[y0:y0+11,xs[-1]]=0
    for b in range(W//bay):
        c=b*bay+bay/2;dx=np.abs(xx-c)
        if arch:
            hw=bay/2-26;d=np.where(yy<cap,np.sqrt((dx+hw*.45)**2+(yy-cap)**2)-hw*1.45,dx-hw)
            t=np.where((d<0),np.where(t==2,1,np.maximum(0,t-1)),t);t=np.where(abs(d+1)<2,0,t);t=np.where(abs(d-3)<1.6,3,t);t=np.where(abs(d-8)<1,2,t)
        if niche:
            for ry in range(4):
                for rx in range(3):
                    X,Y=int(c-54+rx*38),150+ry*52;a=(np.abs(xx-X-15)<15)&(yy>Y)&(yy<Y+36);a|=((xx-X-15)**2+((yy-Y)*1.3)**2<225)&(yy<=Y);t=np.where(a,0,t);e=(np.abs(yy-Y-37)<2)&(np.abs(xx-X-15)<18);t=np.where(e,3,t)
                    for q in range(int(r.integers(1,4))): stamp(t,X+3+q*9,Y+26+(q%2),SKULL,0 if r.random()>.35 else -1,r.random()>.5)
        if b in windows:
            hw=30;d=np.where(yy<cap-6,np.sqrt((dx+hw*.6)**2+(yy-cap+6)**2)-hw*1.6,dx-hw);a=(d<0)&(yy<330);v=noise(H,W,20,5,seed+b)*.5+(yy/330.)*1.5;t=np.where(a,np.clip(5+v,5,7).astype(int),t)
            bar=a&((dx<1.5)|(np.abs((yy-60)%46)<1.2)|(abs(np.sqrt(dx**2+(yy-cap+40)**2)-14)<1.3));t=np.where(bar,1,t);t=np.where((abs(d-2)<2)&(yy<334),3,t);t=np.where((dx<hw+7)&(abs(yy-334)<4),3,t)
            hole=a&(noise(H,W,7,7,seed+b+9)>1.25);t=np.where(hole,7,t)
        x0=b*bay;sx=((xx-x0+bay/2)%W)-bay/2   # pilasters
        for lo,hi,v in((-15,-12,2),(-12,-9,3),(-9,-4,2),(-4,0,3),(0,6,2),(6,11,1),(11,15,0)): t=np.where((sx>=lo)&(sx<hi),v,t)
        for y0 in(118,352): t=np.where((np.abs(sx)<20)&(np.abs(yy-y0)<5),np.where(yy<y0-2,3,np.where(yy<y0+2,2,0)),t)
    for x0,wd,ln in banners:
        dx=xx-x0;fold=np.sin(dx*.32+yy*.01);end=ln-np.abs(dx)*.5+noise(1,W,2,.1,seed+3)[0][None,:]*7;a=(np.abs(dx)<wd/2)&(yy<end);t=np.where(a,np.where(fold>.55,10,np.where(fold>-.45,9,8)),t);t=np.where(a&(np.abs(np.abs(dx)-wd/2+5)<1),8,t)
    if shafts:
        for x0 in (120,330,560,760):
            s=xx+yy*.55-x0-60;a=(s>0)&(s<46)&(yy>40);t=np.where(a&(t<4),np.minimum(t+1,4),t)
    if heap:
        e=318-(noise(1,W,50,.1,seed+5)[0]*16+noise(1,W,9,.1,seed+6)[0]*5)[None,:];t=np.where(yy>e,0,t);pts=sorted((int(e[0,x%W]+r.integers(-6,60)),int(x)) for x in r.integers(0,W,330))
        for y,x in pts: stamp(t,x,y,SKULL,0 if r.random()>.4 else -1,r.random()>.5)
    return t
def build(name,t,warm,cold): out(name,hexes(warm)[t],hexes(cold)[t])
CL='4a121c 6f1b25 962c30';CC='14303c 1d4552 2b5d6b'
build('crypt',wall(3,niche=True),'0c0c10 15151a 1f1f24 353334 524d45 6b5e45 948260 bfa97c '+CL,'081118 0e1a24 142632 21394a 335468 477580 64969c 91b9b7 '+CC)
build('ossuary',wall(9,cap=130,heap=True),'0c0a0d 171319 241e24 3a3033 5c4d42 6b5e45 948260 bfa97c '+CL,'081118 0e1a24 142632 21394a 335468 477580 64969c 91b9b7 '+CC)
build('ward',wall(5,arch=False,windows=(0,1,2,3),shafts=True),'25271e 34372a 42463560'[:20]+' 5b5e46 77785a a9a884 c9c69d e4e0b8 '+CL,'122029 1a303b 24404d 34586a 49778a 74a3ad 9cc2c4 c6dedb '+CC)
build('citadel',wall(8,cap=140,banners=((104,54,250),(313,54,220),(522,54,262),(731,54,236))),'0e0b0f 18131a 231b22 38292e 57403a 6b5e45 948260 bfa97c '+CL,'081118 0e1a24 142632 21394a 335468 477580 64969c 91b9b7 '+CC)

# ---- the Crimson Citadel
T3=((60,40,120),(110,20,70),(300,54,150),(352,22,90),(585,36,110),(700,60,170),(765,24,96));T4=((190,34,70),(450,46,96),(500,20,60),(810,30,64))
scene('rampart',sky('w','3a1720 58202a 7c2e30 a34638 c5663f dc8d52 efb878',45,(470,205,40,None),base=.7),[(('8a3f3a 9c4d40 b1604a',262,16,95),dict(towers=T4,fade=70)),(('4d222b 612c30 7a3a37',330,12,103),dict(towers=T3,rough=1.4,fade=90))],
 sky('w',ice,45,(470,190,30,None)),['4c7785 5d8896 729fa8','2c5060 3a6373 4b7685'])
build('foundry',wall(12,cap=150,windows=(0,2),shafts=False),'0d090a 171012 221718 3a2521 5e3a28 a3391c d9692a f3b050 '+CL,'081118 0e1a24 142632 21394a 335468 2f7d93 58b0bf a8e0dc '+CC)
build('keep',wall(21,cap=140,windows=(1,3),banners=((104,60,268),(522,60,244))),'10090d 1b0f15 27161c 422329 6b3a37 6e1522 a02430 cf4a3e '+CL,'081118 0e1a24 142632 21394a 335468 2f6478 4b8c9e 86bcc4 '+CC)
