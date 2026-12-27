"""Standing still, but alive: breathing, being wounded, and a private gesture each. Used by convert_art.py."""
from rig import *
def caelen(src,k=1.,head_on=True):
    P=load(src+'/caelen-cels.png',(42,0,249,309));HEAD=[(106,6),(152,6),(153,54),(140,50),(124,46),(108,40),(102,24)]
    ARM=[(80,92),(92,88),(109,98),(108,128),(103,150),(120,150),(118,164),(192,264),(180,266),(108,186),(94,186),(84,178),(94,166),(86,158),(72,152),(68,136),(82,134),(78,108)]
    head,arm=cut(P,HEAD),cut(P,ARM);body=without(P,[HEAD,ARM],[[(76,90),(108,90),(108,190),(76,190)],[(104,160),(130,160),(150,200),(150,240),(104,196)],[(104,38),(136,46),(138,56),(104,56)]]);y,x=grid(P)
    # where the blade crossed open air between the legs, nothing is left behind
    gap=mask(P.shape,[(120,212),(132,212),(134,262),(112,262),(108,240)])>0;body[gap&(mask(P.shape,ARM)>0)]=0
    S=Stage(round(176*k),round(112*k),.1914*k,(80*k,94*k),(124,303));cape=np.clip((86-x)/60,0,1)*ss(70,240,y)+np.clip((x-100)/30,0,1)*0
    def pose(b=0,h=0,a=0,lift=0,ph=0,amp=7,gust=0,lean=0,sink=0,el=0,fwd=0):
        C=S.new();up=ss(170,70,y)*b;B=T(0,sink)@R(lean,(124,190));fy=-up-(np.where(y>170,(np.minimum(y,303)-170)/133*sink,0) if sink else 0)
        fx=(amp*np.sin(ph-y/34.)+gust)*cape;S.put(C,warp(body,fx,fy),B);q=S.o@B@T(0,-b)@R(h,(126,50))@np.array([126,40,1]);S.points.append([q[0]*S.s,q[1]*S.s])
        if show: S.put(C,head,B@T(0,-b)@R(h,(126,50)))
        S.put(C,arm,B@T(fwd,-b*.8-lift)@R(a,(95,100)));return C
    show=head_on
    f=lambda i,n,o=0:sin(i/n*2*pi+o)
    idle=[pose(b=1.5+3.6*f(i,12),h=-1.5*f(i,12,-.8),a=1.6*f(i,12,-.7),ph=i/12*2*pi,gust=5*f(i,12,-1.4)) for i in range(12)]
    tired=[pose(b=2+6*f(i,10),h=-14-4*f(i,10,-.7),a=-7+3*f(i,10,-.7),lean=-9,sink=13+2*f(i,10),ph=i/10*2*pi,amp=5) for i in range(10)]
    g=[]   # the salute: blade before the visor, head bowed, then down again
    for i in range(28):
        u=ss(0,8,i)*(1-ss(19,27,i));v=ss(3,10,i)*(1-ss(17,24,i));g.append(pose(b=2+2.5*f(i,14),h=-13*v,a=138*u,lift=16*u,fwd=14*u,ph=i/14*2*pi,gust=4*f(i,14,-1)))
    return S,idle,tired,g
def elara(src):
    P=load(src+'/elara-cels.png',(60,0,253,305));HEAD=[(80,24),(94,8),(116,6),(130,18),(128,42),(116,52),(98,44),(86,40)];BRAID=[(80,34),(98,42),(92,62),(76,92),(64,122),(50,140),(46,158),(24,160),(26,132),(46,112),(58,72),(72,48)]
    PALM=[(126,94),(144,90),(150,88),(168,78),(168,92),(148,104),(130,106)];FLAME=[(138,46),(168,46),(168,82),(152,92),(142,88)]
    head,braid,palm,flame=cut(P,HEAD),cut(P,BRAID),cut(P,PALM),cut(P,FLAME);body=without(P,[HEAD,BRAID,PALM,FLAME],[[(94,38),(116,44),(116,56),(94,56)],[(82,48),(100,48),(92,72),(82,80)]]);y,x=grid(P)
    S=Stage(176,112,.1905,(80,94),(99,293));coat=np.clip((104-x)/70,0,1)*ss(130,270,y);tail=ss(40,158,y)
    def pose(b=0,h=0,arm=0,fire=1.,rise=0,ph=0,amp=6,lean=0,sink=0,gust=0,toss=0):
        C=S.new();B=T(0,sink)@R(lean,(99,180));fy=-ss(160,60,y)*b-(np.where(y>160,(np.minimum(y,293)-160)/133*sink,0) if sink else 0)
        S.put(C,warp(braid,(7*np.sin(ph-y/30.)+gust)*tail,0),B@T(0,-b)@R(h*.5,(92,44)));S.put(C,warp(body,(amp*np.sin(ph-y/36.)+gust)*coat,fy),B);S.put(C,head,B@T(0,-b)@R(h,(106,48)))
        A=B@T(0,-b*.8)@R(arm,(128,100));S.put(C,palm,A);q=A@np.array([153,86,1]);fl=warp(flame,3.5*np.sin(ph*2-y/9.)*ss(84,50,y),0);S.put(C,fl,T(q[0]-153,q[1]-86-toss)@Z(fire*(1+.07*sin(ph*3+1)),(153,86),fire*(1+.13*sin(ph*2))));return C
    f=lambda i,n,o=0:sin(i/n*2*pi+o)
    idle=[pose(b=1.2+3*f(i,12),h=1.5*f(i,12,-.8),arm=2.5*f(i,12,-.6),ph=i/12*2*pi,gust=3*f(i,12,-1.2)) for i in range(12)]
    tired=[pose(b=1.5+5*f(i,10),h=-15-4*f(i,10,-.7),arm=-12+3*f(i,10),fire=.6,lean=-9,sink=13+2*f(i,10),ph=i/10*2*pi,amp=4) for i in range(10)]
    g=[]   # she lifts the flame, lets it leap, and catches it
    for i in range(28):
        u=ss(0,7,i)*(1-ss(20,27,i));j=np.clip((i-9)/8,0,1);g.append(pose(b=2+2*f(i,14),h=(-8+20*sin(pi*j))*u,arm=16*u-9*sin(pi*np.clip((i-7)/3,0,1)),fire=1+.35*u+.25*sin(pi*j),toss=66*sin(pi*j),ph=i/7*2*pi,gust=3*f(i,14)))
    return S,idle,tired,g
