/* Niptara's 3D town, drawn with plain canvas 2D so it works on any device, WebGL or not.
   A supplier's workshop, the road, the buyer's tower, the facilitation council and the people in between.
   A tiny renderer: perspective camera, flat-shaded faces with sun light and fog, contact shadows, depth-sorted billboards. */
(function(){
const V=(x,y,z)=>[x,y,z],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],add=(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],mul=(a,s)=>[a[0]*s,a[1]*s,a[2]*s],
 dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len=a=>Math.hypot(a[0],a[1],a[2]),nrm=a=>mul(a,1/(len(a)||1)),
 lerp=(a,b,t)=>a+(b-a)*t,clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,seg=(p,a,b)=>clamp((p-a)/(b-a));
const hex=h=>{h=h.replace('#','');return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]};
const SUN=nrm(V(-.45,.85,.38)),SKY_TOP=hex('#d9e4dc'),SKY_LOW=hex('#f3f6fb'),FOG=hex('#f6f0e4');
/* ---------- geometry ---------- */
function face(pts,col,extra){const n=nrm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])));return Object.assign({pts,n,col:typeof col==='string'?hex(col):col},extra||{})}
function box(F,x,y,z,w,h,d,col,o={}){const i0=F.length;const a=V(x-w/2,y,z-d/2),b=V(x+w/2,y,z-d/2),c=V(x+w/2,y,z+d/2),e=V(x-w/2,y,z+d/2),A=add(a,[0,h,0]),B=add(b,[0,h,0]),C=add(c,[0,h,0]),E=add(e,[0,h,0]);
 const top=o.top||col,side=o.side||col;
 F.push(face([A,E,C,B],top,{tag:o.tagTop}),face([a,b,B,A],side,{tex:o.texBack}),face([c,e,E,C],side,{tex:o.texFront}),face([b,c,C,B],side,{tex:o.texRight}),face([e,a,A,E],side,{tex:o.texLeft}));orient(F,i0,[x,y+h/2,z]);
 if(o.shadow!==false)SH.push([a,b,c,e,A,B,C,E])}
function gable(F,x,y,z,w,h,d,col,roof){// house with a pitched roof along x
 box(F,x,y,z,w,h,d,col,{shadow:true});const i0=F.length;const r=hex(roof),y2=y+h,yt=y2+w*.32;
 F.push(face([V(x-w/2-.3,y2,z-d/2-.3),V(x,yt,z-d/2-.3),V(x,yt,z+d/2+.3),V(x-w/2-.3,y2,z+d/2+.3)],r),face([V(x,yt,z-d/2-.3),V(x+w/2+.3,y2,z-d/2-.3),V(x+w/2+.3,y2,z+d/2+.3),V(x,yt,z+d/2+.3)],r),
  face([V(x-w/2,y2,z+d/2),V(x+w/2,y2,z+d/2),V(x,yt,z+d/2)],col),face([V(x+w/2,y2,z-d/2),V(x-w/2,y2,z-d/2),V(x,yt,z-d/2)],col));orient(F,i0,[x,y2,z])}
function saw(F,x,y,z,w,d,n,col,glass){// factory sawtooth roof, teeth along x
 const tw=w/n;for(let i=0;i<n;i++){const i0=F.length,x0=x-w/2+i*tw,x1=x0+tw,yt=y+2.6;
  F.push(face([V(x0,y,z-d/2),V(x0,yt,z-d/2),V(x0,yt,z+d/2),V(x0,y,z+d/2)].reverse(),glass),face([V(x0,yt,z-d/2),V(x1,y,z-d/2),V(x1,y,z+d/2),V(x0,yt,z+d/2)],col),
   face([V(x0,y,z+d/2),V(x1,y,z+d/2),V(x0,yt,z+d/2)],col),face([V(x1,y,z-d/2),V(x0,y,z-d/2),V(x0,yt,z-d/2)],col));orient(F,i0,[x0+tw*.4,y+.6,z])}}
