"""Composes and plays the four pieces of music: plucked guitar in the Phrygian mode, choir, organ, bells and drums, all synthesised.
python3 make_music.py <sound folder>   (needs ffmpeg). Each piece is wrapped round on itself so that it loops without a seam."""
import sys,subprocess,numpy as np
from scipy.signal import butter,lfilter,fftconvolve
O=sys.argv[1];SR=32000;rng=np.random.default_rng(4);hz=lambda n:440*2**((n-69)/12)
def filt(x,lo,hi): b,a=butter(2,[lo/(SR/2),min(hi/(SR/2),.99)],'band');return lfilter(b,a,x)
def pluck(n,s=2.6,bright=.5):
    """a struck string: a burst of noise that circles a delay line and softens"""
    f=hz(n);d=int(round(SR/f-.5));e=rng.uniform(-1,1,d);k=np.array([bright,1-bright]);e=np.convolve(np.r_[e,e[:1]],k,'valid');e-=e.mean();N=int(SR*s)
    a=np.zeros(d+2);loss=.996 if n<60 else .9935;a[0]=1;a[d]=-loss*.5;a[d+1]=-loss*.5;x=np.zeros(N);x[:d]=e;y=lfilter([1.],a,x);y=np.interp(np.arange(N)*f*(d+.5)/SR,np.arange(N),y,right=0);y[-800:]*=np.linspace(1,0,800);return y*.5
def choir(n,s,vowel=(620,1050,2500)):
    q=np.arange(int(SR*s))/SR;x=0
    for det in(-.09,-.03,.04,.1): f=hz(n+det);ph=2*np.pi*f*q+.35*np.sin(2*np.pi*(4.6+det*3)*q+det*40);x=x+sum(np.sin(ph*k+det*k)/k for k in range(1,int(min(18,SR/2.2/f))))
    y=sum(filt(x,v*.82,v*1.2)*g for v,g in zip(vowel,(1,.55,.16)))+.12*x;env=np.minimum(1,np.minimum(q/1.3,(s-q)/1.5)).clip(0,1);return y*env*.22
def organ(n,s): q=np.arange(int(SR*s))/SR;f=hz(n);env=np.minimum(1,np.minimum(q/.25,(s-q)/.5)).clip(0,1);return sum(a*np.sin(2*np.pi*f*k*q+k) for k,a in((.5,.5),(1,1),(2,.5),(3,.22),(4,.18),(6,.07)))*env*.22
def bell(n,s=6): q=np.arange(int(SR*s))/SR;f=hz(n);return sum(a*np.sin(2*np.pi*f*r*q)*np.exp(-q*d) for r,a,d in((.5,.5,.6),(1,1,.9),(1.19,.5,1.1),(1.5,.3,1.5),(2,.5,1.8),(2.74,.25,2.6),(3.76,.12,4)))*.35
def drum(f=62,s=.9,snap=.25): q=np.arange(int(SR*s))/SR;return np.sin(2*np.pi*f*q*(1+.6*np.exp(-q*22)))*np.exp(-q*6.5)+snap*filt(rng.normal(size=len(q)),300,2500)*np.exp(-q*34)
def low(n,s): q=np.arange(int(SR*s))/SR;f=hz(n);env=np.minimum(1,np.minimum(q/.03,(s-q)/.12)).clip(0,1);return filt(sum(np.sin(2*np.pi*f*k*q+k*k)/k for k in range(1,14)),60,900)*env*.4
class Piece:
    def __init__(s,beats,bpm): s.b=60/bpm;s.n=int(beats*s.b*SR);s.x=np.zeros((2,s.n))
    def put(s,beat,y,g=1.,pan=0.):
        i=(int(beat*s.b*SR)+np.arange(len(y)))%s.n
        for c,k in((0,np.cos((pan+1)*np.pi/4)),(1,np.sin((pan+1)*np.pi/4))): np.add.at(s.x[c],i,y*g*k)
    def save(s,name,wet=.32,size=3.2,peak=.72):
        out=[]
        for c in range(2):
            n=int(SR*size);q=np.arange(n)/SR;ir=filt(rng.normal(size=n)*np.exp(-q*4.2/size*1.5),140,5200);ir/=np.sqrt((ir**2).sum());w=fftconvolve(s.x[c],ir);r=np.zeros(s.n);np.add.at(r,np.arange(len(w))%s.n,w);out.append(s.x[c]*(1-wet)+r*wet)
        x=np.array(out);x=np.tanh(x/np.percentile(abs(x),99.7)*.9);x*=peak/abs(x).max()
        raw=(x.T*32767).astype('<i2').tobytes();subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-c:a','libvorbis','-q:a','3',f'{O}/music_{name}.ogg'],input=raw,check=True)
        print(name,round(s.n/SR,1),'s  rms',round(float(np.sqrt((x**2).mean())),3),' seam',round(float(abs(x[:,0]-x[:,-1]).max()),4))
