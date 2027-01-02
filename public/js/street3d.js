/* Live 3D over the path-traced places: Rocketbox people walking and traffic driving, drawn every frame in WebGL.
   The camera, sun and a depth image come from the same Blender camera as the still behind, so the live people stand
   on the same pavement, fall into the same light, and pass behind poles, trees and tempos the way they would in the set. */
import * as THREE from 'three';
import {GLTFLoader} from '/vendor/three/loaders/GLTFLoader.js';
import {clone as skClone} from '/vendor/three/utils/SkeletonUtils.js';
import {mergeGeometries} from '/vendor/three/utils/BufferGeometryUtils.js';

const BASE='/img/street/3d/',V='?v=2',ORDER=['morn','deliv','noon','late','dusk','night','next'];
const CEN={morn:.6,deliv:.6,noon:.6,late:.58,dusk:.55,night:.5,next:.6};
// light for each moment, judged against the still: sun strength and colour, sky fill, exposure
const LIGHT={morn:{s:2.2,sc:0xffe2c0,h:1.1,hc:0xcfe0ff,g:0x8a7a66,e:1.0,sh:.22},deliv:{s:2.8,sc:0xfff1de,h:1.15,hc:0xd6e6ff,g:0x8d8170,e:1.0,sh:.3},
 noon:{s:3.0,sc:0xffffff,h:1.2,hc:0xdfeaff,g:0x8f8a80,e:.95,sh:.32},late:{s:1.8,sc:0xffc98f,h:.95,hc:0xc9d6f0,g:0x7a6a58,e:1.0,sh:.22},
 dusk:{s:.7,sc:0xff9a5a,h:.6,hc:0x9fb0d8,g:0x5a4a40,e:1.15,sh:.12},night:{s:0,sc:0xffd9a0,h:.22,hc:0x6f84b8,g:0x2a241e,e:1.3,sh:.1,lamp:1.6},next:{s:2.2,sc:0xffe2c0,h:1.1,hc:0xcfe0ff,g:0x8a7a66,e:1.0,sh:.22}};
const PEOPLE=['m17','f10','wood','m07','f11','m10'];

