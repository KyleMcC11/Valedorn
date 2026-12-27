"""The Plague Doctor in moving parts. python3 rig_doctor.py <v0.9.1 folder> <art folder>"""
import sys
from rig import *
P=load(sys.argv[1]+'/visitors.png',(111,590,572,1239))
HEAD=[(28,96),(60,72),(108,58),(108,8),(202,8),(202,50),(284,66),(280,84),(236,100),(208,88),(186,112),(152,142),(128,118),(92,126),(70,168),(54,162),(60,130),(92,102),(56,108)]
HAND=[(32,204),(56,194),(78,198),(112,212),(112,250),(82,250),(38,248),(30,226)];LAMP=[(32,238),(74,238),(84,280),(94,302),(92,386),(54,420),(10,386),(12,302),(26,278)]
FIST=[(214,322),(218,298),(238,280),(262,290),(270,318),(264,344),(236,346),(214,340)];CANE=[(208,324),(256,340),(240,392),(232,440),(224,500),(216,560),(210,612),(204,642),(184,642),(188,600),(194,555),(200,495),(208,440),(214,384),(208,352)]
FOOT=[(38,572),(148,572),(148,640),(38,640)];HEEL=[(236,588),(322,588),(322,634),(236,634)]
head,hand,lamp,cane,fist=cut(P,HEAD),cut(P,HAND),cut(P,LAMP),cut(P,CANE),cut(P,FIST)
def boot(poly,y,x0,x1):
    a=cut(P,poly);s=P[y:y+12,x0:x1]
    for k in range(5): a[y-12*(k+1):y-12*k,x0:x1]=s[::1 if k%2 else -1]
    return a
foot,heel=boot(FOOT,584,100,140),boot(HEEL,592,262,308);heel[...,:3]*=.75
body=without(P,[HEAD,HAND,LAMP,CANE,FIST,FOOT,HEEL],[CANE,FIST,[(112,100),(208,84),(240,102),(200,150),(118,150)],[(82,240),(100,240),(100,400),(82,400)]])
tip=cane.copy();tip[:468]=0;y,x=grid(P);S=Stage(160,148,.158,(84,140),(178,630))
def pose(dx=0,dy=0,lean=0,h=0,la=0,lamp_a=0,ca=0,f=(0,0,0),b=(0,0,0),ph=0,amp=6,drag=0,sink=0,fall=0,legs=True,smear=None,lamp_on=True):
    C=S.new();G=R(fall,(130,625)) if fall else np.eye(3);B=G@T(dx,dy+sink)@R(lean,(190,540))
    if legs: S.put(C,heel,G@T(dx+b[0],-b[1])@R(b[2],(280,600)));S.put(C,foot,G@T(dx+f[0],-f[1])@R(f[2],(110,600)))
    # the cloak: swings from the shoulders, trails behind, and folds as he sinks
    t=ss(200,630,y);out=ss(230,440,x);w=(amp*np.sin(ph-y/62.-x/150.)*t*(.5+out)+drag*t*(.35+out));k=0.
    if sink: k=np.where(y>300,-(np.minimum(y,630)-300)/330*min(sink,240),0)
    S.put(C,warp(body,w,k),B);S.put(C,head,B@R(h,(172,120)))
    A=B@R(ca,(258,262))
    if smear: S.smear(C,tip,[B@R(smear+(ca-smear)*i/40,(258,262)) for i in range(41)])
    S.put(C,cane,A);S.put(C,fist,A);L=B@R(la,(116,222))
    if lamp_on:
        q=L@np.array([52,236,1]);S.put(C,lamp,T(q[0]-52,q[1]-236)@R(lamp_a,(52,236)))
    S.put(C,hand,L);return S.floor(C,641)
def step(t,back=False):
    t%=1;r=130
    if t<.6: q=(r*t/.6,0,0)
    else: u=(t-.6)/.4;q=(r*(1-u*u*(3-2*u)),26*sin(pi*u),-16*(1-u)+9*u)
    return (q[0]-(r if back else 0),q[1],q[2])
