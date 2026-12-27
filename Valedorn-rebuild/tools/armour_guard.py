"""The Iron Guard was the colour of bare skin. This turns his plate to cold iron with worn brass edges, and his cloak to dull ochre, so he is never mistaken for Caelen.
python3 armour_guard.py <art folder>   (run after rig_citadel.py; harmless to run twice)"""
import sys,colorsys,numpy as np
from PIL import Image
p=sys.argv[1]+'/guard.png';a=np.array(Image.open(p).convert('RGBA'));c=a[...,:3].astype(np.float32);m=a[...,3]>0
L=c@np.array([.35,.5,.15],np.float32);warm=(c[...,0]-c[...,2])>14
if (c[...,0]-c[...,2])[m&(L>95)].mean()<40: sys.exit()      # already done
def ramp(L,s,lo,hi): r=np.array([[int(q[i:i+2],16) for i in(0,2,4)] for q in s.split()],np.float32);return r[np.clip((L-lo)/(hi-lo)*(len(r)-1)+.5,0,len(r)-1).astype(int)]
plate=ramp(L,'121216 1f2026 2f3139 444750 5f626a 86857f b9ad8c',22,205);cloak=ramp(L,'120e0c 2a2012 48371a 6b5226 8f7238',14,84)
o=np.where(warm[...,None],plate,cloak);o=np.where((L<16)[...,None],c,o)
a[...,:3]=np.where(m[...,None],o,c).astype(np.uint8);Image.fromarray(a).save(p)
