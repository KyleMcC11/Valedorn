"""Run from the project folder: every ledge you can stand on must be painted where the tiles hold you. (The Tree of Vows reads 0.85: its boughs taper.)"""
import glob,json,numpy as np
from PIL import Image
bad=n=0
for r in open('data/rooms.txt').read().split('\n@ ')[1:]:
    L=r.split('\n');key=L[0].split('|')[0].strip().lower().replace(' ','_')
    try:a=np.array(Image.open(f'art/room_{key}_front.png').convert('RGBA'))[...,3]>0
    except FileNotFoundError: continue
    n+=1
    for y,l in enumerate(x for x in L[1:] if x and x[0]!='+'):
        x=0
        while x<len(l):
            c=l[x]
            if c!='=' : x+=1;continue
            e=x
            while e<len(l) and l[e]==c:e+=1
            g=a[y*20+1:y*20+6,x*20+3:e*20-3].mean()
            if g<.9: bad+=1;print(key,x*20,e*20,y*20,round(g,2))
            x=e
print(n,'rooms, badly painted ledges:',bad)
