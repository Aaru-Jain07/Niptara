/* The real town, drawn live in the browser. Building outlines and heights are Overture Maps' (OpenStreetMap, Google Open Buildings,
   Microsoft); the ground is Esri's satellite picture; the sun stands where it really stands over Bhiwandi right now.
   Buildings with no published height are drawn low (4 m) and pale, never guessed tall. Works without WebGL (canvas 2D). */
(function(){
const D2R=Math.PI/180,Z=17,TILE='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/';
function sun(lat,lon,date){const d=date||new Date(),jd=d.getTime()/864e5+2440587.5,n=jd-2451545,L=(280.46+0.9856474*n)%360,g=(357.528+0.9856003*n)%360*D2R,lam=(L+1.915*Math.sin(g)+0.02*Math.sin(2*g))*D2R,eps=23.439*D2R,
 ra=Math.atan2(Math.cos(eps)*Math.sin(lam),Math.cos(lam)),dec=Math.asin(Math.sin(eps)*Math.sin(lam)),gmst=(280.46061837+360.98564736629*n)%360,ha=(gmst+lon)*D2R-ra,la=lat*D2R,
 el=Math.asin(Math.sin(la)*Math.sin(dec)+Math.cos(la)*Math.cos(dec)*Math.cos(ha)),az=Math.atan2(-Math.sin(ha),Math.tan(dec)*Math.cos(la)-Math.sin(la)*Math.cos(ha));return {el,az}}// az from north, clockwise
function tileXY(lat,lon){const n=2**Z;return [(lon+180)/360*n,(1-Math.asinh(Math.tan(lat*D2R))/Math.PI)/2*n]}
function tileLL(x,y){const n=2**Z;return [Math.atan(Math.sinh(Math.PI*(1-2*y/n)))/D2R,x/n*360-180]}
function hash(i){let h=i*2654435761>>>0;return (h%1000)/1000}
function create(cv,data,opt={}){const ctx=cv.getContext('2d');const A={};let cur=null,raf=0,dirty=true,alive=true,t0=performance.now(),mx=0,tx=0,tiles=0,tileFail=0;
 for(const k in data){const a=data[k],kx=111320*Math.cos(a.lat*D2R),ky=110540;a.kx=kx;a.ky=ky;a.B=a.b.map((r,i)=>{const h=r[0],src=r[1],P=[];for(let j=2;j<r.length;j+=2)P.push([r[j],r[j+1]]);let cx=0,cy=0;P.forEach(p=>{cx+=p[0];cy+=p[1]});cx/=P.length;cy/=P.length;
   const known=h>0,H=known?h:4,tone=hash(i);return {P,H,known,cx,cy,tone,src}});a.T=[];A[k]=a}
 function loadTiles(a){if(a.loaded)return;a.loaded=true;const [fx,fy]=tileXY(a.lat,a.lon),R=3;for(let dx=-R;dx<=R;dx++)for(let dy=-R;dy<=R;dy++){const x=Math.floor(fx)+dx,y=Math.floor(fy)+dy,im=new Image();im.crossOrigin='anonymous';
   const [la0,lo0]=tileLL(x,y),[la1,lo1]=tileLL(x+1,y+1),t={im,ok:false,x0:(lo0-a.lon)*a.kx,y0:(la0-a.lat)*a.ky,x1:(lo1-a.lon)*a.kx,y1:(la1-a.lat)*a.ky};im.onload=()=>{t.ok=true;tiles++;paint(a,t);dirty=true;kick()};im.onerror=()=>{tileFail++};im.src=TILE+Z+'/'+y+'/'+x;a.T.push(t)}}
 function paint(a,t){if(!a.G){const [fx,fy]=tileXY(a.lat,a.lon),R=3,x0=Math.floor(fx)-R,y0=Math.floor(fy)-R,[la0,lo0]=tileLL(x0,y0),[la1,lo1]=tileLL(x0+2*R+1,y0+2*R+1);
   a.G=document.createElement('canvas');a.G.width=a.G.height=256*(2*R+1)>>0;a.gx0=(lo0-a.lon)*a.kx;a.gy0=(la0-a.lat)*a.ky;a.gx1=(lo1-a.lon)*a.kx;a.gy1=(la1-a.lat)*a.ky;a.g=a.G.getContext('2d');a.g.fillStyle='#b9ab8f';a.g.fillRect(0,0,a.G.width,a.G.height)}
  const W=a.G.width,sx=W/(a.gx1-a.gx0),sy=W/(a.gy1-a.gy0);a.g.drawImage(t.im,(t.x0-a.gx0)*sx,(t.y0-a.gy0)*sy,(t.x1-t.x0)*sx+0.6,(t.y1-t.y0)*sy+0.6)}
 // camera
 let cam={area:Object.keys(A)[0],cx:0,cy:0,yaw:-0.5,pitch:0.62,scale:1.2,haze:0},tgt={...cam};
 function size(){const r=Math.min(devicePixelRatio||1,1.5);cv.width=Math.round(cv.clientWidth*r);cv.height=Math.round(cv.clientHeight*r);dirty=true;kick()}
 function proj(x,y,z,c,W,H){const s=c.scale*W/1000,cs=Math.cos(c.yaw),sn=Math.sin(c.yaw),u=(x-c.cx)*cs-(y-c.cy)*sn,v=(x-c.cx)*sn+(y-c.cy)*cs;return [W/2+u*s,H*0.56-(v*Math.sin(c.pitch)+z*Math.cos(c.pitch))*s,v]}
 function ground(c,W,H,z,clip){const s=c.scale*W/1000,cs=Math.cos(c.yaw),sn=Math.sin(c.yaw),sp=Math.sin(c.pitch),cp=Math.cos(c.pitch);
   // affine: screenX = W/2 + s*((x-cx)cs - (y-cy)sn); screenY = H*.56 - s*(((x-cx)sn + (y-cy)cs)sp + z cp)
   return [s*cs,-s*sn*sp,-s*sn,-s*cs*sp,W/2-s*(c.cx*cs-c.cy*sn),H*0.56-s*(-(c.cx*sn+c.cy*cs)*sp+z*cp)]}
 function drawTiles(a,c,W,H,z){if(!a.G)return;const m=ground(c,W,H,z),S=a.G.width;ctx.save();ctx.transform(m[0],m[1],m[2],m[3],m[4],m[5]);ctx.transform((a.gx1-a.gx0)/S,0,0,(a.gy1-a.gy0)/S,a.gx0,a.gy0);ctx.drawImage(a.G,0,0);ctx.restore()}
 function frame(now){raf=0;now=now||performance.now();if(!alive)return;const W=cv.width,H=cv.height;if(!W||!H)return;
  // ease camera toward target, with a slow live drift so the town breathes
  const k=0.085;for(const f of['cx','cy','yaw','pitch','scale','haze'])cam[f]+= (tgt[f]-cam[f])*k;if(cam.area!==tgt.area&&cam.haze>0.92){cam.area=tgt.area;cam.cx=tgt.cx;cam.cy=tgt.cy}
  tx+=(mx-tx)*0.06;const drift=Math.sin((now-t0)/9000)*0.05;const c={...cam,yaw:cam.yaw+drift+tx*0.12};const a=A[c.area];loadTiles(a);
  const S=sun(a.lat,a.lon,opt.date&&opt.date()),day=Math.max(0,Math.sin(S.el)),night=S.el<-0.05;let lit=0;
  // sky
  const g=ctx.createLinearGradient(0,0,0,H);if(night){g.addColorStop(0,'#0b1628');g.addColorStop(1,'#283a52')}else{const warm=Math.max(0,1-day*3);g.addColorStop(0,`rgb(${120+warm*60|0},${170-warm*40|0},${220-warm*80|0})`);g.addColorStop(1,`rgb(${235},${220-warm*30|0},${200-warm*50|0})`)}
  ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  ctx.fillStyle=night?'#2b3340':'#b9ab8f';ctx.save();const m0=ground(c,W,H,0);ctx.transform(...m0);ctx.fillRect(-1400,-1400,2800,2800);ctx.restore();
  drawTiles(a,c,W,H,0);
  // night and dusk: darken the daytime picture the way the street really looks after sunset
  const dusk=Math.max(0,Math.min(1,(0.06-S.el)/0.16));if(dusk>0){ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle=`rgba(10,18,38,${0.62*dusk})`;ctx.fillRect(0,0,W,H)}
  // light
  const sx=Math.sin(S.az),sy=Math.cos(S.az),el=Math.max(0.12,S.el),len=1/Math.tan(el);
  // shadows
  ctx.fillStyle=`rgba(20,22,30,${night?0.0:0.38*Math.min(1,day*2+0.3)})`;ctx.beginPath();
  for(const b of a.B){const off=b.H*len;for(let i=0;i<b.P.length;i++){const p=b.P[i],[X,Y]=proj(p[0]-sx*off,p[1]-sy*off,0,c,W,H);i?ctx.lineTo(X,Y):ctx.moveTo(X,Y)}ctx.closePath()}ctx.fill();
  // buildings, far to near
  const cs=Math.cos(c.yaw),sn=Math.sin(c.yaw);const L=a.B.map(b=>({b,v:(b.cx-c.cx)*sn+(b.cy-c.cy)*cs})).sort((p,q)=>q.v-p.v);
  for(const {b} of L){const top=b.P.map(p=>proj(p[0],p[1],b.H,c,W,H)),bot=b.P.map(p=>proj(p[0],p[1],0,c,W,H));
   const base=b.known?[188+b.tone*40,184+b.tone*36,176+b.tone*30]:[206,196,178];
   for(let i=0;i<b.P.length;i++){const j=(i+1)%b.P.length,p=b.P[i],q=b.P[j],ex=q[0]-p[0],ey=q[1]-p[1],nx=ey,ny=-ex;// outward if polygon is clockwise; test against view
    const vu=nx*sn+ny*cs;if(vu>0)continue;// faces away from the viewer
    const nl=Math.hypot(nx,ny)||1,lam=Math.max(0,(nx*sx+ny*sy)/nl),f=night?0.35:0.55+0.45*lam*day;
    ctx.fillStyle=`rgb(${base[0]*f|0},${base[1]*f|0},${base[2]*f|0})`;ctx.beginPath();ctx.moveTo(bot[i][0],bot[i][1]);ctx.lineTo(bot[j][0],bot[j][1]);ctx.lineTo(top[j][0],top[j][1]);ctx.lineTo(top[i][0],top[i][1]);ctx.closePath();ctx.fill();
    if(b.known&&b.H>12){// window bands on towers
     ctx.strokeStyle=night?'rgba(255,214,140,.55)':'rgba(40,60,80,.18)';ctx.lineWidth=1;const n=Math.min(40,b.H/3.2|0);ctx.beginPath();for(let s=1;s<n;s++){const t=s/n;ctx.moveTo(bot[i][0]+(top[i][0]-bot[i][0])*t,bot[i][1]+(top[i][1]-bot[i][1])*t);ctx.lineTo(bot[j][0]+(top[j][0]-bot[j][0])*t,bot[j][1]+(top[j][1]-bot[j][1])*t)}ctx.stroke()}}
   // roof: the real rooftop from the satellite picture, lifted to the roof height
   ctx.save();ctx.beginPath();top.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));ctx.closePath();ctx.clip();
   if(tiles&&b.H>8){drawTiles(a,c,W,H,b.H)}else{ctx.fillStyle=`rgba(${base[0]},${base[1]},${base[2]},${tiles?0.55:1})`;ctx.fill()}
   if(!b.known&&!night){ctx.fillStyle='rgba(255,250,240,.12)';ctx.fill()}
   if(night){ctx.fillStyle='rgba(10,18,38,.55)';ctx.fill();if(b.tone>0.45){const [X,Y]=proj(b.cx,b.cy,b.H,c,W,H),r=Math.min(devicePixelRatio||1,1.5)*(b.H>12?3:1.8);ctx.fillStyle=`rgba(255,${190+b.tone*40|0},120,${0.5+b.tone*0.4})`;ctx.fillRect(X-r,Y-r,2*r,2*r)}}
   ctx.restore()}
  if(night){ctx.globalCompositeOperation='lighter';for(const b of a.B){if(b.tone<0.82)continue;const [X,Y]=proj(b.cx,b.cy,b.H+1,c,W,H),R=14*(c.scale);const g2=ctx.createRadialGradient(X,Y,0,X,Y,R);g2.addColorStop(0,'rgba(255,190,110,.22)');g2.addColorStop(1,'rgba(255,190,110,0)');ctx.fillStyle=g2;ctx.fillRect(X-R,Y-R,2*R,2*R)}ctx.globalCompositeOperation='source-over'}
  // haze between places, and soft light
  if(c.haze>0.01){ctx.fillStyle=`rgba(246,238,226,${Math.min(1,c.haze)})`;ctx.fillRect(0,0,W,H)}
  
  // pins
  if(opt.pins)for(const p of opt.pins){if(p.area!==c.area)continue;const [X,Y]=proj(p.x,p.y,p.z||20,c,W,H);const [X0,Y0]=proj(p.x,p.y,0,c,W,H);const r=Math.min(devicePixelRatio||1,1.5);
   ctx.strokeStyle='rgba(16,52,59,.8)';ctx.lineWidth=2*r;ctx.beginPath();ctx.moveTo(X0,Y0);ctx.lineTo(X,Y);ctx.stroke();ctx.fillStyle=p.color||'#f0a23b';ctx.beginPath();ctx.arc(X,Y,7*r,0,7);ctx.fill();
   ctx.font=`600 ${13*r}px "Space Grotesk",sans-serif`;const w=ctx.measureText(p.label).width+16*r;ctx.fillStyle='rgba(255,253,249,.94)';ctx.fillRect(X+10*r,Y-13*r,w,26*r);ctx.fillStyle='#10343b';ctx.fillText(p.label,X+18*r,Y+5*r)}
  // moving truck on the supplier's street
  if(opt.route&&opt.route.area===c.area){const R=opt.route.pts,tt=((now-t0)/14000)%1,seg=tt*(R.length-1),i=Math.floor(seg),u=seg-i,x=R[i][0]+(R[i+1][0]-R[i][0])*u,y=R[i][1]+(R[i+1][1]-R[i][1])*u;const [X,Y]=proj(x,y,2,c,W,H),r=Math.min(devicePixelRatio||1,1.5);
   ctx.fillStyle='#fffdf9';ctx.strokeStyle='#10343b';ctx.lineWidth=1.5*r;ctx.beginPath();ctx.roundRect(X-9*r,Y-6*r,18*r,12*r,3*r);ctx.fill();ctx.stroke();ctx.fillStyle='#f0a23b';ctx.fillRect(X+4*r,Y-6*r,5*r,12*r)}
  if(opt.onSun)opt.onSun(S,c.area);
  const moving=['cx','cy','yaw','pitch','scale','haze'].some(f=>Math.abs(tgt[f]-cam[f])>1e-3)||cam.area!==tgt.area;
  dirty=false;if(!document.hidden&&visible){if(moving)raf=requestAnimationFrame(frame);else{raf=-1;setTimeout(()=>{raf=0;kick()},50)}}}
 let visible=true;if('IntersectionObserver' in window)new IntersectionObserver(e=>{visible=e[0].isIntersecting;if(visible)kick()}).observe(cv);
 function kick(){if(!raf&&alive&&!document.hidden&&visible)raf=requestAnimationFrame(frame)}
 document.addEventListener('visibilitychange',kick);addEventListener('resize',size);addEventListener('pointermove',e=>{mx=e.clientX/innerWidth-0.5},{passive:true});size();
 return {go(k){const areaChange=k.area!==tgt.area;tgt={...tgt,...k,haze:0};if(areaChange){tgt.haze=1;setTimeout(()=>{tgt.haze=0},420)}kick()},
  stats:()=>({tiles,tileFail,areas:Object.keys(A).map(k=>[k,A[k].B.length])}),stop(){alive=false}}}
window.NTREAL={create,sun};
})();