function cyl(F,x,y,z,r,h,col,n=10,o={}){const i0=F.length;for(let i=0;i<n;i++){const a0=i/n*Math.PI*2,a1=(i+1)/n*Math.PI*2,p0=V(x+Math.cos(a0)*r,y,z+Math.sin(a0)*r),p1=V(x+Math.cos(a1)*r,y,z+Math.sin(a1)*r);
  F.push(face([p1,p0,add(p0,[0,h,0]),add(p1,[0,h,0])],col))}if(o.cap!==false){const top=[];for(let i=n-1;i>=0;i--){const a=i/n*Math.PI*2;top.push(V(x+Math.cos(a)*r,y+h,z+Math.sin(a)*r))}F.push(face(top,o.capCol||col))}
 orient(F,i0,[x,y+h/2,z]);
 if(o.shadow!==false)SH.push([V(x-r,y,z-r),V(x+r,y,z-r),V(x+r,y,z+r),V(x-r,y,z+r),V(x-r,y+h,z-r),V(x+r,y+h,z-r),V(x+r,y+h,z+r),V(x-r,y+h,z+r)])}
function tree(F,x,z,s=1){cyl(F,x,0,z,.35*s,1.6*s,'#7a5a3a',6,{shadow:false});const i0=F.length,n=7,r=1.9*s,y=1.3*s,h=4.2*s,col=['#5f9f62','#6aa86a','#4f8f58'][Math.abs(Math.round(x*7+z))%3];
 for(let i=0;i<n;i++){const a0=i/n*Math.PI*2,a1=(i+1)/n*Math.PI*2;F.push(face([V(x+Math.cos(a1)*r,y,z+Math.sin(a1)*r),V(x+Math.cos(a0)*r,y,z+Math.sin(a0)*r),V(x,y+h,z)],col))}
 orient(F,i0,[x,y+h*.2,z]);SH.push([V(x-r,0,z-r),V(x+r,0,z-r),V(x+r,0,z+r),V(x-r,0,z+r),V(x,y+h,z)])}
