"""The health display: a medal of two rings on a gilded frame. python3 make_hud.py <art folder>"""
import sys,numpy as np
from PIL import Image,ImageDraw
from math import cos,sin,pi
O=sys.argv[1]+'/';K='#0b080c';G=['#3d2414','#7a4d20','#b98535','#e8c367','#fff0b8']
i=Image.new('RGBA',(176,52));d=ImageDraw.Draw(i)
# bars: long rails with pointed ends
def rail(x0,y0,x1,h):
    d.rectangle([x0,y0,x1,y0+h+3],fill=K);d.line([x0,y0,x1,y0],fill=G[2]);d.line([x0,y0+h+3,x1,y0+h+3],fill=G[1]);d.rectangle([x0,y0+2,x1,y0+h+1],fill='#1b1014')
    m=y0+(h+3)//2
    for k in range(5): d.line([x1+k,m-4+k,x1+k,m+4-k],fill=G[3] if k<2 else G[2])
    d.point((x1+5,m),G[4]);d.line([x1-1,y0-1,x1-1,y0+h+4],fill=G[3])
    for x in range(x0+26,x1-8,26): d.point((x,y0-1),G[3]);d.point((x+1,y0-1),G[2]);d.point((x,y0+h+4),G[1])
rail(40,11,158,6);rail(40,24,128,3)
# medal
cx,cy=24,23
for k in range(16):
    a=k*pi/8;r=23 if k%4==0 else(21 if k%2==0 else 19);x,y=cx+r*cos(a),cy+r*sin(a);d.ellipse([x-2.4,y-2.4,x+2.4,y+2.4],fill=K);d.ellipse([x-1.4,y-1.4,x+1.4,y+1.4],fill=G[3] if y<cy else G[1])
d.ellipse([cx-19,cy-19,cx+19,cy+19],fill=K);d.ellipse([cx-18,cy-18,cx+18,cy+18],fill=G[1]);d.arc([cx-18,cy-18,cx+18,cy+18],170,330,fill=G[3],width=2);d.ellipse([cx-15,cy-15,cx+15,cy+15],fill=K);d.ellipse([cx-14,cy-14,cx+14,cy+14],fill='#241820')
# scrollwork beneath the bars
for x,s in((44,1),(150,-1)):
    pass
d.arc([38,29,50,41],180,350,fill=G[2]);d.arc([41,31,47,37],0,250,fill=G[3])
i.save(O+'hud_frame.png')
f=Image.new('RGBA',(22,16));d=ImageDraw.Draw(f)
for k,(a,b) in enumerate((('#8f1d28','#e2574c'),('#2a1f22','#3d2d30'))):
    x=k*11;d.rectangle([x+3,0,x+6,2],fill=G[3]);d.rectangle([x+3,2,x+6,3],fill=G[1]);d.ellipse([x,4,x+9,14],fill=K);d.ellipse([x+1,5,x+8,13],fill=a);d.rectangle([x+3,6,x+4,8],fill=b)
f.save(O+'hud_flask.png')
