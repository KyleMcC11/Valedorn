"""The Veiled Sister in moving parts. python3 rig_sister.py <v0.9.1 folder> <art folder>"""
import sys
from rig import *
P=load(sys.argv[1]+'/visitors.png',(737,10,1187,581))
FLAME=[(18,66),(90,60),(90,150),(84,184),(58,190),(30,186),(18,160)];HANDS=[(16,184),(34,180),(60,190),(96,182),(114,196),(136,222),(132,256),(98,252),(64,222),(26,214)]
flame,hands=cut(P,FLAME),cut(P,HANDS);HEAD=[(82,52),(98,22),(140,28),(162,84),(188,140),(180,152),(140,166),(118,162),(128,116),(104,106),(90,78)];head=cut(P,HEAD)
body=without(P,[[(0,0),(80,0),(80,190),(0,190)],FLAME,HANDS,HEAD],[[(84,40),(190,30),(190,168),(100,168)],[(80,196),(140,196),(140,260),(80,260)]]);k=mask(P.shape,HEAD)>0;body[k]*=np.array([.5,.5,.55,1])
y,x=grid(P);S=Stage(144,124,.152,(64,112),(150,560))
def pose(dx=0,dy=0,lean=0,h=0,arm=0,push=0,fire=1.,ph=0,amp=13,blow=0,droop=0,curl=0):
    C=S.new();B=T(dx,dy)@R(lean,(170,300));far=ss(150,430,x)*.8+ss(240,560,y)
    wx=amp*np.sin(ph-x/58.-y/95.)*far*.7+blow*far;wy=amp*np.sin(ph*1.0-x/46.+y/120.)*far-curl*far+droop*ss(60,520,y)*0
    S.put(C,warp(body,wx,wy),B);S.put(C,head,B@R(h,(160,150)));A=B@T(-push,0)@R(arm,(128,236));S.put(C,hands,A)
    if fire>.05:
        q=A@np.array([56,180,1]);fl=warp(flame,5*np.sin(ph*2-y/17.)*ss(180,70,y),0);S.put(C,fl,T(q[0]-56,q[1]-180)@Z(fire*(1+.06*sin(ph*3)),(56,180),fire*(1+.12*sin(ph*2+1))))
    return C
draw=pose;pose=said(draw);A={};n=12
A['idle']=(9,[pose(h=3*sin(i/n*2*pi-.6),arm=2*sin(i/n*2*pi),ph=i/n*2*pi) for i in range(n)]);A['walk']=(10,[pose(lean=5,h=2*sin(i/n*2*pi),blow=16,amp=16,ph=i/n*2*pi) for i in range(n)])
A['windup']=(0,[pose(dx=12*a,dy=-8*a,lean=-8*a,h=-9*a,arm=-16*a,push=-20*a,fire=1+.75*a,ph=i*1.1,curl=14*a,blow=-14*a) for i,a in enumerate((.2,.45,.75,1,1,1))])
A['strike']=(0,[pose(dx=-16,lean=10,h=8,arm=10,push=26,fire=1.5,ph=1,blow=34,amp=16),pose(dx=-26,lean=14,h=11,arm=14,push=36,fire=.35,ph=2,blow=46,amp=16),pose(dx=-24,lean=13,h=10,arm=12,push=32,fire=.2,ph=3,blow=38,amp=15),pose(dx=-20,lean=11,h=8,arm=10,push=26,fire=.25,ph=4,blow=28,amp=14)])
A['recover']=(0,[pose(dx=-18*(1-u),lean=10*(1-u),h=7*(1-u),arm=9*(1-u),push=22*(1-u),fire=.3+.7*u,ph=5+u*4,blow=22*(1-u)) for u in(0,.25,.5,.75,1)])
A['hurt']=(0,[pose(dx=20,lean=-14,h=-18,arm=-20,fire=.5,ph=0,blow=-34,amp=20),pose(dx=12,lean=-8,h=-9,arm=-10,fire=.7,ph=1.4,blow=-16,amp=17)])
A['kneel']=(7,[pose(dx=4,dy=66,lean=16+2*sin(i/8*2*pi),h=20+4*sin(i/8*2*pi-1),arm=24,fire=.25,ph=i/8*2*pi,amp=7,curl=26,blow=-8) for i in range(8)])
A['impaled']=(0,[pose(dx=8,dy=60,lean=-14,h=-28,arm=-30,fire=.1,blow=-40,amp=20,curl=20),pose(dx=8,dy=64,lean=-9,h=-20,arm=-18,fire=0,ph=1,blow=-24,amp=16,curl=22),pose(dx=6,dy=66,lean=-3,h=-8,arm=-6,fire=0,ph=2,blow=-10,curl=24)])
A['death']=(0,[pose(dx=8,dy=20+58*min(1,i/8)**1.6,lean=-10+34*min(1,i/8),h=-20+48*min(1,i/7),arm=-14+44*min(1,i/8),fire=max(0,.5-i*.12),ph=i*.9,amp=18,curl=10+44*min(1,i/8),blow=-16) for i in range(12)])
A=dense(A,draw,dict(idle=16,walk=16,windup=12,strike=8,recover=12,hurt=6,kneel=12,impaled=6,death=20))
sheet(sys.argv[2],'sister',S,A,28)
