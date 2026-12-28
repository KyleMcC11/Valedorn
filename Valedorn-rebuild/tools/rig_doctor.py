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
vial=cut(P,[(170,262),(192,262),(192,334),(170,334)]);body=without(P,[HEAD,HAND,LAMP,CANE,FIST,FOOT,HEEL],[CANE,FIST,[(112,100),(208,84),(240,102),(200,150),(118,150)],[(82,240),(100,240),(100,400),(82,400)]])
y,x=grid(P);S=Stage(160,148,.158,(84,140),(178,630))
def pose(dx=0,dy=0,lean=0,h=0,la=0,lamp_a=0,ca=0,f=(0,0,0),b=(0,0,0),ph=0,amp=6,drag=0,sink=0,fall=0,legs=True,lamp_on=True,up=0,held=False):
    C=S.new();G=R(fall,(130,625)) if fall else np.eye(3);B=G@T(dx,dy+sink)@R(lean,(190,540))
    if legs: S.put(C,heel,G@T(dx+b[0],-b[1])@R(b[2],(280,600)));S.put(C,foot,G@T(dx+f[0],-f[1])@R(f[2],(110,600)))
    # the cloak: swings from the shoulders, trails behind, and folds as he sinks
    t=ss(200,630,y);out=ss(230,440,x);w=(amp*np.sin(ph-y/62.-x/150.)*t*(.5+out)+drag*t*(.35+out));k=0.
    if sink: k=np.where(y>300,-(np.minimum(y,630)-300)/330*min(sink,240),0)
    S.put(C,warp(body,w,k),B);S.put(C,head,B@R(h,(172,120)))
    A=B@T(0,-up)@R(ca,(258,262))
    S.put(C,cane,A);S.put(C,fist,A);L=B@R(la,(116,222))
    if lamp_on:
        q=L@np.array([52,236,1]);S.put(C,lamp,T(q[0]-52,q[1]-236)@R(lamp_a,(52,236)))
    if held: q=L@np.array([52,214,1]);S.put(C,vial,T(q[0]-181,q[1]-318)@R(20,(181,318)))
    q=S.o@L@np.array([52,232,1]);S.points.append([round(float(q[0]*S.s),1),round(float(q[1]*S.s),1)])
    S.put(C,hand,L);return S.floor(C,641)
def step(t,back=False):
    t%=1;r=130
    if t<.6: q=(r*t/.6,0,0)
    else: u=(t-.6)/.4;q=(r*(1-u*u*(3-2*u)),26*sin(pi*u),-16*(1-u)+9*u)
    return (q[0]-(r if back else 0),q[1],q[2])
