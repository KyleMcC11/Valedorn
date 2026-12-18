// Offline pixel animation generator. Node.js, no dependencies.
const fs=require('fs'),z=require('zlib')
const W=128,H=112,frames=[8,12,4,4,4,8,12,6,8,5,14,10,8],width=W*14,height=H*frames.length
const {sin,cos,PI,round,abs,min,max,sqrt,atan2}=Math, TAU=2*PI
const dark='151621',brass='90684a',gold='d0ab76',bone='dfd3b9',blue='8eb4c7'
function detail(point,dx,dy,rows){
 let pal={'0':dark,'1':plate[0],'2':plate[1],'3':plate[2],'4':plate[3],'5':bone,a:brass,b:gold,c:cloth[0],d:cloth[1],e:cloth[2],f:cloth[3],g:'74494a',h:'b88068',i:'deb18a',j:'968589',k:'b9ad9f'}
 rows.forEach((row,j)=>[...row].forEach((v,i)=>{if(pal[v])dot(point[0]+dx+i,point[1]+dy+j,pal[v])}))
}
let data,ox,oy,el,cloth,plate
function dot(x,y,c){if(stage==0)c=dark;else if(stage==1)c=blocks[part];x=round(x)+64;y=round(y)+91;if(x<0||x>=W||y<0||y>=H)return;data.writeUInt32BE(parseInt(c+'ff',16),(oy+y)*(width*4+1)+1+(ox+x)*4)}
function blob(x,y,a,b,c){for(let j=-b;j<=b;j++){let h=round(a*sqrt(1-(j/b)**2));for(let i=-h;i<=h;i++)dot(x+i,y+j,c)}}
function line(a,b,c,r=0){let dx=b[0]-a[0],dy=b[1]-a[1],n=max(1,Math.ceil(Math.hypot(dx,dy)));for(let i=0;i<=n;i++){let x=a[0]+dx*i/n,y=a[1]+dy*i/n;if(r)blob(x,y,r,r,c);else dot(x,y,c)}}
const add=([x,y],u,v)=>[x+u,y+v], ray=([x,y],ang,len)=>[x+cos(ang)*len,y+sin(ang)*len]
function joint(a,b,l,sign){
 let dist=Math.hypot(a[1]-b[1],a[0]-b[0]),ang=atan2(b[1]-a[1],b[0]-a[0])
 return ray([(a[0]+b[0])/2,(a[1]+b[1])/2],ang+sign*PI/2,sqrt(max(0,l*l-dist**2/4)))
}
let stage=2,part=0
const blocks=['ce4938','863669','f2ab31','49bfa0','3475b6','accc51','e183af','ad82d9','c5e8ef']
function segment(a,b,ra,rb,pal){
 const len=Math.hypot(b[0]-a[0],b[1]-a[1]),ang=atan2(b[1]-a[1],b[0]-a[0])
 for(let j=0;j<=len;j+=.35){
  let u=j/len,w=ra+(rb-ra)*u
  for(let i=-w;i<=w;i+=.45){
   let d=(i/w+1)*.5,idx=d<.13?0:d<.31?3:d<.55?2:d<.85?1:0
   if(u<.08||u>.94)idx=0
   dot(...ray(ray(a,ang,j),ang+PI/2,i),pal[idx])
  }
 }
}
function pose(s,f){
 const t=f/(frames[s]-1),loop=f/frames[s]*TAU,run=s==1,air=s==2||s==3,atk=s==5||s==6
 const metal=[dark,...plate],leather=[dark,'32212d','503042','74465a'],silk=[dark,...cloth]
 const bend=[0,2,0,1,6,2,5,2,12,4,21,5,0][s]
 const press=atk?sin(PI*t)**3:0, crouch=run?[1,2,1,0,-1,-1][f%6]:s==10?round(21*min(1,1.3*t)):round(bend*sin(PI*t))
 let hip=[round(4*press),-28+crouch]
 let body=add(hip,run?5:s==8?9:s==10?round(t*10):s==9?-4:1+round(press*6),-17+(s==0&&f>=3&&f<6?-1:0)+round(crouch*.32))
 let head=add(body,2,-6)
 const near=add(body,el?-3:-6,1),far=add(body,el?4:6,2)
 let h1=add(near,-4,18),h2=add(far,4,16),angle=2.66
 if(run){h1=add(near,-10+round(5*cos(loop)),11);h2=add(far,7-round(5*cos(loop)),10);angle=2.92+.12*sin(loop)}
 if(air){h1=add(near,-9,11);h2=add(far,8,s==2?0:7);angle=s==2?2.5:2.91}
 if(s==5||s==6){
  const key=s==5?[[-10,17,155],[-13,10,193],[-10,0,230],[3,-4,290],[16,4,0],[18,8,21],[11,11,36],[5,13,52]]:
   [[-10,17,155],[-14,8,185],[-12,0,216],[-8,-6,230],[-4,-8,243],[-3,-9,249],[1,-9,265],[9,-5,307],[16,4,0],[15,13,30],[11,15,36],[6,14,55]]
  let [xx,yy,deg]=key[f];h1=add(body,xx,yy);angle=deg*PI/180
  if(el&&s==5){h1=add(body,-4+round(21*press),10-round(4*press));angle=.22-.28*press}
  if(s==6)h2=ray(h1,angle,-4)
 }
 if(s==7){h1=add(body,7,10);angle=-1.22}
 if(s==8){h1=add(body,-13,7);angle=3.28}
 if(s==9||s==10){h1=add(body,-10,9);angle=PI-.13}
 if(s==11){h1=add(body,-13,11);h2=add(body,15,6)}
 if(el&&!run&&!air&&s!=6)h2=add(far,8,4+round(sin(loop)))
 if(el){
   if([0,1,2,3,4,11].includes(s)){
    h1=add(body,run?8+round(2*cos(loop)):6,17+round(sin(loop)))
    angle=run?.37+.08*sin(loop):air?.51:.685
   }
   if(![6,10,12].includes(s))h2=add(body,15,2+round(sin(loop)))
   if(s==5)angle=[.65,.46,.18,.02,0,.04,.33,.58][f]
  }
 if(s==12){h1=[-9,-51+round(6*sin(loop))];h2=[9,-51-round(6*sin(loop))]}
 // Split mantle with two separate trailing lengths
 part=5
 if(el){
  // Separate heavy outer mantle, wind-torn lining and narrow silk tails.
  for(let k=0;k<3;k++){
   let len=[36,31,26][k]+(run?7:0)
   for(let j=0;j<len;j++){
    let u=j/len,xx=body[0]-3-j
    let yy=round(body[1]+u*([32,39,38][k]-(run?18:air?11:0))-2+sin(8*u-loop)*u*2.6)
    let w=round((1-u)*(14-k*3)+sin(PI*u)*6)
    for(let h=0;h<=w;h++){
     let shade=h==0?cloth[2]:h<=w*.22?cloth[1]:h<w*.58?cloth[0]:h<w*.8?'241c2b':dark
     if(k==1&&h<2)shade=h==0?'ae6c5c':'6c354b'
     if(yy+h<-1&&j<len-1-2*sin(h*1.8))dot(xx,yy+h,shade)
    }
   }
  }
 }
 if(!el)for(let strand of [1,0]){
  let n=strand?22:29
  for(let j=0;j<n;j++){
   let u=j/n,xx=body[0]-3-j,yy=round(body[1]-3+u*(strand?8:-4)+u*2*sin(loop-u*7)+(run?-u*4:0)+sin(j*.31)*1.4)
   let l=round((1-u)*(strand?6:8)+1.5*sin(PI*u))
   for(let i=0;i<=l;i++)dot(xx,yy+i,i==0?cloth[2]:i==l?cloth[0]:i<l*.5?cloth[1]:cloth[0])
  }
 }
 // Offset knees, supporting foot and free leg
 for(let side of [1,-1]){
  part=side>0?1:0
  let foot=[side*(el?9:12),-3],knee=[side*(el?6:9)+1,-16+round(crouch*.5)]
  if(run){
   let poses=[[12,-3,10,-15],[7,-3,10,-15],[1,-3,7,-14],[-6,-3,4,-16],[-12,-5,0,-16],[-14,-10,-2,-17],[-14,-15,-2,-19],[-10,-17,2,-19],[-4,-15,7,-20],[3,-12,11,-21],[10,-9,12,-21],[14,-6,12,-18]]
   let [x,y,k,l]=poses[(f+(side>0?0:6))%12];foot=[x,y];knee=[k,l]
  }else if(air){foot=side>0?[8,-11]:[-10,-4];knee=side>0?[13,-22]:[-2,-16]}
  else if(s==10){knee=[side*10,-16+round(14*t)];foot=[side*13,-3]}
  else if(s==8||atk){foot=[side*15,-3];knee=[side*9+round(press*7),-15+round(crouch*.5)]}
  if(s==12){foot=[side*6,-9+round(side*6*sin(loop))];knee=[side*9,-19+round(side*4*sin(loop))]}
  segment(add(hip,side*3,0),knee,4.2,2.6,leather)
  segment(knee,foot,3.4,2.0,el?leather:metal)
  if(el)detail(knee,-3,-2,['.0cca0','1cdda10','1ccdc10','.01010']);else detail(knee,-3,-2,['.012310','0124430','0123310','.01110','..0a20'])
  detail(foot,-2,-2,['01230','011a0','012210','01112330','00000000'])
  if(!run&&!air&&side<0)detail(foot,-5,1,['.023210','0000000'])
 }
 // Back arm
 part=4
 let e2=add(far,4,8)
 if(el)e2=add(far,4,10)
 if(s==6)e2=joint(far,h2,10,-1)
 if(s==12)e2=add(far,5,-3)
 segment(far,e2,3.8,2.4,leather);segment(e2,h2,2.8,1.8,metal)
 detail(far,-2,-3,['.01330','0134430','1233210','011110'])
 detail(h2,-2,-1,['01a20','01210','.010'])
 if(el&&s!=12&&s!=6&&s!=10){
  part=8
  let fire=add(h2,2,-7)
  line(add(h2,-1,0),add(h2,4,-1),'d3a180')
  for(let j=0;j<8;j++){
   let yy=fire[1]+3-j,xx=fire[0]+round(sin(j*.86-loop)*j*.27)
   let w=[1,2,3,2,2,1,1,0][j]
   for(let i=-w;i<=w;i++)dot(xx+i,yy,abs(i)==w?'468bde':j<4?'d4faff':'7ccfff')
  }
  dot(fire[0]+sin(loop)*3,fire[1]-6,'8defff')
  dot(fire[0]-4,fire[1]-2+cos(loop)*2,'72d3ff')
 }
  part=2
 // Waist, breastplate and angled belt
 if(!el){
 segment(body,hip,7,4.8,metal)
 detail(hip,-7,-5,['.0a1111122310','.011aa112aa10','.01d11abb1100','01dc001a1dc10','0dc101221cd10','0c01123421cd0','.002123210cc0','..0112310..d0','...01110...d','....010'])
 for(let j=0;j<(el?17:10);j++){
  let pos=add(hip,-3-j*.82,j*.86)
  line(pos,add(pos,-(el?6:2),2),cloth[1],1);dot(...pos,cloth[3])
 }
 detail(body,-6,-2,['.000011111110','01233111233210','01344312344430','01234533455330','01233422343210','.012231223210','.01112111210','..011000110','..01a123210','..00111110'])
 part=5
 detail(body,-8,-4,['.ceeddddcccdde0','deffeedccdeed0','eddcceeeedda0','cccdddddccb0','..ccc0000ab0','.........a0'])
 }else{
  part=2
  segment(body,hip,5,4.5,silk)
  detail(body,-6,-3,['..011122210','.1cdeeeeeda0','1cdedddabdc0','ccddccabaed0','cddccca1bdd0','ccdc1abacdd0','.ccd1aaddc0','..ccabdec0','..1aa1dc10','..da1edc10','..cdedcca0','..cddccab0','..ccaaabb0','..aaabcc10'])
  // Embroidered robe panels leave the moving boots exposed.
  for(let j=0;j<min(30,-hip[1]+2);j++){
   let u=j/30, drift=round(-u*(run?14:5)+sin(loop-4*u)*u*2)
   for(let k=-round(5+10*u);k<=round(4+6*u);k++){
    let yy=hip[1]-3+j
    let a=(k+3)/(1+u)
    if(yy>=-1||j>26+2*sin(a*1.2)||j>11&&k>2&&k<2+u*3)continue
    let shade=cos(a*1.75)>.35?cloth[1]:cloth[0]
    if(k==2||k==-4-round(u*3))shade=brass
    if(k==1||k==-3-round(u*3))shade=cloth[2]
    if(j==24+round(sin(a*1.2)*2))shade=brass
    if(j>21&&k%5==0)shade=dark
    dot(hip[0]+drift+k,yy,shade)
   }
  }
  detail(hip,-6,-5,['.0011122aaa0','01aaaba1110','1aa11211cc0','011a210cc0','01aa110cc0','011110'])
 }
 part=6
 if(el) {
  detail(head,-5,-5,['...1jkkk0','..jk5555k0','.jk55kkjki0','1k5kkjhiii0','jk4kjghggh0','jk4jjghiihh','1jkjj1ghig','11jkj1ghh0','..1j10gg0','...01c10'])
 }else{
   detail(head,-4,-4,['..012310','.01345430','012334421','012a122340','0110000000','012112a30','.01112120','..011120'])
  // A broken bronze circlet behind the visor
  detail(head,-6,-8,['..aaa','.b...a','a.....a','a.....a','a....a','.a'])
 }
 part=3
 let e1=atk||s==7?joint(near,h1,10,1):add(near,-4,9)
 if(el&&!atk&&s!=7)e1=add(near,1,10)
 if(s==12)e1=add(near,-5,-3)
 segment(near,e1,3.7,2.4,el?silk:leather);segment(e1,h1,3.3,1.9,el?leather:metal)
 if(!el)detail(near,-4,-3,['..0123310','.012345430','0123344420','0122333210','011122110','.0a111a0','..01110'])
 if(el){
  detail(near,-4,-2,['...cdeeda','..cdefedca','.cdeeddcba','cdedddca10','ddccc1a10','cc11100'])
  for(let j=0;j<14;j++){
   let b=add(head,-4-j*(run?1.95:.94)+1.5*sin(j*.55-loop)*j/14,1+j*(run?.92:1.85)+sin(j*.31-loop)*j*.17)
   detail(b,-1,0,j%2?['k5j','jk1','.1']:['.kk','j5k','1j1'])
   if(j==13)detail(b,-1,2,['aba','1j0','k1','j'])
  }
 }
 part=7
 if(s==12){detail(h1,-2,-2,[".0120","012320","012110",".0110"]);return}
 let guard=ray(h1,angle,4),tip=ray(guard,angle,el?28:32)
 if(tip[1]>-1){angle=angle>PI/2?PI-asinSafe((-1-h1[1])/36):asinSafe((-1-h1[1])/36);guard=ray(h1,angle,4);tip=ray(guard,angle,el?28:32)}
 line(ray(h1,angle,-6),guard,dark,1)
 line(guard,tip,dark,el?1:2)
 line(guard,tip,el?blue:plate[2],el?0:1)
 if(!el)line(ray(guard,angle+PI/2,1),tip,plate[3]);else line(guard,tip,"d9c5a9")
 line(ray(guard,angle-PI/2,el?3:5),ray(guard,angle+PI/2,el?3:5),brass,1)
 line(ray(guard,angle-PI/2,5),ray(guard,angle+PI/2,el?3:5),gold)
 part=3
 detail(h1,-2,-2,['.0120','012320','012110','.0110'])
 if(s==11)for(let j=0;j<18;j++)dot(cos(j*2+t*4)*20*sin(t*PI),-t*52+sin(j)*6,el?blue:gold)
}
function asinSafe(x){return Math.asin(min(1,max(-1,x)))}
// Shade the fixed pixel masks. Keep the original coverage and foot anchors.
function finish(){
 const raw=Buffer.from(data),stride=width*4+1
 const col=(x,y)=>raw.readUInt32BE((oy+y)*stride+(ox+x)*4+1)
 const rgb=c=>[c>>>24,(c>>>16)&255,(c>>>8)&255]
 const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)
 const env=el?[141,153,203]:[179,166,142]
 const shade=el?[34,31,49]:[36,30,37]
 for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
  let c=col(x,y);if(!c)continue
  let N=col(x,y-1),S=col(x,y+1),L=col(x-1,y),R=col(x+1,y)
  let a=rgb(c),neighbors=[N,L,R,S].filter(Boolean).map(rgb)
  let avg=neighbors.length?a.map((_,i)=>neighbors.reduce((sum,v)=>sum+v[i],0)/neighbors.length):a
  let value=(a[0]+a[1]*2+a[2])/4
  let shadow=value<44,outer=!N||!L||!R||!S
  let accent=value>150||a[0]>a[1]*1.8
  if(!outer){
   // Soften interior ink between armour segments. Avoid spreading the edge into the background.
   a=mix(a,avg,shadow?.42:accent?.12:.22)
  }else if(shadow){
   a=mix(shade,avg,.22)
   if(!N&&S)a=mix(a,env,.22)
   else if(!L&&R)a=mix(a,env,.10)
  }
  if(y>=88)a=mix(a,shade,.22)
  const lum=.27*a[0]+.62*a[1]+.11*a[2]
  a=mix(a,[lum,lum,lum],el?.11:.19)
  if(lum>115)a=mix(a,env,.10)
  if(lum<70)a=mix(a,shade,.13)
  for(let i=0;i<3;i++)data[(oy+y)*stride+(ox+x)*4+1+i]=min(255,max(0,round(a[i])))
 }
}