let SH=[];
function orient(F,from,center){for(let i=from;i<F.length;i++){const f=F[i],c=f.pts.reduce((a,q)=>add(a,q),[0,0,0]).map(v=>v/f.pts.length);if(dot(f.n,sub(c,center))<0){f.pts.reverse();f.n=mul(f.n,-1)}}}
/* ---------- the town ---------- */
function build(){const F=[];SH=[];
 // supplier's workshop: Shreeji Precision Works
 box(F,-40,0,-12,22,7,14,'#e9dcc6',{top:'#cdbfa8',texFront:'shutter'});saw(F,-40,7,-12,22,14,5,'#b9a88f','#9fc3dc');
 box(F,-27,0,-8,5,4.2,6,'#f2e8d6',{texFront:'door'});cyl(F,-48,0,-17,1,14,'#c76b4d',10,{capCol:'#5b3b30'});
 box(F,-40,7.6,-4.6,10,1.6,.3,'#20304f',{texFront:'sign:SHREEJI PRECISION WORKS',shadow:false});
 for(let i=0;i<5;i++)box(F,-33+i*1.3,0,-2.5,1,1,1,'#c99b5b',{top:'#ddb276'});
 // road and street
 // buyer's tower: Orion Autoparts
 box(F,40,0,-14,14,34,12,'#a8c4de',{top:'#7f9cb8',texFront:'glass',texLeft:'glass',texRight:'glass'});box(F,40,34,-14,9,3,8,'#8eaac6');
 box(F,40,0,-7.6,16,4.5,1.2,'#e7edf3',{texFront:'lobby',shadow:false});box(F,40,31.5,-7.7,11,1.6,.3,'#123c42',{texFront:'sign:ORION AUTOPARTS',shadow:false});
 box(F,52,0,-10,6,14,8,'#c7d6e6',{texFront:'glass'});
 // MSME facilitation council
 box(F,0,0,-44,26,1.2,12,'#e8e2d6');box(F,0,1.2,-44,22,8,9,'#f4efe4',{top:'#ddd5c4'});
 for(let i=0;i<6;i++)cyl(F,-9+i*3.6,1.2,-38.6,.55,8,'#fbf7ee',8,{shadow:false});
 {const i0=F.length;F.push(face([V(-12,9.2,-38),V(12,9.2,-38),V(0,13,-38)],'#efe7d6'),face([V(-12,9.2,-38),V(0,13,-38),V(0,13,-50),V(-12,9.2,-50)],'#c9b896'),face([V(0,13,-38),V(12,9.2,-38),V(12,9.2,-50),V(0,13,-50)],'#c9b896'));orient(F,i0,[0,9.6,-44])}
 box(F,0,7.6,-38.2,9,1.3,.3,'#25406b',{texFront:'sign:FACILITATION COUNCIL',shadow:false});cyl(F,14,1.2,-37,.12,11,'#6b7280',6,{shadow:false});
 // houses, shops, trees
 [[-20,-24,'#f1d7b8','#b8563e'],[-30,-19,'#dfe9d8','#4e7a5a'],[24,-27,'#f4e4c4','#a0522d'],[34,-34,'#e6dcef','#6a4c93'],[-64,-8,'#f3e1c8','#9a4b35'],[-76,28,'#e8efe0','#56735c'],[66,10,'#f6e7cf','#b4603f'],[32,28,'#eadff2','#7b5aa6'],[-18,28,'#f2dcc0','#a54f3a'],[-86,-14,'#efe3d0','#8a4a3a'],[84,-18,'#e5ece4','#4f6f58'],[-10,40,'#f3e4cf','#b05a3e']].forEach(([x,z,w,r],i)=>gable(F,x,0,z,6+i%3,4+i%2,6,w,r));
 [[-66,-24],[-54,-30],[-30,-30],[-20,14],[-8,18],[8,20],[18,14],[46,-34],[58,-30],[66,-14],[70,20],[-70,22],[-44,24],[44,22],[-34,-36],[38,-40],[-12,-52],[14,-54],[60,32],[-60,34]].forEach(([x,z],i)=>tree(F,x,z,.8+(i%4)*.15));
 // standing calendar board by the road
 box(F,0,0,9,.4,6,.4,'#5b6678',{shadow:false});box(F,6,0,9,.4,6,.4,'#5b6678',{shadow:false});box(F,3,6,9,8,6,.6,'#ffffff',{texFront:'cal',top:'#dfe6ef'});
 return F}
/* ground: grass tiles, the road, footpaths */
function ground(){const G=[],S=10;for(let x=-160;x<160;x+=S)for(let z=-130;z<100;z+=S){const g=((x/S+z/S)&1)?'#cfe3c4':'#c9dfbd';G.push(face([V(x,0,z),V(x,0,z+S),V(x+S,0,z+S),V(x+S,0,z)],g))}
 const R=[];for(let x=-160;x<160;x+=8)R.push(face([V(x,.02,-1.5),V(x,.02,5.5),V(x+8,.02,5.5),V(x+8,.02,-1.5)],'#8f96a3',{dash:true}));
 for(let x=-160;x<160;x+=8){R.push(face([V(x,.03,-3),V(x,.03,-1.5),V(x+8,.03,-1.5),V(x+8,.03,-3)],'#e3ddd0'));R.push(face([V(x,.03,5.5),V(x,.03,7),V(x+8,.03,7),V(x+8,.03,5.5)],'#e3ddd0'))}
 for(let z=-38;z<-3;z+=7)R.push(face([V(-2,.03,z),V(-2,.03,z+7),V(2,.03,z+7),V(2,.03,z)],'#e3ddd0'));
 for(let z=-8;z<-1;z+=7)R.push(face([V(34,.03,z),V(34,.03,z+6.5),V(46,.03,z+6.5),V(46,.03,z)],'#d8dfe6'));
 R.push(face([V(-52,.03,-5),V(-52,.03,-3),V(-24,.03,-3),V(-24,.03,-5)],'#ded3bf'));return G.concat(R)}