E,F,G,A,B,C,D=52,53,55,57,59,60,62
CH=dict(E=(40,47,52,56,59),Em=(40,47,52,55,59),F=(41,48,53,57,60),G=(43,50,55,59,62),Am=(45,52,57,60,64),Dm=(38,50,57,62,65),C=(36,48,55,60,64))
# ---- chapel: a slow guitar, a voice behind it
p=Piece(64,66)
for i,c in enumerate(('Am','G','F','E','Am','Dm','F','E','Am','G','F','E','Dm','Am','F','E')):
    n=CH[c];b=i*4
    for k,j in enumerate((0,2,3,4,3,2,3,1)): p.put(b+k*.5+rng.uniform(-.012,.012),pluck(n[j],2.8,.55),.42 if k else .6,-.25)
    if i%2==0: p.put(b,choir(n[2],8.6*.92),.36,.3);p.put(b,choir(n[3]-12 if n[3]>57 else n[3],8.6*.92),.3,-.4)
tune=((16,76,1.5),(17.5,77,.5),(18,76,1),(19,74,1),(20,74,1.5),(21.5,72,.5),(22,71,2),(24,72,1),(25,71,.5),(25.5,69,.5),(26,69,2),(28,68,3),(48,74,1.5),(49.5,76,.5),(50,77,2),(52,76,1),(53,72,1),(54,69,2),(56,69,.5),(56.5,72,.5),(57,71,1),(58,69,.5),(58.5,68,.25),(58.75,69,.25),(59,68,1),(60,64,3))
for b,n,l in tune: p.put(b,pluck(n,3,.7),.55,.18)
for b in(0,32): p.put(b,bell(57),.22,.5)
p.save('chapel')
# ---- the fields: a harvest song, slowed until it is a lament
p=Piece(48,58)
for i,c in enumerate(('Dm','Am','F','C','Dm','Am','E','E','F','C','Dm','E')):
    n=CH[c];b=i*4
    for k,j in enumerate((0,3,2,4,3,2)): p.put(b+k*2/3+rng.uniform(-.015,.015),pluck(n[j]+(12 if n[j]<45 else 0),3,.45),.5 if k else .62,-.3)
    if i%2==0: p.put(b,choir(n[1],8*p.b+1),.34,.35);p.put(b,low(n[0]-(12 if n[0]>43 else 0),8*p.b),.2)
for b,n in((8,77),(9.33,76),(10.67,72),(12,76),(13.33,74),(14.67,72),(16,69),(20,72),(21.33,71),(22.67,69),(24,68),(28,71),(29.33,68),(30.67,64),(32,69),(33.33,72),(34.67,77),(36,76),(40,74),(41.33,72),(42.67,71),(44,68)): p.put(b,pluck(n,3.4,.62),.55,.22);p.put(b+.06,pluck(n-12,3,.4),.2,-.1)
for b in(0,24): p.put(b,bell(50,8),.2,.5)
p.save('fields',.42,4)
# ---- depths: almost nothing. A low choir, drops of string, a far bell
p=Piece(48,46)
for i,(a,b) in enumerate(((40,47),(41,48),(40,47),(38,45),(41,48),(40,47))): p.put(i*8,choir(a,14,(380,800,2300)),.75,-.3);p.put(i*8+1,choir(b,13,(380,800,2300)),.5,.35);p.put(i*8,organ(a-12,10.6),.55)
for b,n in((3,64),(3.5,65),(4,64),(11,67),(11.5,65),(12,64),(19,71),(19.66,69),(20.33,68),(21,64),(30,65),(30.5,64),(31,62),(38,69),(38.5,68),(39,65),(39.5,64),(45,59),(46,64)): p.put(b,pluck(n,4,.4),.5,rng.uniform(-.6,.6))
for b in(7,23,35): p.put(b,bell(52,8),.26,.6)
w=filt(rng.normal(size=p.n*2),90,420);k=SR*2;q=w[:p.n].copy();q[:k]=q[:k]*np.linspace(0,1,k)+w[p.n:p.n+k]*np.linspace(1,0,k);p.x+=q*.05*(1+.5*np.sin(np.arange(p.n)/p.n*2*np.pi*3))
p.save('depths',.45,4.5,.66)
# ---- citadel: a slow march
p=Piece(64,84)
for bar in range(16):
    c=('Em','Em','F','Em','G','F','Em','Em','Am','G','F','E','Am','F','E','E')[bar];n=CH[c];b=bar*4
    for k,g in((0,1),(1.5,.45),(2,.8),(3.5,.5)): p.put(b+k,drum(58,.9),g*.75)
    for k in(1,3): p.put(b+k,drum(150,.35,.7),.24,.3)
    p.put(b,low(n[0]-(12 if n[0]>43 else 0),4*p.b),.55);p.put(b,organ(n[1],4*p.b),.28,-.3);p.put(b,choir(n[2],4*p.b+.8),.42,.3);p.put(b,choir(n[4]-12,4*p.b+.8),.36,-.3)
    if bar%4==3:
        for k,j in enumerate((4,3,2,3,2,1,2,0)): p.put(b+k*.5,pluck(n[j]+12,1.8,.75),.5,.2)
    if bar%8==0: p.put(b,bell(52,7),.3)