draw=pose;pose=said(draw);A={};c=lambda i,n,o=0:sin(i/n*2*pi+o)
A['idle']=(7,[pose(dy=5+4*c(i,12),h=2.5*c(i,12,-.9)+(5 if 7<=i<=9 else 0),la=2*c(i,12,-.6),lamp_a=7*c(i,12,-1.2),ca=0,ph=i/12*2*pi) for i in range(12)])
A['walk']=(12,[pose(dy=6+5*cos(4*pi*i/12),lean=2.5,h=3*cos(4*pi*i/12-1.2),la=6*c(i,12),lamp_a=16*c(i,12,-1),ca=-13*c(i,12,.4)-4,f=step(i/12),b=step(i/12+.5,True),ph=4*pi*i/12,amp=8,drag=16) for i in range(12)])
# Every attack comes from something he carries. The lantern on its chain is drawn by the game, so those frames leave the hand empty.
A['whirl']=(12,[pose(dx=6*c(i,6),dy=3,lean=-4+4*c(i,6,1),h=6*c(i,6),la=-74+10*c(i,6),ca=-8,ph=i/6*2*pi,amp=13,drag=10*c(i,6,2),lamp_on=False) for i in range(6)])
A['lash']=(0,[pose(dx=-18,lean=3,la=-84,ca=-10,f=(-14,10,-6),b=(22,0,0),drag=30,lamp_on=False),pose(dx=-46,sink=16,lean=11,h=-6,la=-34,ca=-14,f=(-30,0,0),b=(36,0,-6),drag=46,ph=1,lamp_on=False),pose(dx=-54,sink=24,lean=15,h=-8,la=2,ca=-16,f=(-36,0,0),b=(40,0,-9),drag=40,ph=2,lamp_on=False),pose(dx=-52,sink=22,lean=13,h=-6,la=-2,ca=-14,f=(-36,0,0),b=(40,0,-9),drag=24,ph=3,lamp_on=False)])
A['draw']=(0,[pose(dx=22*a,sink=20*a,lean=-14*a,h=14*a,la=-64*a,ca=-6*a,drag=-14*a,ph=i,lamp_on=False,held=True) for i,a in enumerate((.3,.7,1,1))])
A['toss']=(0,[pose(dx=-24,lean=6,h=-4,la=-96,ca=-8,drag=24,f=(-18,8,-5),lamp_on=False),pose(dx=-52,sink=24,lean=20,h=-14,la=-14,ca=-12,drag=36,f=(-26,0,0),b=(24,0,0),lamp_on=False),pose(dx=-50,sink=24,lean=18,h=-12,la=8,ca=-12,drag=20,f=(-26,0,0),b=(24,0,0),lamp_on=False),pose(dx=-28,sink=6,lean=6,h=-3,la=2,ca=-8,drag=6,f=(-18,0,0),b=(16,0,0),lamp_on=False)])
A['inhale']=(0,[pose(dx=22*a,dy=-8*a,lean=-15*a,h=30*a,la=8*a,lamp_a=-10*a,ca=8*a,drag=-22*a,amp=6+8*a,ph=i*1.3) for i,a in enumerate((.25,.55,.85,1,1))])
A['breathe']=(10,[pose(dx=-44+4*c(i,4),sink=34,lean=23+2*c(i,4),h=-30+4*c(i,4),la=12,lamp_a=16+8*c(i,4),ca=-12,f=(-24,0,0),b=(28,0,-5),drag=34+10*c(i,4),amp=14,ph=i/4*2*pi) for i in range(4)])
A['raise']=(0,[pose(dx=14*a,dy=-14*a,lean=-9*a,h=22*a,la=-30*a,lamp_a=-14*a,up=190*a,ca=0,drag=-10*a,amp=6+9*a,ph=i*1.4) for i,a in enumerate((.25,.6,.9,1,1))])
A['plant']=(0,[pose(dx=-8,sink=20,lean=5,h=-6,up=60,ca=-4,drag=30,la=6,lamp_a=22),pose(dx=-10,sink=84,lean=17,h=-24,up=-6,ca=-6,drag=40,la=14,lamp_a=34,amp=16),pose(dx=-10,sink=82,lean=16,h=-22,up=-6,ca=-6,drag=20,la=13,lamp_a=-12,amp=14,ph=2),pose(dx=-9,sink=78,lean=15,h=-20,up=-6,ca=-6,drag=8,la=12,lamp_a=8,amp=10,ph=4)])
A['scatter']=(0,[pose(dy=-8*(1-a),sink=210*a,lean=-4,h=14*(1-a)-10*a,la=-30*a,lamp_a=20,ca=-20*a,amp=10+34*a,ph=i*1.7,drag=20*sin(i*2),legs=a<.3,lamp_on=a<.5) for i,a in enumerate((.12,.35,.62,.88))])
A['unfurl']=(0,[pose(dy=-10,lean=-6,h=17,la=-38,lamp_a=10*c(i,4),up=26,ca=-10,amp=26,drag=14*c(i,4),ph=i/4*2*pi) for i in range(4)])
A['hurt']=(0,[pose(dx=22,lean=-9,h=15,la=-14,lamp_a=-34,ca=10,drag=-26),pose(dx=14,lean=-5,h=7,la=-6,lamp_a=22,ca=5,drag=-12)])
A['kneel']=(6,[pose(dx=6,sink=150,lean=8+2*c(i,8),h=-15-4*c(i,8,-1),ca=-24+c(i,8),la=16,lamp_a=-8+5*c(i,8),legs=False,ph=i/8*2*pi,amp=4) for i in range(8)])
A['impaled']=(0,[pose(dx=0,sink=162,lean=-8,h=26,la=-34,lamp_a=-30,ca=14,legs=False),pose(dx=4,sink=166,lean=-4,h=20,la=-22,lamp_a=18,ca=6,legs=False),pose(dx=6,sink=168,lean=2,h=8,la=-8,lamp_a=-8,ca=-10,legs=False)])
d=[]
for i in range(14):
    v=min(1,(i+1)/4);u=np.clip((i-4)/6,0,1)**1.7;d.append(pose(dx=10*v,sink=160*v+24*u,lean=-5*(1-v)+6*v+8*u,h=14*(1-v)-10*v-14*u,la=-20*(1-v)+20*u,lamp_a=20*(1-v)-10*u,ca=-10-44*u,fall=26*u,legs=False,lamp_on=i<8))
A['death']=(0,d)
for k in('lash','toss','breathe','plant'): A['after_'+k]=(0,[A[k][1][-1],A['idle'][1][0]])      # from the end of each blow back to standing
A['gather']=(0,[A['lash'][1][-1],A['whirl'][1][0]])
A=dense(A,draw,dict(after_lash=12,after_toss=10,after_breathe=11,after_plant=10,gather=8,idle=16,walk=20,whirl=12,breathe=10,unfurl=10,hurt=6,kneel=12,impaled=6,death=22,lash=8,draw=8,toss=9,inhale=10,**{"raise":10},plant=9,scatter=9))
sheet(sys.argv[2],'doctor',S,A,32)
