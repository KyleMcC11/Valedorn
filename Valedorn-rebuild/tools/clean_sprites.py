"""Last pass over figures and props: stray pixels merged, steel cooled, colours deepened. python3 clean_sprites.py <art folder>"""
import sys,numpy as np,cv2
from PIL import Image
O=sys.argv[1]+'/'
def clean(n,cool=0,sat=1.2,con=1.12,colors=22):
    a=np.array(Image.open(O+n+'.png').convert('RGBA'));m=a[...,3]>128;c=a[...,:3].astype(np.float32);g=c.mean(2,keepdims=True)
    k=np.clip(1-(c.max(2,keepdims=True)-c.min(2,keepdims=True))/60,0,1)*cool;c=g+(c-g)*sat;c=c*(1-k)+c*np.array([.86,1.02,1.1])*k;c=np.clip((c-70)*con+(74 if con>1 else 62),0,255)
    p=c[m].astype(np.uint8)[None];pal=np.array(Image.fromarray(p).quantize(colors,method=0,kmeans=3).getpalette()[:colors*3],np.float32).reshape(-1,3)
    i=((c[:,:,None]-pal[None,None])**2*np.array([1,1.4,.8])).sum(3).argmin(2)
    for _ in range(2):
        same=sum(((np.roll(i,(y,x),(0,1))==i)&np.roll(m,(y,x),(0,1))) for y in(-1,0,1) for x in(-1,0,1) if x or y)
        v=np.stack([cv2.boxFilter(((i==j)&m).astype(np.float32),-1,(3,3),normalize=False) for j in range(colors)]).argmax(0);i=np.where((same==0)&m,v,i)
    Image.fromarray(np.dstack([pal[i],m*255]).clip(0,255).astype(np.uint8)).save(O+n+'.png')
clean('caelen',.9,1.18,.98,26);clean('elara',0,1.2,1.0,48);clean('pilgrim',0,1.15,1.12,22);clean('sister',.2,1.2,1.15,20);clean('doctor',0,1.25,1.2,22)
clean('plank',0,.62,1.05,10);clean('plank_gold',0,.6,1.1,10);clean('plank_ice',0,.6,1.1,10)
for n in('shrine','leaves','grave','pedestal','column'): clean(n,0,1.05,1.08,14)
