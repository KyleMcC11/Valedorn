import re,subprocess as sp
import sys,os
S=sys.argv[1].rstrip('/')+'/';Q=os.path.dirname(os.path.abspath(__file__))+'/../sound/'   # the folder with raw.avi and raw.log from tests/film_trailer
log=open(S+'raw.log').read();run=lambda c:sp.run(c,capture_output=True,text=True)
e=run(['ffmpeg','-i',S+'raw.avi','-vf','blackdetect=d=0.03:pic_th=0.995:pix_th=0.03','-an','-f','null','-']).stderr
black=[(round(float(a)*60),round(float(b)*60)) for a,b in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',e)]
n=int(float(run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',S+'raw.avi']).stdout.strip(',\n '))) 
M={k:float(v)*60 for k,v in re.findall(r'MARK (\w+) ([\d.]+)',log)}
drop=[]
for a,b in black:                       # leave a breath of black in the slow parts, none in the fast ones
    fast=M['drop']-2<a<M['quiet']-8 ; keep=0 if fast else 8
    if a<30 or b>n-30: continue
    if b-a>keep: drop.append((a,b-keep))
keep=[];p=0
for a,b in drop: keep.append((p,a));p=b
keep.append((p,n));T=lambda f:sum(max(0,min(b,f)-a) for a,b in keep)/60
print('black',black);dr=T(M['drop']);q=T(M['quiet']);ti=T(M['title']);end=T(n);print('drop %.2f quiet %.2f title %.2f end %.2f'%(dr,q,ti,end))
f=';'.join('[0:v]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS[v%d];[0:a]atrim=%.4f:%.4f,asetpts=PTS-STARTPTS[a%d]'%(a,b,i,a/60,b/60,i) for i,(a,b) in enumerate(keep))
f+=';'+''.join('[v%d][a%d]'%(i,i) for i in range(len(keep)))+'concat=n=%d:v=1:a=1[v][fx];[v]scale=1920:1080:flags=neighbor,format=yuv420p,fade=t=out:st=%.2f:d=0.5[vo];'%(len(keep),end-.5)
f+='[1:a]atrim=0:%.2f,afade=t=in:d=1.5,afade=t=out:st=%.2f:d=0.6,volume=0.8[m1];'%(dr+.2,dr-.4)
f+='[2:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,afade=t=out:st=%.2f:d=1.2,adelay=%d:all=1,volume=0.75[m2];'%(q-dr+1,q-dr-.2,dr*1000)
f+='[3:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=1.2,afade=t=out:st=%.2f:d=3,adelay=%d:all=1,volume=0.9[m3];'%(end-q,end-q-3,q*1000)
f+='[4:a]adelay=%d:all=1,volume=0.9[hit];'%(ti*1000)
f+='[fx]volume=0.8[f];[f][m1][m2][m3][hit]amix=inputs=5:normalize=0:duration=first,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[ao]'
r=run(['ffmpeg','-y','-loglevel','error','-i',S+'raw.avi','-i',Q+'music_chapel.ogg','-i',Q+'music_battle.ogg','-i',Q+'music_cradle.ogg','-i',Q+'shrine.wav','-filter_complex',f,'-map','[vo]','-map','[ao]','-c:v','libx264','-preset','slow','-crf','20','-r','60','-c:a','aac','-b:a','192k','-movflags','+faststart',S+'Valedorn_Trailer.mp4']);print(r.stderr[:500])