A={};c=lambda i,n,o=0:sin(i/n*2*pi+o)
A['idle']=(7,[pose(dy=5+4*c(i,12),h=2.5*c(i,12,-.9)+(5 if 7<=i<=9 else 0),la=2*c(i,12,-.6),lamp_a=7*c(i,12,-1.2),ca=0,ph=i/12*2*pi) for i in range(12)])
A['walk']=(12,[pose(dy=6+5*cos(4*pi*i/12),lean=2.5,h=3*cos(4*pi*i/12-1.2),la=6*c(i,12),lamp_a=16*c(i,12,-1),ca=-13*c(i,12,.4)-4,f=step(i/12),b=step(i/12+.5,True),ph=4*pi*i/12,amp=8,drag=16) for i in range(12)])
W=[(.15,-10,2),(.45,-60,-2),(.8,-125,-6),(1,-165,-9),(1,-172,-10),(1,-174,-10)]
A['windup']=(0,[pose(dx=16*a,dy=6,sink=14*a,lean=l,h=5*a,ca=k,la=6*a,lamp_a=-12*a,drag=-14*a,b=(16*a,0,0),ph=i) for i,(a,k,l) in enumerate(W)])
A['strike']=(0,[pose(dx=-24,lean=4,ca=-118,smear=-172,f=(-16,14,-6),b=(24,0,0),drag=26,lamp_a=20),pose(dx=-62,sink=20,lean=13,h=-6,ca=-46,smear=-112,f=(-36,0,0),b=(40,0,-8),drag=44,lamp_a=34,la=-10),pose(dx=-66,sink=26,lean=15,h=-7,ca=-34,smear=-50,f=(-38,0,0),b=(42,0,-9),drag=36,lamp_a=24,la=-8)]+[pose(dx=-66,sink=26,lean=15,h=-7,ca=-32+i,f=(-38,0,0),b=(42,0,-9),drag=22-8*i,lamp_a=8-10*i,la=-6) for i in range(2)])
A['recover']=(0,[pose(dx=-60*(1-u),sink=22*(1-u),dy=5*u,lean=13*(1-u),h=-5*(1-u),ca=-30*(1-u),f=(-36*(1-u),0,0),b=(40*(1-u),7*sin(pi*u),0),drag=-10*sin(pi*u),lamp_a=-12*(1-u)) for u in(0,.25,.5,.75,.95)])
A['lamp_up']=(0,[pose(dx=8*a,lean=-5*a,h=9*a,la=-78*a,lamp_a=14*(1-a)+3*sin(i*2),ca=-6*a,ph=i,drag=-8*a) for i,a in enumerate((.2,.5,.8,1,1,1))])
A['lamp_throw']=(0,[pose(dx=-20,lean=5,h=-3,la=-44,lamp_a=46,ca=-6,drag=18),pose(dx=-34,sink=10,lean=9,h=-6,la=-6,lamp_a=58,ca=-10,f=(-20,0,0),drag=28),pose(dx=-34,sink=10,lean=9,h=-6,la=6,lamp_a=20,ca=-10,f=(-20,0,0),drag=14),pose(dx=-28,sink=6,lean=6,h=-3,la=4,lamp_a=-22,ca=-6,f=(-16,0,0),drag=4)])
A['crouch']=(0,[pose(dx=14*a,sink=70*a,lean=8*a,h=-8*a,ca=-52*a,la=8*a,lamp_a=-10*a,drag=-20*a,b=(26*a,0,0)) for a in(.3,.7,1,1)])
A['dash']=(0,[pose(dx=-40,sink=46,lean=21,h=-14,ca=-84,smear=-60 if i==0 else None,la=18,lamp_a=50+8*sin(i*2),f=(-34,6,-8),b=(52,10,-22),drag=60+8*sin(i*2.4),ph=i*2,amp=12) for i in range(4)])
A['call']=(0,[pose(dy=-4*a,lean=-7*a,h=13*a,la=-88*a,lamp_a=5*sin(i*1.7),ca=-168*a,drag=12*sin(i*1.4),ph=i*1.6,amp=6+10*a) for i,a in enumerate((.25,.6,.9,1,1,1,1,1))])
A['hurt']=(0,[pose(dx=22,lean=-9,h=15,la=-14,lamp_a=-34,ca=10,drag=-26),pose(dx=14,lean=-5,h=7,la=-6,lamp_a=22,ca=5,drag=-12)])
A['kneel']=(6,[pose(dx=6,sink=150,lean=8+2*c(i,8),h=-15-4*c(i,8,-1),ca=-24+c(i,8),la=16,lamp_a=-8+5*c(i,8),legs=False,ph=i/8*2*pi,amp=4) for i in range(8)])
A['impaled']=(0,[pose(dx=0,sink=162,lean=-8,h=26,la=-34,lamp_a=-30,ca=14,legs=False),pose(dx=4,sink=166,lean=-4,h=20,la=-22,lamp_a=18,ca=6,legs=False),pose(dx=6,sink=168,lean=2,h=8,la=-8,lamp_a=-8,ca=-10,legs=False)])
d=[]
for i in range(14):
    v=min(1,(i+1)/4);u=np.clip((i-4)/6,0,1)**1.7;d.append(pose(dx=10*v,sink=160*v+24*u,lean=-5*(1-v)+6*v+8*u,h=14*(1-v)-10*v-14*u,la=-20*(1-v)+20*u,lamp_a=20*(1-v)-10*u,ca=-10-44*u,fall=26*u,legs=False,lamp_on=i<8))
A['death']=(0,d)
sheet(sys.argv[2],'doctor',S,A,32)
