"""Draws the small props, one pixel at a time. python3 make_props.py <art folder>"""
import sys,numpy as np,cv2
from PIL import Image,ImageDraw
OUT=sys.argv[1];rng=np.random.default_rng(7)
def new(w,h): i=Image.new('RGBA',(w,h));return i,ImageDraw.Draw(i)
def save(n,i):
    a=np.array(i).astype(np.float32);m=a[...,3]>0
    e=cv2.dilate(m.astype(np.uint8),np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))>0
    if n not in('thorn','crack','banner_glow'): a[e&~m]=(14,10,18,255)
    g=cv2.GaussianBlur((a[...,:3].mean(2)*.04+cv2.distanceTransform((a[...,3]>0).astype(np.uint8),cv2.DIST_L2,3).clip(0,5)*.5),(0,0),.7)
    gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0)/4,cv2.Sobel(g,cv2.CV_32F,0,1)/4;v=np.dstack([-gx,gy,np.ones_like(gx)]);v/=np.linalg.norm(v,axis=2,keepdims=True)
    Image.fromarray(a.astype(np.uint8)).save(f'{OUT}/{n}.png');Image.fromarray(np.dstack([(v*.5+.5)*255,a[...,3]]).astype(np.uint8)).save(f'{OUT}/{n}_n.png')
W=['#6b5a45','#a8946e','#d8c79a','#f3e7c0'];S=['#1d1a22','#312c36','#4a434c','#6b6263','#8f8579'];G=['#3a2616','#6f4a22','#b07c35','#e6bd63','#fff0b0'];R=['#2b0a12','#561320','#8a1f2c','#b8323a']
# candles
i,d=new(26,22)
for x,h,w in[(2,8,4),(7,13,4),(12,17,5),(18,10,4),(22,6,3)]:
    d.rectangle([x,21-h,x+w-1,20],fill=W[1]);d.line([x,21-h,x,20],fill=W[2]);d.line([x+w-1,21-h,x+w-1,20],fill=W[0]);d.line([x,21-h,x+w-1,21-h],fill=W[3]);d.point((x+1,23-h),W[3])
save('candles',i)
# standing candelabrum
i,d=new(30,60)
d.line([14,14,14,54],fill=G[2]);d.line([15,14,15,54],fill=G[1]);d.polygon([(8,58),(21,58),(16,53),(13,53)],fill=G[1]);d.line([9,57,20,57],fill=G[2])
d.arc([4,6,25,28],20,160,fill=G[2]);d.arc([4,7,25,29],20,160,fill=G[1]);d.ellipse([12,30,17,35],fill=G[2])
for x in(4,14,24): d.rectangle([x-2,14 if x!=14 else 12,x+2,15 if x!=14 else 13],fill=G[2]);d.rectangle([x-1,6 if x!=14 else 3,x+1,13 if x!=14 else 11],fill=W[2]);d.line([x+1,6 if x!=14 else 3,x+1,13 if x!=14 else 11],fill=W[1])
save('candelabrum',i)
# hanging lantern
i,d=new(16,60)
for y in range(0,38,4): d.rectangle([7,y,8,y+2],fill=S[2])
d.polygon([(8,36),(13,42),(2,42)],fill=G[1]);d.rectangle([3,43,12,54],fill='#8a4b1c');d.rectangle([5,44,10,53],fill='#ffcf6a');d.rectangle([7,46,8,52],fill='#fff6cf')
for x in(3,8,12): d.line([x,43,x,54],fill=G[0])
d.rectangle([2,55,13,56],fill=G[1]);save('lantern',i)
# banner
i,d=new(34,84);d.rectangle([0,0,33,2],fill=G[1]);d.line([0,0,33,0],fill=G[3])
for x in range(3,31):
    f=np.sin(x*.55);b=78-abs(x-17)//2-int(rng.integers(0,7));d.line([x,3,x,b],fill=R[1+int(f>.2)+int(f>.8)] if f>-.6 else R[0])