function chunk(k,v){let a=Buffer.concat([Buffer.from(k),v]),c=-1;for(let b of a){c^=b;for(let j=0;j<8;j++)c=c&1?(c>>>1)^0xedb88320:c>>>1}let b=Buffer.alloc(v.length+12);b.writeUInt32BE(v.length);a.copy(b,4);b.writeUInt32BE((~c)>>>0,b.length-4);return b}
for(el of [false,true]){
 if(!el&&process.argv.includes("--flat"))continue
 plate=el?['322d46','61526f','9186a4','d0cbcf']:['312e36','49505a','7b9296','ccd6c8']
 cloth=el?['302135','503449','865365','b78b7b']:['46212b','762935','a23840','cd654e']
 data=Buffer.alloc((width*4+1)*height)
 if(!process.argv.includes("--study"))frames.forEach((n,s)=>{oy=s*H;for(let f=0;f<n;f++){ox=f*W;pose(s,f);if(!process.argv.includes("--flat"))finish()}})
 if(process.argv.includes("--study")){oy=0;for(stage=0;stage<=2;stage++){ox=stage*W;pose(0,0)}stage=2}
 let h=Buffer.alloc(13);h.writeUInt32BE(width);h.writeUInt32BE(height,4);h[8]=8;h[9]=6
 fs.writeFileSync((process.argv.includes('--study')?'study-':process.argv.includes('--flat')?'original/':'')+(el?'elara.png':'caelen.png'),Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',h),chunk('IDAT',z.deflateSync(data)),chunk('IEND',Buffer.alloc(0))]))
}
