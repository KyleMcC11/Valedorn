// Run in project root with Node and Inkscape. Body mechanics are shared with build-sprites.js.
const fs=require('fs'),exec=require('child_process').execFileSync
const {sin,cos,atan2,hypot,round,max,min,abs,PI}=Math,TAU=2*PI
const frames=[8,12,4,4,4,8,12,6,8,5,14,10,8],add=([x,y],u,v)=>[x+u,y+v],ray=(p,a,l)=>add(p,l*cos(a),l*sin(a))
let el,o
const ink='#211829',sil='#9e9bae',glint='#fff2ce',gold='#d89e5c',hide='#5b3331',steel='#414055',plum='#57304f'
function path(d,fill,stroke=ink,w=.63){o+='<path d="'+d+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+w+'"/>'}
function pen(d,c,w=.5){path(d,'none',c,w)}
function oval(x,y,r,h,c,b=ink,w=.55){o+='<ellipse cx="'+x+'" cy="'+y+'" rx="'+r+'" ry="'+h+'" fill="'+c+'" stroke="'+b+'" stroke-width="'+w+'"/>'}
function group(p,a=0){o+='<g transform="translate('+p.join(' ')+') rotate('+a+')">'}
function end(){o+='</g>'}
const metal='url(#metal)',ruby='url(#ruby)',wine='url(#wine)',hair='url(#hair)',brass='url(#brass)'
function wash(d,c){path(d,c,'none')}
function limb(a,b,w,c,h){
 let dx=b[0]-a[0],dy=b[1]-a[1],l=hypot(dx,dy)
 group(a,atan2(dy,dx)*180/PI)
 o+='<g transform="scale('+l/12+' '+w/4+')">'
 path('M-1 -2 Q1 -4.2 5 -3.3 L12 -1.9 13 1.8 Q5 2.3 3 3.4 L-1 2Z',c)
 path('M0 -3 Q3 -4 7 -2.8 L11 -2 10 1 5 .7 Q2 2 0 1Z',h==sil?metal:h,ink,.38)
 wash('M1 -2.8 L6 -2.7 3 -1.8 1 .1Z',h==sil?glint:'#bc8075')
 pen('M8 -2.5 L7.5 2 M10 -2 L9.5 2',gold,.62)
 end();end()
}
function pose(s,f){
 const loop=TAU*f/frames[s],u=f/(frames[s]-1),run=s==1,jump=s==2||s==3,atk=s==5||s==6
 const swing=sin(u*PI),action=atk?swing**3:0
 let lift=run?1.55*cos(2*loop):s==10?min(1,u*1.5)*22:s==4?6*swing:s==8?10*swing:s==7?2*swing:atk?4*action:sin(loop)*.45
 let hip=[action*4,-27+lift],b=add(hip,run?6:s==8?10:s==9?-5*swing:s==10?11*u:el?1+action*4:3+action*5,-16+lift*.33),head=add(b,1.6,-6)
 let a=add(b,-4,1),c=add(b,4,1),hand=add(b,8,15),other=add(b,15,2+sin(loop)),ang=el?.69:.56
 if(run){hand=add(b,7+cos(loop)*4,13);ang=.37+.14*cos(loop)}
 if(jump){ang=.78;hand=add(b,6,10)}
 if(atk){
  let k=(s==5?[32,8,-69,-89,-8,19,32,36]:[34,16,-55,-108,-124,-127,-101,-66,-6,22,37,34])[f]
  ang=k*PI/180
  hand=ray(b,ang*.79,12+action*3)
  if(el&&s==5){ang=.68-.78*action;hand=add(b,5+14*action,14-9*action)}
 }
 if(s==7){ang=-1.19;hand=add(b,10,9)}
 if(s==8){ang=3.31;hand=add(b,-10,8)}
 if(s==10){ang=.1;hand=add(b,6,4)}
 if(!el||s==6)other=ray(hand,ang,-3.7)
 if(s==12){hand=[-9,-50+sin(loop)*7];other=[9,-50-sin(loop)*7]}
 let cape=el?wine:ruby,deep=el?'#251931':'#471528',rim=el?'#c58fa5':'#ff8052'
 group(b)
 let drop=s==10?7:run?9:jump?14:el?33:26
 let L=run?44:el?30:35
 let t=sin(loop)*2
 group([-3,0],run?16:0)
 o+='<g transform="scale('+L/35+' '+(drop+2)/30+')">'
 path(`M3 0 C-11 -1 -16 17 -25 18 Q-35 20 -37 ${28+t} Q-31 23 -26 25 L-30 29 Q-21 26 -16 30 Q-10 33 3 26Z`,deep)
 path(`M2 -4 C-13 -4 -13 ${11+t} -26 ${12+t} Q-36 13 -39 ${22+t} Q-32 18 -28 21 L-31 23 Q-23 20 -16 25 Q-7 30 1 16Z`,cape)
 wash('M-1 1 Q-9 11 -12 18 Q-17 24 -25 20 C-15 20 -19 14 -1 1',deep)
 wash(`M-6 -1 C-17 10 -14 ${11+t} -30 ${15+t} L-35 ${18+t} Q-20 14 -19 16Z`,rim)
 pen(`M-37 ${20+t} Q-31 17 -25 20 T-10 20`,gold,.48)
 path(`M1 -4 C-12 -6 -14 ${6+t} -23 ${5+t} Q-30 ${4+t} -32 ${9+t} Q-27 7 -21 11 L-24 12 Q-14 13 -4 6Z`,cape)
 pen(`M-6 -3 C-15 0 -14 ${8+t} -27 ${6+t}`,rim,1)
 end();end();end()
 for(let i of [1,-1]){
  let foot=[i*(el?7:12),-2],knee=[i*(el?6:8)+2,-15+lift*.55]
  if(run){let q=(f+(i<0?6:0))%12
   let [x,y,k,m]=[[13,-2,11,-16],[8,-2,11,-14],[2,-2,8,-14],[-5,-2,4,-15],[-11,-4,0,-15],[-15,-10,-3,-16],[-14,-16,-2,-18],[-8,-18,3,-19],[-2,-15,8,-20],[4,-11,11,-22],[10,-8,13,-20],[14,-5,12,-18]][q]
   foot=[x,y];knee=[k,m]}
  if(jump){foot=i>0?[9,-10]:[-13,-6];knee=i>0?[12,-22]:[-2,-16]}
  if(s==12){foot=[i*6,-8+sin(loop)*6*i];knee=[i*8,-18+sin(loop)*5*i]}
  if(s==10){foot=[-11+i*4,-2];knee=[8*i,-15+u*12]}
  limb(add(hip,i*2,0),knee,4.3,deep,'#754956')
  limb(knee,foot,3.6,el?'#372233':steel,el?'#765045':sil)
  group(knee)
  path('M-3 -2 L1 -3 4 -1 3 2 0 4 -3 2Z',el?hide:metal)
  pen('M-2 -1 L1 -2 3 -1',glint,.6);end()
  group(foot,run&&foot[1]<-6?45:0)
  path('M-2.5 -4 L2 -4 Q2 -1 5 -1 L6.5 .5 6.5 1.9 -3 1.9Z',el?hide:steel)
  path('M1 -2 Q6 -2 6.5 .8 L.2 .8Z',el?'#a96a50':metal,ink,.4)
  pen('M-2 -3 L1 -2 M-2 -1.5 L0 -.8',gold,.56);end()
 }
 let elbow=el&&s!=6?add(c,4,10):add(c,7,8)
 if(s==12)elbow=add(c,6,-5)
 limb(c,elbow,3.5,deep,cape);limb(elbow,other,2.8,el?plum:steel,el?'#915d70':sil)
 if(el&&s!=12&&s!=6&&s!=10){
  group(other)
  path('M-2 0 L-2 -3 -1 -3 0 -1 3 -1 6 -3 Q5 1 0 2 L-2 2Z','#ffcfaa')
  pen('M2 .4 L5 -1','#b06462')
  oval(1,-6,7,8,'url(#aura)','none')
  path(`M1 -2 Q-3 -3 0 -9 L.5 -6 Q3 -8 ${1+sin(loop)*2} -12 Q7 -4 1 -2Z`,'#3caeff','#95faff',.4)
  path('M1 -2 Q0 -4 2 -7 Q4 -3 1 -2','#e7ffff','none');end()
 }
 group(hip)
 if(el){
  let d=min(25,-hip[1]-1),l=run?28:16
  path(`M-5 -6 Q-9 10 ${-l-5} ${d-4} Q-14 ${d-5} -11 ${d} Q-4 ${d-4} 2 ${d} L10 ${d-4} Q6 10 5 -4Z`,wine)
  wash(`M-1 -2 Q-3 13 ${-l+1} ${d-5} Q-5 ${d-5} 1 7 L-1 ${d-2} 6 ${d-3} 3 -2Z`,deep)
  path(`M2 -4 Q-1 10 -10 ${d-3} Q-3 ${d-5} 4 5 L8 ${d-7} 12 ${d-6} 5 -4Z`,'#965778')
  pen(`M3 0 Q0 12 -8 ${d-5} M4 0 L10 ${d-7} M-16 ${d-4} Q-12 ${d-4} -11 ${d-2}`,gold,.7)
 }else{
  path('M-6 -4 L-12 10 -7 9 -8 15 Q-3 14 2 10 L3 3 7 10 10 8 6 -4Z',ruby)
  wash('M-6 0 L-10 8 -6 6 -7 12 0 2Z',deep)
  pen('M-6 1 L-7 13 1 9 M3 1 L7 9',gold,.62)
 }
 end()
 group(b,el?-4:6)
 path('M-7 -1 Q2 -4 6 0 L8 6 4 11 6 17 -7 17 -5 11 -8 5Z',el?wine:steel)
 path('M-6 -1 Q4 -3 7 2 L8 6 Q5 9 1 10 L-6 6Z',el?wine:metal)
 wash('M-6 0 Q-2 6 7 6 L1 9 -5 6Z',el?'#562849':'#505064')
 pen('M-4 1 Q1 -1 5 2 L7 5 M-5 8 L1 11 6 9',el?gold:glint,.68)
 path('M-7 12 L6 14 6 17 -7 15Z',hide);oval(2,15,1.8,1.6,ink,gold,.85)
 path('M-8 11 L-4 12 -5 17 -9 17Z',hide);pen('M-8 13 L-5 14',gold)
 path('M-10 0 Q-8 -6 0 -5 L8 -3 Q7 3 3 4 Q-3 4 -10 0Z',cape)
 pen('M-7 -1 Q0 3 6 0',rim,1);oval(4,2,1.6,1.6,brass)
 end()
 group(add(head,0,-1))
 if(!el){
  oval(-5,-2,4,4,'none','#6b372d',2);oval(-5,-2,4,4,'none',gold,1.15)
  path('M-7 2 Q-8 -7 0 -7 Q6 -7 7 -1 L6 4 3 7 -3 5Z',metal,ink,.92)
  wash('M-6 2 L-5 -3 -2 -5 -3 0 0 5Z',steel)
  pen('M-5 -3 Q-2 -8 4 -5',glint,.92)
  path('M-3 0 L8 -2 7 2 4 7 -2 4Z',metal)
  wash('M-2 0 L5 1 4 6 -2 4Z','#767183')
  path('M-3 -1 L8 -2 7 .4 3 1 -2 .6Z','#151222')
  pen('M-4 -1.2 L8 -2.4 M6 1 L4 6',glint,.68)
  pen('M-.6 1.6 L-.4 3 M1 2 L1.2 4 M2.7 2 L2.7 4.8',ink,.62)
  oval(-3.5,.3,1.35,1.35,brass);pen('M1 -6 L3 -2',gold,.8)
 }else{
  path('M-4 1 Q-5 -6 1 -6 Q6 -6 6 -1 L7.3 .7 6 1.3 Q6 5 4 5 L2 4.7 1 7 -3 4Z','#ffd5ad')
  wash('M-3 0 L2 -4 0 1 2 4 4 5 2 5 1 6 -3 4Z','#be7472')
  path('M2 -.4 Q4 -1.5 5.5 -.6 Q5 2 3 1Z','#fff8e9',ink,.34)
  oval(4.65,0,.76,1,ink,'none')
  pen('M2 -2.1 L5 -1.55 M2 -.3 L1.3 -1',ink,.57)
  pen('M4.3 2.5 L5.9 2.3','#992f4a',.55)
  path('M-7 6 C-9 -6 -3 -9 3 -7 Q7 -6 7 -3 Q5 -5 2 -3 Q-2 -1 -1 4 L-3 2Z',hair)
  wash('M-7 3 Q-6 -8 3 -6 Q-2 -6 -4 0 L-3 -3Z',glint)
  pen('M-5 3 Q-4 -3 2 -5 M2 -3 Q0 0 1 3',glint,.77)
  oval(-2,3,1,1.6,brass);oval(-2,5,.7,1,'#7afaff')
 }
 end()
 let e=add(a,-3,10)
 if(atk||s==7||s==12){let dx=hand[0]-a[0],dy=hand[1]-a[1];e=add(a,dx*.5-3,dy*.5+4)}
 limb(a,e,4.1,deep,el?'#95557b':'#854854')
 limb(e,hand,3.6,el?hide:steel,el?'#b06b56':sil)
 group(a)
 path('M-7 3 Q-6 -5 1 -4 L6 1 Q1 7 -7 5Z',el?cape:metal)
 wash('M-6 2 Q-2 -5 1 -3 L3 -1 -2 -.5Z',el?rim:glint)
 pen('M-6 3 Q0 5 5 1',gold,.85)
 oval(1,1,1.1,1.1,brass)
 end()
 if(el){
  for(let i=0;i<9;i++){
   let p=add(head,-5-i*(run?2.8:1.65)-sin(i*.56)*1.4,1+i*(run?1.4:2.52)+sin(loop+i*.53)*i*.13)
   group(p,(run?61:34)+12*cos(i*.56))
   o+='<g transform="scale('+(1-i*.045)+')">'
   path('M-2 -2 Q1 -2 2 1 L0 4 Q-3 2 -2 -2Z',hair,'#594154',.44)
   path('M2 -1 Q-2 1 -1 4 Q3 3 2 -1Z',glint,'#725467',.34)
   if(i==8){path('M0 3 Q2 5 -1 10 L-2 7 -4 8 Q-3 4 0 3Z',hair);oval(0,3,2,1,brass)}
   end();end()
  }
 }
 if(s!=12){
  let len=el?32:35
  if(hand[1]+sin(ang)*len>0&&cos(ang)>0)ang=Math.asin(max(-1,-hand[1]/len))
  group(hand,ang*180/PI)
  path('M-5 -1 H4 V1 H-5Z',hide)
  let w=el?.87:2.2
  path(`M3 ${-w} L${len-4} ${-w*.62} L${len} 0 L${len-4} ${w*.62} L3 ${w}Z`,sil,ink,.56)
  pen(`M4 ${-w*.55} L${len} 0`,glint,.64)
  pen('M2 -4 Q5 0 2 4',ink,1.7);pen('M2 -4 Q5 0 2 4',gold,.88)
  if(el)oval(1.5,0,2.5,2.5,'none',gold,.5)
  end()
 }
 group(hand,ang*180/PI)
 path('M-2 -1 L-1 -2.7 2 -2 2.3 1 1 2.4 -2 1.5Z',el?hide:metal)
 pen('M-1 -1 L1 -.6 M-.8 .2 L1 .6',el?gold:steel,.5);end()
}
for(el of [false,true]){
 o='<svg xmlns="http://www.w3.org/2000/svg" width="3840" height="3696" viewBox="0 0 1280 1232" stroke-linejoin="round" stroke-linecap="round"><defs><radialGradient id="aura"><stop stop-color="#45cbff" stop-opacity=".7"/><stop offset="1" stop-color="#408bfe" stop-opacity="0"/></radialGradient><linearGradient id="metal" x2="90%" y2="40%"><stop offset="0%" stop-color="#373248"/><stop offset="25%" stop-color="#837d8d"/><stop offset="50%" stop-color="#fff3d1"/><stop offset="75%" stop-color="#bbb8bf"/><stop offset="100%" stop-color="#575369"/></linearGradient><linearGradient id="ruby" x2="90%" y2="40%"><stop offset="0%" stop-color="#6f1733"/><stop offset="25%" stop-color="#a11c32"/><stop offset="50%" stop-color="#e04739"/><stop offset="75%" stop-color="#9b1d32"/><stop offset="100%" stop-color="#57172c"/></linearGradient><linearGradient id="wine" x2="90%" y2="40%"><stop offset="0%" stop-color="#311c3f"/><stop offset="25%" stop-color="#58305a"/><stop offset="50%" stop-color="#895073"/><stop offset="75%" stop-color="#60274d"/><stop offset="100%" stop-color="#301730"/></linearGradient><linearGradient id="hair" x2="90%" y2="40%"><stop offset="0%" stop-color="#988393"/><stop offset="25%" stop-color="#d9bec1"/><stop offset="50%" stop-color="#fff7df"/><stop offset="75%" stop-color="#fff2cd"/><stop offset="100%" stop-color="#ba999f"/></linearGradient><linearGradient id="brass" x2="90%" y2="40%"><stop offset="0%" stop-color="#8d4426"/><stop offset="25%" stop-color="#e8963a"/><stop offset="50%" stop-color="#fff0a4"/><stop offset="75%" stop-color="#ffc164"/><stop offset="100%" stop-color="#9b482c"/></linearGradient></defs>'
 let i=0
 frames.forEach((n,s)=>{for(let f=0;f<n;f++,i++){group([i%10*128+64,Math.floor(i/10)*112+91]);pose(s,f);end()}})
 let name=el?'elara-ink':'caelen-ink'
 fs.writeFileSync('source/'+name+'.svg',o+'</svg>')
 exec('inkscape',['source/'+name+'.svg','-o',name+'.png'])
 fs.unlinkSync('source/'+name+'.svg')
}