/* ---------- convex hull for shadows ---------- */
function hull(P){P=P.slice().sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const c=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]);const lo=[],up=[];
 for(const p of P){while(lo.length>=2&&c(lo[lo.length-2],lo[lo.length-1],p)<=0)lo.pop();lo.push(p)}for(let i=P.length-1;i>=0;i--){const p=P[i];while(up.length>=2&&c(up[up.length-2],up[up.length-1],p)<=0)up.pop();up.push(p)}
 up.pop();lo.pop();return lo.concat(up)}
function shadowPolys(){const out=[],k=[SUN[0]/SUN[1],SUN[2]/SUN[1]];for(const s of SH){const pts=s.map(p=>[p[0]-p[1]*k[0],p[2]-p[1]*k[1]]);out.push(hull(pts).map(q=>V(q[0],.04,q[1])))}return out}
/* ---------- people: billboards drawn as small figures ---------- */
const PEOPLE=[{x:-34,z:-3,shirt:'#1b6f73',pants:'#2b2f3a',skin:'#b07a52',h:1.75,w:0},{x:-31,z:-1.5,shirt:'#c2452d',pants:'#3a3a45',skin:'#8d5a3b',h:1.68,w:0,sari:true},
 {x:37,z:-5.5,shirt:'#e8e8ee',pants:'#1f2937',skin:'#c68b5e',h:1.8,w:0,tie:true},{x:43,z:-5,shirt:'#7c3aed',pants:'#1f2937',skin:'#a86f48',h:1.62,w:0,sari:true},
 {x:-2,z:-34,shirt:'#f0e6c8',pants:'#f0e6c8',skin:'#9a6644',h:1.74,w:0,kurta:true},{x:3,z:-33.5,shirt:'#2f4a7a',pants:'#20252f',skin:'#b98058',h:1.7,w:0},
 {x:-20,z:6.3,shirt:'#e0a23b',pants:'#2b2f3a',skin:'#a06a45',h:1.7,w:1.3,dir:1},{x:10,z:-2.4,shirt:'#3e8e7e',pants:'#333',skin:'#8f5d3d',h:1.66,w:1.1,dir:-1,sari:true},{x:24,z:6.4,shirt:'#d1495b',pants:'#2b2f3a',skin:'#c58a5c',h:1.58,w:1.2,dir:1}];
function drawPerson(g,P,sx,sy,s,t){const h=P.h*s,bob=P.w?Math.abs(Math.sin(t*6+P.x))*h*.03:0,leg=P.w?Math.sin(t*6+P.x)*h*.08:0;sy-=bob;
 g.fillStyle='rgba(20,30,60,.18)';g.beginPath();g.ellipse(sx,sy+bob,h*.22,h*.06,0,0,7);g.fill();
 g.lineCap='round';g.strokeStyle=P.pants;g.lineWidth=h*.12;g.beginPath();g.moveTo(sx-h*.05,sy-h*.45);g.lineTo(sx-h*.06+leg,sy);g.moveTo(sx+h*.05,sy-h*.45);g.lineTo(sx+h*.06-leg,sy);g.stroke();
 g.fillStyle=P.shirt;g.beginPath();if(P.sari||P.kurta){g.moveTo(sx-h*.13,sy-h*.8);g.lineTo(sx+h*.13,sy-h*.8);g.lineTo(sx+h*.19,sy-(P.kurta?h*.3:h*.02));g.lineTo(sx-h*.19,sy-(P.kurta?h*.3:h*.02))}else{g.roundRect?g.roundRect(sx-h*.15,sy-h*.82,h*.3,h*.42,h*.07):g.rect(sx-h*.15,sy-h*.82,h*.3,h*.42)}g.fill();
 if(P.tie){g.fillStyle='#123c42';g.fillRect(sx-h*.02,sy-h*.8,h*.04,h*.26)}
 g.strokeStyle=P.shirt;g.lineWidth=h*.09;g.beginPath();g.moveTo(sx-h*.14,sy-h*.76);g.lineTo(sx-h*.2-leg*.5,sy-h*.48);g.moveTo(sx+h*.14,sy-h*.76);g.lineTo(sx+h*.2+leg*.5,sy-h*.48);g.stroke();
 g.fillStyle=P.skin;g.beginPath();g.arc(sx,sy-h*.92,h*.1,0,7);g.fill();g.fillStyle='#1f1a17';g.beginPath();g.arc(sx,sy-h*.95,h*.1,Math.PI*1.05,Math.PI*1.95);g.fill()}