p.save('citadel',.26,2.6)
# ---- battle: the same mode, running
p=Piece(96,138)
run={'Em':(52,55,59,55,64,59,55,59),'F':(53,57,60,57,65,60,57,60),'G':(55,59,62,59,67,62,59,62),'Am':(57,60,64,60,69,64,60,64),'E':(52,56,59,56,64,59,56,59),'Dm':(50,57,62,57,65,62,57,62)}
for bar in range(24):
    c=('Em','Em','F','F','Em','Em','G','F','Am','Am','G','G','F','F','E','E','Dm','Dm','Am','Am','F','G','F','E')[bar];b=bar*4
    for k in range(8): p.put(b+k*.5,pluck(run[c][k],.9,.8),.62 if k%4==0 else .42,-.3);p.put(b+k*.5,low(CH[c][0],.45*p.b),.5 if k%2==0 else .34)
    for k,g in((0,1),(.75,.5),(1.5,.8),(2.5,.9),(3.25,.5)): p.put(b+k,drum(64,.6),g*.8)
    for k in(1,3): p.put(b+k,drum(170,.3,1.),.4,.2)
    if bar%2==0: p.put(b,choir(CH[c][3],8*p.b+.7),.62,.35);p.put(b,choir(CH[c][4],8*p.b+.7),.55,-.35);p.put(b,organ(CH[c][0],8*p.b),.34)
    if bar in(7,15,23):
        for k in range(8): p.put(b+2+k*.25,pluck((77,76,74,72,71,69,68,64)[k],1.2,.85),.6,.3)
for b,n,l in((32,76,0),(33,77,0),(34,76,0),(36,79,0),(38,77,0),(40,74,0),(42,72,0),(44,71,0),(64,77,0),(66,76,0),(68,74,0),(70,72,0),(72,76,0),(74,72,0),(76,71,0),(78,69,0)): p.put(b,pluck(n,1.8,.85),.7,.15)
p.save('battle',.2,1.8,.78)
# ---- silence: two voices that never quite meet, and long rests between
p=Piece(48,44)
for i,(a,b) in enumerate(((45,52),(41,53),(40,52),(45,57),(38,53),(40,52))): p.put(i*8,choir(a,15,(420,900,2400)),.6,-.35);p.put(i*8+4,choir(b+12,9,(420,900,2400)),.2,.4)
for b,n in((2,76),(3,72),(4.5,71),(12,69),(13,71),(14.5,64),(22,77),(23,76),(24.5,72),(33,69),(34,72),(35.5,76),(43,71),(44,68),(45.5,64)): p.put(b,pluck(n,5,.35),.42,-.1);p.put(b+.75,pluck(n-12,5,.3),.16,.5)
p.save('silence',.62,6.5,.5)
# ---- cradle: her lullaby, on a music box, over a floor that is not quite steady
p=Piece(72,66)
for i,c in enumerate(('Am','F','Dm','E','Am','G','F','E')*3):
    b=i*3;n=CH[c];p.put(b,low(n[0]-(12 if n[0]>43 else 0),3*p.b),.34)
    if i%2==0: p.put(b,choir(n[1]-12,6*p.b+1.2,(380,800,2300)),.46,-.35);p.put(b,choir(n[3]-12,6*p.b+1.2,(420,900,2400)),.32,.35)
    if i>=8:
        for k in(1,2): p.put(b+k,pluck(n[1+k]+12,1.4,.5),.17,.35)
for r in range(3):
    for b,n in((0,76),(2,72),(3,77),(5,72),(6,74),(8,69),(9,71),(12,76),(14,72),(15,74),(17,71),(18,72),(20,69),(21,68)): p.put(r*24+b,pluck(n+12 if r==1 else n,3.2,.62),.5,-.12);r==2 and p.put(r*24+b+.5,pluck(n-12,3.,.4),.26,.4)
for b in(0,24,48): p.put(b,bell(45,8),.24,.5)
p.save('cradle',.5,5.,.6)
