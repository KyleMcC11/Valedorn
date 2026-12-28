"""Synthesises the sound set. python3 make_sounds.py <folder>"""
import sys,numpy as np,wave
from scipy.signal import butter,lfilter,fftconvolve
O=sys.argv[1];SR=22050;rng=np.random.default_rng(3)
def t(s): return np.arange(int(SR*s))/SR
def nz(n,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band');return lfilter(b,a,rng.normal(size=n))
def verb(x,s=1.4,m=.3): n=int(SR*s);ir=rng.normal(size=n)*np.exp(-np.arange(n)/SR*4.5/s*1.6);w=fftconvolve(np.r_[x,np.zeros(n)],ir);w=w[:len(x)+n];w/=abs(w).max()+1e-9;return np.r_[x,np.zeros(n)]*(1-m)+w*m*abs(x).max()
def out(n,x,g=.6): x=x/abs(x).max()*g;f=min(400,len(x)//4);x[-f:]*=np.linspace(1,0,f);w=wave.open(f'{O}/{n}.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes());w.close()
def bell(f,s,parts=((1,1),(2.0,.6),(2.4,.45),(3.0,.3),(4.2,.2),(5.4,.12))): q=t(s);return sum(a*np.sin(2*np.pi*f*r*q)*np.exp(-q*(1.2+r*.9)/s*2.4) for r,a in parts)
q=t(.18);out('slash',nz(len(q),1200,6000)*np.sin(np.pi*q/.18)**2,.35)
q=t(.3);out('heavy',nz(len(q),500,3500)*np.sin(np.pi*q/.3)**3,.45)
q=t(.22);out('hit',nz(len(q),200,2500)*np.exp(-q*28)+np.sin(2*np.pi*95*q*np.exp(-q*3))*np.exp(-q*18)*1.2,.6)
out('parry',verb(bell(1250,.5)+.4*bell(1790,.4)[:0].sum(),.8,.25),.5)
q=t(.12);out('jump',nz(len(q),300,1400)*np.exp(-q*30),.18)
q=t(.14);out('land',nz(len(q),80,500)*np.exp(-q*30),.4)
q=t(.3);out('dash',nz(len(q),700,3000)*np.sin(np.pi*q/.3)**2,.3)
q=t(.7);out('swap',verb(np.sin(2*np.pi*(180+500*q)*q)*np.sin(np.pi*q/.7)**2+.5*np.sin(2*np.pi*(272+740*q)*q)*np.sin(np.pi*q/.7)**2,1.2,.45),.35)
out('shrine',verb(bell(392,1.6)+np.r_[np.zeros(4000),bell(587,1.6)][:len(bell(392,1.6))],2,.4),.45)
out('relic',verb(sum(np.r_[np.zeros(int(k*SR*.16)),bell(f,1.6),np.zeros(int((3-k)*SR*.16))][:int(SR*2.0)] for k,f in enumerate((294,440,587,698))),2,.4),.5)
q=t(.5);out('break',nz(len(q),60,1200)*np.exp(-q*9)+.4*nz(len(q),1500,5000)*np.exp(-q*14),.7)
q=t(.35);out('hurt',nz(len(q),150,900)*np.exp(-q*12)+np.sin(2*np.pi*140*q*np.exp(-q*2))*np.exp(-q*10),.55)
q=t(.35);out('bolt',np.sin(2*np.pi*(900-1400*q)*q)*np.exp(-q*9)+.4*nz(len(q),1500,5000)*np.exp(-q*12),.3)
# ---- voices of their own
def voice(f,s,form=((620,90),(1100,120)),rough=.25,seed=1): q=t(s);n=len(q);ph=2*np.pi*np.cumsum(f(q/s))/SR;src=sum(np.sin(ph*k)/k for k in range(1,14))*(1+rough*np.sin(2*np.pi*31*q))+nz(n,300,4000)*rough;return sum(lfilter(*butter(2,[(a-b)/(SR/2),(a+b)/(SR/2)],'band'),src) for a,b in form)*np.sin(np.pi*np.clip(q/s,0,1))**.6
out('growl',voice(lambda u:70+26*np.sin(u*3.1),.5,((300,90),(720,140),(1500,300)),.9),.45)
out('wail',verb(voice(lambda u:430+190*np.sin(u*2.6)+9*np.sin(u*40),.95,((700,140),(1250,180),(2600,300)),.12),1.6,.45),.32)
q=t(.3);out('twang',np.sin(2*np.pi*(190-60*q)*q)*np.exp(-q*16)+.5*np.sin(2*np.pi*395*q)*np.exp(-q*22)+nz(len(q),1500,6000)*np.exp(-q*45),.45)
out('groan',voice(lambda u:112-34*u,.6,((420,90),(860,120)),.5),.34)
out('gasp',nz(len(t(.45)),700,3200)*np.sin(np.pi*np.clip(t(.45)/.45,0,1))**2,.22)
q=t(.35);out('clank',sum(np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,d in((523,14),(1310,20),(2210,28),(3470,34)))+nz(len(q),800,5000)*np.exp(-q*40),.34)
out('wick',verb(bell(784,.7)+.6*bell(1175,.6)[:0].sum(),1.0,.4),.35)