/* ---------- renderer ---------- */
function create(canvas,opts={}){const g=canvas.getContext('2d');let W=0,H=0,dpr=1,focal=1;const statics=build(),grd=ground(),shadows=shadowPolys();
 const state={p:0,day:0,late:0,amount:'',px:0,py:0,t:0,auto:opts.auto||0,msgs:['₹4,80,000 due','भुगतान देर से','व्याज ₹26,211']};
 function size(){dpr=Math.min(devicePixelRatio||1,opts.maxDpr||1.5);W=canvas.clientWidth;H=canvas.clientHeight;canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);g.setTransform(dpr,0,0,dpr,0,0);focal=(H/2)/Math.tan((W<700?58:46)*Math.PI/360)}
 const KEYS=opts.keys||[[[-14,62,92],[2,2,-8]],[[-64,13,20],[-40,5,-10]],[[-14,9,26],[6,3,0]],[[66,15,22],[40,13,-12]],[[2,34,46],[2,6,-8]],[[24,15,-14],[0,6,-42]],[[-58,22,38],[-38,3,-8]]];
 function cr(p0,p1,p2,p3,t){const t2=t*t,t3=t2*t;return p1.map((_,i)=>.5*((2*p1[i])+(-p0[i]+p2[i])*t+(2*p0[i]-5*p1[i]+4*p2[i]-p3[i])*t2+(-p0[i]+3*p1[i]-3*p2[i]+p3[i])*t3))}
 function cam(p){const n=KEYS.length-1,f=clamp(p)*n,i=Math.min(n-1,Math.floor(f)),t=ease(f-i),k=j=>KEYS[Math.max(0,Math.min(n,j))];
  const pos=cr(k(i-1)[0],k(i)[0],k(i+1)[0],k(i+2)[0],t),tg=cr(k(i-1)[1],k(i)[1],k(i+1)[1],k(i+2)[1],t);
  pos[0]+=state.px*4;pos[1]+=-state.py*2.5;return {pos,tg}}
 let C;function basis(c){const f=nrm(sub(c.tg,c.pos)),r=nrm(cross(f,[0,1,0])),u=cross(r,f);C={pos:c.pos,f,r,u}}
 function toCam(p){const d=sub(p,C.pos);return [dot(d,C.r),dot(d,C.u),dot(d,C.f)]}
 function proj(c){return [W/2+c[0]*focal/c[2],H/2-c[1]*focal/c[2]]}
 function shade(col,n,dist,lift=0){const l=.62+.38*Math.max(0,dot(n,SUN))+lift,fo=clamp((dist-55)/190,0,.88);return `rgb(${Math.round(lerp(col[0]*l,FOG[0],fo))},${Math.round(lerp(col[1]*l,FOG[1],fo))},${Math.round(lerp(col[2]*l,FOG[2],fo))})`}
 function poly(pts){g.beginPath();g.moveTo(pts[0][0],pts[0][1]);for(let i=1;i<pts.length;i++)g.lineTo(pts[i][0],pts[i][1]);g.closePath()}
 function affine(p0,p1,p3,w,h){// map unit rect (0..w,0..h) onto the projected quad corners p0 (top-left), p1 (top-right), p3 (bottom-left)
  g.setTransform(dpr*(p1[0]-p0[0])/w,dpr*(p1[1]-p0[1])/w,dpr*(p3[0]-p0[0])/h,dpr*(p3[1]-p0[1])/h,dpr*p0[0],dpr*p0[1])}
 function texture(f,sp){const tx=f.tex;if(!tx||sp.length<4)return;// outward side faces run top-right, top-left, bottom-left, bottom-right
  g.save();poly(sp);g.clip();affine(sp[1],sp[0],sp[2],100,100);
  if(tx==='glass'){g.fillStyle='rgba(255,255,255,.18)';for(let y=4;y<100;y+=7)for(let x=4;x<100;x+=9){g.fillStyle=((x*7+y*3)%5===0)?'rgba(255,240,190,.55)':'rgba(230,242,255,.35)';g.fillRect(x,y,6,4.6)}g.fillStyle='rgba(255,255,255,.25)';g.beginPath();g.moveTo(0,0);g.lineTo(38,0);g.lineTo(0,55);g.fill()}
  else if(tx==='shutter'){g.fillStyle='#8a96a8';g.fillRect(8,40,26,60);g.fillRect(60,40,26,60);g.strokeStyle='rgba(40,50,70,.35)';g.lineWidth=.8;for(let y=42;y<100;y+=4){g.beginPath();g.moveTo(8,y);g.lineTo(34,y);g.moveTo(60,y);g.lineTo(86,y);g.stroke()}g.fillStyle='#9fc3dc';g.fillRect(40,20,14,18)}
  else if(tx==='door'){g.fillStyle='#5c4a3a';g.fillRect(36,35,28,65);g.fillStyle='#9fc3dc';g.fillRect(6,30,22,26);g.fillRect(72,30,22,26)}
  else if(tx==='lobby'){g.fillStyle='rgba(60,90,130,.55)';for(let x=6;x<100;x+=16)g.fillRect(x,18,12,82)}
  else if(tx==='cal'){g.fillStyle='#d1495b';g.fillRect(0,0,100,22);g.fillStyle='#fff';g.font='700 13px "Space Grotesk",sans-serif';g.textAlign='center';g.fillText('DAY',50,16);
   g.fillStyle=state.late>0?'#c8472f':'#10343b';g.font='700 46px "Space Grotesk",sans-serif';g.fillText(String(state.day),50,68);g.font='600 11px "IBM Plex Mono",monospace';g.fillStyle=state.late>0?'#c8472f':'#1f9d6a';
   g.fillText(state.late>0?state.late+' DAYS LATE':'WITHIN 45 DAYS',50,88)}
  else if(tx.startsWith('sign:')){g.fillStyle='#ffd27a';g.font='700 38px "Space Grotesk",sans-serif';g.textAlign='center';g.textBaseline='middle';const s=tx.slice(5);g.save();g.scale(1,2.2);g.fillText(s,50,23,94);g.restore()}
  g.restore();g.setTransform(dpr,0,0,dpr,0,0)}
 function dyn(p,t){const D=[];// moving things, rebuilt each frame
  const tx=lerp(-30,33,ease(seg(p,.2,.44))),tz=3.6,F=[];const sh=SH;SH=[];
  box(F,tx,.5,tz,5.2,3.6,2.6,'#f2f5f9',{top:'#e3e8ef',texRight:'truck',texLeft:'truck'});box(F,tx+3.6,.5,tz,2.2,2.6,2.5,'#e0a23b',{top:'#c98e2f'});
  [[-1.6,1.4],[-1.6,-1.4],[3.4,1.4],[3.4,-1.4]].forEach(([dx,dz])=>box(F,tx+dx,0,tz+dz*.92,1,1,.45,'#22262e',{shadow:false}));
  const tsh=SH;SH=sh;return {faces:F,shadow:tsh.map(s=>{const k=[SUN[0]/SUN[1],SUN[2]/SUN[1]];return hull(s.map(q=>[q[0]-q[1]*k[0],q[2]-q[1]*k[1]])).map(q=>V(q[0],.05,q[1]))})}}
 function frame(){const p=state.p,t=state.t;basis(cam(p));
  const sky=g.createLinearGradient(0,0,0,H);sky.addColorStop(0,`rgb(${SKY_TOP})`);sky.addColorStop(.55,`rgb(${SKY_LOW})`);sky.addColorStop(1,`rgb(${SKY_LOW})`);g.fillStyle=sky;g.fillRect(0,0,W,H);
  // distant hills
  g.fillStyle='rgba(150,180,170,.35)';const hz=proj(toCam(V(C.pos[0]+C.f[0]*400,0,C.pos[2]+C.f[2]*400)))[1];g.beginPath();g.moveTo(0,hz);for(let x=0;x<=W;x+=40)g.lineTo(x,hz-18-Math.sin(x*.012+1)*14-Math.sin(x*.031)*6);g.lineTo(W,H);g.lineTo(0,H);g.fill();
  const NEAR=.6,draw=(f,extra)=>{const cs=f.pts.map(toCam);if(cs.some(c=>c[2]<NEAR))return null;const sp=cs.map(proj);const d=cs.reduce((a,c)=>a+c[2],0)/cs.length;return {f,sp,d,cs,extra}};
  // ground pass
  const gl=[];for(const f of grd){const r=draw(f);if(r)gl.push(r)}gl.sort((a,b)=>b.d-a.d);
  for(const r of gl){poly(r.sp);g.fillStyle=shade(r.f.col,r.f.n,r.d);g.fill();if(r.f.dash){const m=r.f.pts;const a=toCam(V(m[0][0]+1,.04,2)),b=toCam(V(m[0][0]+5,.04,2));if(a[2]>NEAR&&b[2]>NEAR){const A=proj(a),B=proj(b);g.strokeStyle='rgba(255,255,255,.85)';g.lineWidth=Math.max(.6,120/r.d);g.beginPath();g.moveTo(A[0],A[1]);g.lineTo(B[0],B[1]);g.stroke()}}}
  const dy=dyn(p,t);g.fillStyle='rgba(30,45,80,.16)';for(const s of shadows.concat(dy.shadow)){const cs=s.map(toCam);if(cs.some(c=>c[2]<NEAR))continue;poly(cs.map(proj));g.fill()}
  // solid pass, depth sorted together with people and effects
  const L=[];for(const f of statics.concat(dy.faces)){const c0=toCam(f.pts[0]);if(dot(f.n,sub(C.pos,f.pts[0]))<=0)continue;const r=draw(f);if(r)L.push(r)}
  PEOPLE.forEach(P=>{let x=P.x;if(P.w)x=P.x+((t*P.w*P.dir+100)%40)-20;const c=toCam(V(x,0,P.z));if(c[2]<NEAR)return;L.push({person:P,c,d:c[2]})});
  // reminders flying from workshop to tower, then the case, then money home
  const flyA=seg(p,.55,.72),flyB=seg(p,.84,1);
  if(flyA>0&&flyA<1)for(let i=0;i<5;i++){const q=((t*.35+i/5)%1),x=lerp(-34,36,q),y=9+Math.sin(q*Math.PI)*14,z=lerp(-6,-8,q);const c=toCam(V(x,y,z));if(c[2]>NEAR)L.push({plane:i,c,d:c[2],q})}
  if(flyB>0)for(let i=0;i<12;i++){const q=(state.t*.28+i/12)%1,x=lerp(38,-36,q),y=4+Math.sin(q*Math.PI)*16,z=lerp(-6,-4,q)+Math.sin(i)*1.4;if(q<=0||q>=1)continue;const c=toCam(V(x,y,z));if(c[2]>NEAR)L.push({coin:i,c,d:c[2]})}
  const caseOn=seg(p,.7,.78)*(1-seg(p,.9,.95));if(caseOn>0){const c=toCam(V(0,17+Math.sin(t*2)*.4,-37));if(c[2]>NEAR)L.push({file:1,c,d:c[2],a:caseOn})}
  L.sort((a,b)=>b.d-a.d);
  for(const r of L){if(r.f){poly(r.sp);g.fillStyle=shade(r.f.col,r.f.n,r.d,r.f===undefined?0:0);g.fill();g.strokeStyle='rgba(30,40,70,.10)';g.lineWidth=.6;g.stroke();if(r.f.tex)texture(r.f,r.sp);continue}
   const s=focal/r.c[2],P=proj(r.c);
   if(r.person)drawPerson(g,r.person,P[0],P[1],s,t);
   else if(r.plane!==undefined){const k=s*1.6;g.fillStyle='#ffffff';g.strokeStyle='#10343b';g.lineWidth=Math.max(.6,k*.08);g.beginPath();g.moveTo(P[0]+k,P[1]);g.lineTo(P[0]-k,P[1]-k*.55);g.lineTo(P[0]-k*.45,P[1]);g.lineTo(P[0]-k,P[1]+k*.55);g.closePath();g.fill();g.stroke();
    if(r.plane%2===0&&k>6){g.font=`600 ${Math.max(9,k*.9)}px "Noto Sans Devanagari","Space Grotesk",sans-serif`;g.fillStyle='rgba(16,52,59,.85)';g.textAlign='center';g.fillText(state.msgs[r.plane%state.msgs.length],P[0],P[1]-k*1.1)}}
   else if(r.coin!==undefined){const k=s*.9;g.fillStyle='#f2b134';g.strokeStyle='#b8801d';g.lineWidth=Math.max(.6,k*.15);g.beginPath();g.ellipse(P[0],P[1],k,k*.92,0,0,7);g.fill();g.stroke();g.fillStyle='#6b4a12';g.font=`700 ${k*1.1}px "Space Grotesk",sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText('₹',P[0],P[1]+k*.05);g.textBaseline='alphabetic'}
   else if(r.file){const k=s*3;g.globalAlpha=r.a;g.fillStyle='#ffffff';g.strokeStyle='#10343b';g.lineWidth=Math.max(1,k*.04);g.fillRect(P[0]-k*.7,P[1]-k,k*1.4,k*1.8);g.strokeRect(P[0]-k*.7,P[1]-k,k*1.4,k*1.8);g.fillStyle='#d1495b';g.fillRect(P[0]-k*.7,P[1]-k,k*1.4,k*.32);
    g.fillStyle='#10343b';for(let i=0;i<5;i++)g.fillRect(P[0]-k*.5,P[1]-k*.5+i*k*.26,k*(i===4?.5:1),k*.07);g.globalAlpha=1}}
  // light haze near the horizon
  const hzG=g.createLinearGradient(0,hz-60,0,hz+40);hzG.addColorStop(0,'rgba(243,246,251,0)');hzG.addColorStop(.6,'rgba(243,246,251,.55)');hzG.addColorStop(1,'rgba(243,246,251,0)');g.fillStyle=hzG;g.fillRect(0,hz-60,W,100)}
 let raf=0,last=performance.now(),vis=true,dirty=true;const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
 function loop(n){raf=0;const dt=Math.min(.05,(n-last)/1000);last=n;if(!reduce)state.t+=dt;if(state.auto&&!reduce)state.p=(state.p+dt*state.auto)%1;try{frame()}catch(e){console.warn(e)}if(vis&&!document.hidden)raf=requestAnimationFrame(loop)}
 function kick(){if(!raf&&vis&&!document.hidden){last=performance.now();raf=requestAnimationFrame(loop)}}
 size();addEventListener('resize',()=>{size();kick()});document.addEventListener('visibilitychange',kick);
 if('IntersectionObserver' in window)new IntersectionObserver(es=>{vis=es[0].isIntersecting;kick()}).observe(canvas);
 canvas.parentElement.addEventListener('pointermove',e=>{const q=canvas.getBoundingClientRect();state.px=((e.clientX-q.left)/q.width-.5);state.py=((e.clientY-q.top)/q.height-.5);kick()},{passive:true});
 kick();
 return {set(o){Object.assign(state,o);kick()},state,frame}}
window.NT3D={create};
})();
