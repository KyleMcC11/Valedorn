"""The Ash Widow: a Sister who burned. python3 make_widow.py <art folder>  (after rig_sister.py and clean_sprites.py)"""
import sys,json,numpy as np
from PIL import Image
O=sys.argv[1]+'/'
j=json.load(open(O+'sister.json'));A=np.array(Image.open(O+'sister.png').convert('RGBA'));c=A[...,:3].astype(np.float32);L=c.mean(2,keepdims=True);fire=(c[...,2:]-c[...,:1]>70)&(c[...,1:2]>120)
o=np.concatenate([L*.82+14,L*.7+6,L*.7+8],2);bone=(c[...,:1]>c[...,2:]-6)&(L>110);o=np.where(bone,c*np.array([1.,.92,.8]),o);fl=np.concatenate([np.full_like(L,255),np.clip(L*1.05-20,60,235),np.clip(L*1.5-190,20,190)],2);o=np.where(fire,fl,o)
Image.fromarray(np.dstack([o.clip(0,255),A[...,3:]]).astype(np.uint8)).save(O+'widow.png');Image.open(O+'sister_n.png').save(O+'widow_n.png');json.dump(j,open(O+'widow.json','w'));print('widow')