const DBG=/dbg/.test(location.search);let dbgEl=null;
export function log(...a){if(!DBG)return;if(!dbgEl){dbgEl=document.createElement('pre');dbgEl.id='dbg3d';dbgEl.style.cssText='position:fixed;left:8px;top:70px;z-index:9999;background:#000c;color:#0f0;font:11px monospace;padding:6px;max-width:520px;white-space:pre-wrap;pointer-events:none';document.body.append(dbgEl)}dbgEl.textContent+=a.join(' ')+'\n'}
if(DBG){addEventListener('error',e=>log('ERR',e.message,e.filename,e.lineno));addEventListener('unhandledrejection',e=>log('REJ',String(e.reason&&e.reason.stack||e.reason)))}
export function start(box,{small}){
  log('start small='+small);
  let nF=0,cams=null,cur=-1,want=0,fade=0,alive=true,lastT=performance.now(),need=true;
  const DPR=Math.min(devicePixelRatio||1,small?1:1.25);
  const renderer=new THREE.WebGLRenderer({antialias:DPR<1.5,alpha:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(DPR);let tier=0,acc=0,accN=0,lastDraw=0;renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.toneMapping=THREE.AgXToneMapping;renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;renderer.shadowMap.autoUpdate=true;
  const cv=renderer.domElement;cv.className='live3d';box.append(cv);
  const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(40,16/9,.1,400);
  const hemi=new THREE.HemisphereLight(0xcfe0ff,0x8a7a66,1),sun=new THREE.DirectionalLight(0xffffff,2),lamp=new THREE.DirectionalLight(0xffd9a0,0);
  sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);sun.shadow.radius=3;sun.shadow.bias=-.0004;sun.shadow.normalBias=.02;
  Object.assign(sun.shadow.camera,{left:-30,right:30,top:12,bottom:-12,near:1,far:120});scene.add(hemi,sun,sun.target,lamp,lamp.target);
  // ground that only catches shadows: the pavement (Blender y -3..0 at 0.17 m) and the road
  const shMat=new THREE.ShadowMaterial({opacity:.25});
  const pave=new THREE.Mesh(new THREE.PlaneGeometry(120,3.2),shMat);pave.rotation.x=-Math.PI/2;pave.position.set(0,.171,1.5);pave.receiveShadow=true;
  const road=new THREE.Mesh(new THREE.PlaneGeometry(120,11),shMat);road.rotation.x=-Math.PI/2;road.position.set(0,.005,8.6);road.receiveShadow=true;scene.add(pave,road);
  // a soft contact shadow under every walker and vehicle, the darkening real feet and tyres always have
  const blobTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,2,32,32,31);r.addColorStop(0,'rgba(0,0,0,.55)');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
  const blobMat=new THREE.MeshBasicMaterial({map:blobTex,transparent:true,depthWrite:false});
  // depth of the still, used to hide the live layer behind poles, trees and parked vehicles
  const U={uDepth:{value:null},uPlate:{value:new THREE.Vector4(0,0,1,1)},uCv:{value:new THREE.Vector3(1,1,1)}};
  function occlude(mat){mat.onBeforeCompile=sh=>{Object.assign(sh.uniforms,U);
    sh.fragmentShader=sh.fragmentShader.replace('void main() {',`uniform sampler2D uDepth;uniform vec4 uPlate;uniform vec3 uCv;
void main() {
 {vec2 px=gl_FragCoord.xy/uCv.z;float yTop=uCv.y-px.y;vec2 uv=vec2((px.x+uPlate.x)/uPlate.z,1.-(yTop+uPlate.y)/uPlate.w);
  vec3 t=texture2D(uDepth,uv).rgb;float d=(t.r*65280.+t.g*255.)/65535.*120.;
  if(d>.05&&d<vViewPosition.z-.35)discard;}`)};mat.needsUpdate=true}
  const loader=new GLTFLoader(),models={},mixers=[],movers=[];let clipWalk={};
  const load=u=>new Promise((res,rej)=>loader.load(BASE+u+V,res,undefined,rej));
  function prep(root){root.traverse(o=>{if(o.isMesh){o.castShadow=true;o.frustumCulled=false;const ms=Array.isArray(o.material)?o.material:[o.material];ms.forEach(m=>{if(m.map)m.map.anisotropy=2;if(m.transmission){m.transmission=0;m.color.set(0x1c2226);m.roughness=.06;m.metalness=.2;m.opacity=1}m.transparent=false;m.depthWrite=true;m.depthTest=true;m.opacity=1;if(m.alphaMap||/opacity|hair|lash/i.test(m.name||''))m.alphaTest=.5;m.side=THREE.FrontSide;occlude(m)})}})}
  function merge(root){root.updateMatrixWorld(true);const inv=new THREE.Matrix4().copy(root.matrixWorld).invert(),G={};
    root.traverse(o=>{if(!o.isMesh||o.isSkinnedMesh)return;const g=o.geometry.clone();g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv,o.matrixWorld));
      const k=o.material.uuid+'|'+Object.keys(g.attributes).sort().join(',')+'|'+!!g.index;(G[k]=G[k]||{m:o.material,g:[]}).g.push(g)});
    const out=new THREE.Group();for(const k in G){let mg=null;try{mg=mergeGeometries(G[k].g,false)}catch(e){}
      if(mg)out.add(new THREE.Mesh(mg,G[k].m));else G[k].g.forEach(g=>out.add(new THREE.Mesh(g,G[k].m)))}
    log('car merged',Object.keys(G).length);return out}
  function addBlob(obj,w,l){const b=new THREE.Mesh(new THREE.PlaneGeometry(w,l),blobMat);b.rotation.x=-Math.PI/2;b.position.y=.01;obj.add(b)}
  // the scene's own still as the environment, so paint and skin pick up its colours
  const texL=new THREE.TextureLoader();let envTex=null;const pmrem=new THREE.PMREMGenerator(renderer);
  function fit(){const r=box.getBoundingClientRect(),cw=Math.max(1,r.width),ch=Math.max(1,r.height);renderer.setSize(cw,ch,false);cv.style.width=cw+'px';cv.style.height=ch+'px';
    if(!cams||cur<0)return;const c=cams[ORDER[cur]],W=c.W,H=c.H,s=Math.max(cw/W,ch/H),Wp=W*s,Hp=H*s,posX=small?CEN[ORDER[cur]]:.5,offX=(Wp-cw)*posX,offY=(Hp-ch)*.5;
    camera.aspect=W/H;camera.fov=2*Math.atan((c.sensor*H/W)/2/c.lens)*180/Math.PI;camera.updateProjectionMatrix();
    const P=camera.projectionMatrix;P.elements[8]+=2*c.shift[0];P.elements[9]+=2*c.shift[1]*W/H;
    const M=new THREE.Matrix4().set(Wp/cw,0,0,Wp/cw-2*offX/cw-1, 0,Hp/ch,0,1-Hp/ch+2*offY/ch, 0,0,1,0, 0,0,0,1);P.premultiply(M);camera.projectionMatrixInverse.copy(P).invert();
    U.uPlate.value.set(offX,offY,Wp,Hp);U.uCv.value.set(cw,ch,renderer.getPixelRatio());need=true}
  function place(i){cur=i;const n=ORDER[i],c=cams[n],L=LIGHT[n];
    camera.position.fromArray(c.pos);camera.up.fromArray(c.up);camera.lookAt(new THREE.Vector3().fromArray(c.pos).add(new THREE.Vector3().fromArray(c.fwd)));camera.updateMatrixWorld();
    const sd=new THREE.Vector3().fromArray(c.sun).normalize();sun.position.copy(sd.clone().multiplyScalar(60).add(new THREE.Vector3(camera.position.x+12,0,2)));sun.target.position.set(camera.position.x+12,0,2);
    sun.intensity=L.s;sun.color.set(L.sc);sun.castShadow=L.s>.5;hemi.intensity=L.h;hemi.color.set(L.hc);hemi.groundColor.set(L.g);renderer.toneMappingExposure=L.e;shMat.opacity=L.sh;
    lamp.intensity=L.lamp||0;lamp.position.set(camera.position.x+10,9,-1);lamp.target.position.set(camera.position.x+10,0,2);
    const d=texL.load(BASE+'d_'+n+'.png'+V,()=>need=true);d.minFilter=d.magFilter=THREE.NearestFilter;d.generateMipmaps=false;d.colorSpace=THREE.NoColorSpace;U.uDepth.value=d;
    texL.load('/img/street/'+n+'.jpg?v=5',t=>{t.mapping=THREE.EquirectangularReflectionMapping;t.colorSpace=THREE.SRGBColorSpace;if(envTex)envTex.dispose();envTex=pmrem.fromEquirectangular(t).texture;scene.environment=envTex;scene.environmentIntensity=.35;t.dispose();need=true});
    fit();layout()}
  // walkers on the pavement, traffic on the road; positions wrap so the street never empties
  const rnd=(a,b)=>a+Math.random()*(b-a);
  // every lane keeps one direction and one speed, and its members start evenly spaced, so nobody walks or drives through anybody
  const PL=[{z:.9,dir:-1,v:1.05},{z:1.65,dir:1,v:1.15},{z:2.4,dir:-1,v:.95},{z:3.5,dir:1,v:1.1}],VL=[{z:5.8,dir:1,v:7.5},{z:9.5,dir:-1,v:6.5}];
  const SPAN={p:[-34,28],v:[-50,42]};
  function layout(){movers.forEach(m=>{const [lo,hi]=SPAN[m.kind],w=hi-lo;m.x=lo+w*(m.slot+.5)/m.of+rnd(-1,1)*(m.kind==='p'?2.5:4);m.obj.position.x=m.x})}
  function spawn(){const n=small?8:12,per=Math.ceil(n/PL.length);
    for(let i=0;i<n;i++){const k=PEOPLE[i%PEOPLE.length],src=models['p_'+k]||models[Object.keys(models).find(q=>q.startsWith('p_'))];if(!src)continue;
      const L=PL[i%PL.length],slot=Math.floor(i/PL.length),o=skClone(src.scene);prep(o);addBlob(o,.7,.7);
      o.rotation.y=L.dir>0?Math.PI/2:-Math.PI/2;o.position.set(0,L.z>3?.005:.17,L.z);scene.add(o);
      const mx=new THREE.AnimationMixer(o),clip=src.animations.find(c=>c.name==='walk')||src.animations[0],act=mx.clipAction(clip);act.play();act.time=Math.random()*clip.duration;act.timeScale=L.v/1.03;
      mixers.push(mx);movers.push({obj:o,x:0,dir:L.dir,v:L.v,kind:'p',slot,of:per})}}
  function traffic(){const src=models.v_car;if(!src)return;const base=merge(src.scene),COL=['#e8e8e4','#2b2d30','#9a9ea3','#7a1713'];
    COL.forEach((col,i)=>{const L=VL[i%2],o=base.clone(true);o.traverse(m=>{if(m.isMesh&&/^Paint 1/i.test(m.material.name||'')){m.material=m.material.clone();m.material.color.set(col)}});prep(o);addBlob(o,4.6,2.1);
      o.position.set(0,0,L.z);o.rotation.y=L.dir>0?0:Math.PI;scene.add(o);movers.push({obj:o,x:0,dir:L.dir,v:L.v,kind:'v',slot:Math.floor(i/2),of:2})});layout()}
  function step(dt){mixers.forEach(m=>m.update(dt));movers.forEach(m=>{const [lo,hi]=SPAN[m.kind];m.x+=m.dir*m.v*dt;if(m.x>hi)m.x-=hi-lo;if(m.x<lo)m.x+=hi-lo;m.obj.position.x=m.x})}
  // quality steps down by itself if frames run slow: shadows off, then fewer pixels, then half the walkers
  function lower(){tier++;log('tier',tier);if(tier===1){renderer.shadowMap.enabled=false;sun.castShadow=false;scene.traverse(o=>{if(o.material)[].concat(o.material).forEach(m=>m.needsUpdate=true)})}
    else if(tier===2){renderer.setPixelRatio(Math.max(.75,DPR*.7));fit()}
    else if(tier===3){movers.filter((m,i)=>m.kind==='p'&&i%2).forEach(m=>m.obj.visible=false)}}
  function frame(now){if(!alive)return;requestAnimationFrame(frame);
    const vis=box.getBoundingClientRect().bottom>0&&!document.hidden;if(!vis||!cams){lastT=now;return}
    if(now-lastDraw<31)return;const dt=Math.min(.05,(now-lastT)/1000);lastT=now;lastDraw=now;
    const i=Math.max(0,Math.min(6,Math.round(want)));if(i!==cur)place(i);
    const a=Math.abs(want-i)<.22?1:0;if(a!==fade){fade=a;cv.style.opacity=a}
    if(!a)return;const t0=performance.now();step(dt);renderer.render(scene,camera);
    // measure the GPU as well: a frame gap far above 33 ms means it cannot keep up
    if(dt>0&&dt<.2){acc+=dt;accN++;if(accN>=45){if(acc/accN>.045&&tier<3)lower();acc=0;accN=0}}
    if(DBG&&(++nF%90===1))log('f'+nF,'cur',cur,'tier',tier,'dt',(dt*1000|0),'cpu',(performance.now()-t0).toFixed(1),'calls',renderer.info.render.calls,'tris',renderer.info.render.triangles)}
  addEventListener('resize',fit);
  log('gl',renderer.capabilities.isWebGL2,renderer.getContext().getParameter(renderer.getContext().VERSION));
  fetch(BASE+'cams.json'+V).then(r=>r.json()).then(async j=>{cams=j;log('cams',Object.keys(j).length);place(Math.round(want));requestAnimationFrame(frame);
    const people=await Promise.all(PEOPLE.slice(0,small?4:6).map(k=>load('p_'+k+'.glb').then(g=>models['p_'+k]=g).catch(e=>log('glb fail',k,e&&e.message))));log('people',Object.keys(models).join(','));spawn();layout();
    await Promise.all(['v_car'].map(k=>load(k+'.glb').then(g=>models[k]=g).catch(e=>log('glb fail',k,e&&e.message))));log('veh',Object.keys(models).join(','));traffic()}).catch(e=>log('load fail',e&&e.stack||e));
  return {set(at){want=at},stop(){alive=false;cv.remove()}};
}