d.ellipse([9,24,18,33],outline=G[2]);d.ellipse([15,24,24,33],outline=G[3]);d.line([17,42,17,60],fill=G[2]);d.line([12,48,22,48],fill=G[2]);d.line([4,3,4,68],fill=G[1]);d.line([29,3,29,68],fill=G[1]);save('banner',i)
# grave
i,d=new(26,36);d.rectangle([4,10,21,34],fill=S[2]);d.pieslice([4,1,21,18],180,360,fill=S[2]);d.line([4,10,4,34],fill=S[4]);d.arc([4,1,21,18],180,300,fill=S[4]);d.line([20,10,20,34],fill=S[1]);d.line([12,8,12,22],fill=S[1]);d.line([8,13,17,13],fill=S[1]);d.line([15,24,18,30],fill=S[0])
for x in range(1,25,2): d.line([x,35,x,35-int(rng.integers(1,5))],fill='#3d4327')
save('grave',i)
# urn
i,d=new(18,24);d.ellipse([1,5,16,21],fill='#6b4432');d.ellipse([3,6,9,16],fill='#94634a');d.rectangle([5,2,12,6],fill='#7b4f3a');d.rectangle([4,1,13,2],fill='#a87457');d.rectangle([5,21,12,22],fill='#4b2d22');d.line([2,13,15,13],fill=G[2]);save('urn',i)
# pedestal
i,d=new(36,34);d.rectangle([3,0,32,5],fill=S[3]);d.line([3,0,32,0],fill=S[4]);d.rectangle([7,6,28,27],fill=S[2]);d.line([7,6,7,27],fill=S[3]);d.line([27,6,27,27],fill=S[1]);d.rectangle([2,28,33,33],fill=S[3]);d.line([2,28,33,28],fill=S[4]);d.ellipse([11,11,18,18],outline=G[2]);d.ellipse([16,11,23,18],outline=G[2]);save('pedestal',i)
# lever
i,d=new(22,30);d.rectangle([4,20,17,29],fill=S[2]);d.line([4,20,17,20],fill=S[4]);d.line([10,22,17,5],fill=G[1],width=2);d.ellipse([15,2,20,7],fill=R[3]);save('lever',i)
# bell
i,d=new(60,70);d.rectangle([28,0,31,14],fill=S[2]);d.polygon([(22,14),(38,14),(46,36),(52,58),(8,58),(14,36)],fill=G[1]);d.polygon([(22,14),(28,14),(24,36),(18,58),(8,58),(14,36)],fill=G[2]);d.line([20,18,14,50],fill=G[3]);d.rectangle([6,56,53,60],fill=G[2]);d.line([6,56,53,56],fill=G[3]);d.line([10,48,50,48],fill=G[0]);d.ellipse([26,58,34,67],fill=G[0]);d.line([38,58,42,44],fill='#100c10');d.line([42,44,39,38],fill='#100c10');save('bell',i)
# thorn curtain (20x80)
i,d=new(20,80)
for k in range(5):
    p=rng.uniform(0,6);pts=[(4+k*3+round(3*np.sin(y*.16+p)),y) for y in range(80)];c=['#241018','#3a1622','#54202c','#2b1a1a','#6d2836'][k]
    d.line(pts,fill=c,width=2)
    for y in range(int(rng.integers(0,6)),80,8): x=pts[y][0];s=1 if rng.random()>.5 else -1;d.line([x,y,x+3*s,y-3],fill='#9b5a52')
save('thorn',i)
# spikes
i,d=new(20,14)
for x,h in((0,10),(5,13),(10,9),(15,12)): d.polygon([(x,13),(x+4,13),(x+2,13-h)],fill=S[3]);d.line([x+2,13-h,x+1,13],fill=S[4])
save('spike',i)
# crack overlay
i,d=new(100,60)
for k in range(7):
    x,y=int(rng.integers(8,92)),0
    while y<59: nx=x+int(rng.integers(-6,7));ny=y+int(rng.integers(3,9));d.line([x,y,nx,ny],fill='#07050a',width=2 if rng.random()>.5 else 1);d.line([x+1,y,nx+1,ny],fill='#8a6a5c') if rng.random()>.6 else 0;x,y=nx,ny
save('crack',i)
# iron gate
i,d=new(20,80)
for x in(1,7,13): d.rectangle([x,0,x+3,79],fill=S[2]);d.line([x,0,x,79],fill=S[4])
for y in(8,40,72): d.rectangle([0,y,19,y+3],fill=S[3])
save('gate',i)
# column, and a foreground silhouette
i,d=new(40,200)
d.rectangle([8,16,31,183],fill=S[2])
for x in range(8,32): d.line([x,16,x,183],fill=[S[1],S[3],S[3],S[2],S[1],S[2]][x%6] if x<22 else [S[0],S[2],S[1]][x%3])
for y,w in((0,0),(5,3),(10,5)): d.rectangle([w,y,39-w,y+5],fill=S[3]);d.line([w,y,39-w,y],fill=S[4])
for y,w in((194,0),(189,3),(184,5)): d.rectangle([w,y,39-w,y+5],fill=S[3]);d.line([w,y,39-w,y],fill=S[4])
save('column',i)
# cathedral door
i,d=new(84,130);d.pieslice([0,0,83,100],180,360,fill=S[2]);d.rectangle([0,50,83,129],fill=S[2]);d.pieslice([8,9,75,92],180,360,fill='#1c0f12');d.rectangle([8,50,75,129],fill='#1c0f12');d.arc([0,0,83,100],180,360,fill=S[4]);d.arc([8,9,75,92],180,360,fill=G[2]);d.line([41,10,41,129],fill=G[1])
for k in range(7):
    a=np.pi*(k+1)/8;x,y=41-26*np.cos(a),46-24*np.sin(a);d.ellipse([x-4,y-4,x+4,y+4],outline=G[2],fill=R[1])
for x in range(12,74,6): d.line([x,58,x,128],fill='#32191b')
for y in(70,100): d.line([9,y,74,y],fill=G[1])
save('door',i)
