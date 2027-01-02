(function(){
const {$,$$,t,api,inr,esc,short,fdate}=NT;
$$('select.lang').forEach(NT.langSelect);NT.apply();NT.munshi(null);
const RED=.1875,AMT=480000,AGREED=45;
/* the interest dial: drag round it, each day shows the real Section 16 interest */
function interest(late){if(late<=0)return 0;const m=Math.floor(late/30.4375),rest=late-m*30.4375;return AMT*(Math.pow(1+RED/12,m)*(1+RED*rest/365)-1)}
(function seal(){const svg=$('#sealSvg');if(!svg)return;const C=220,R=190,MAX=120,ticks=$('#ticks');let h='';
 for(let d=0;d<=MAX;d+=5){const a=(d/MAX)*Math.PI*2-Math.PI/2,big=d%15===0,r1=R-(big?16:9);h+=`<line class="tick${big?' big':''}" x1="${C+Math.cos(a)*r1}" y1="${C+Math.sin(a)*r1}" x2="${C+Math.cos(a)*R}" y2="${C+Math.sin(a)*R}"/>`;
  if(big&&d<MAX)h+=`<text class="tick-lab" text-anchor="middle" x="${C+Math.cos(a)*(R-30)}" y="${C+Math.sin(a)*(R-30)+4}">${d}</text>`}
 ticks.innerHTML=h;
 const arc=(d0,d1)=>{const a0=(d0/MAX)*Math.PI*2-Math.PI/2,a1=(d1/MAX)*Math.PI*2-Math.PI/2,r=R+10,large=(d1-d0)/MAX>.5?1:0;return `M${C+Math.cos(a0)*r} ${C+Math.sin(a0)*r}A${r} ${r} 0 ${large} 1 ${C+Math.cos(a1)*r} ${C+Math.sin(a1)*r}`};
 let cur=0,target=75;const needle=$('#needle'),day=$('#sealDay'),amt=$('#sealAmt'),lab=$('#sealLab'),due=$('#arcDue'),late=$('#arcLate');
 function draw(d){const a=(d/MAX)*Math.PI*2-Math.PI/2;needle.setAttribute('x2',C+Math.cos(a)*(R-6));needle.setAttribute('y2',C+Math.sin(a)*(R-6));
  due.setAttribute('d',arc(0,Math.min(d,AGREED)||.01));late.setAttribute('d',d>AGREED?arc(AGREED,d):'');
  const L=Math.round(d)-AGREED;day.textContent='Day '+Math.round(d);amt.textContent=L>0?inr(interest(L)):'₹0';lab.textContent=L>0?(L+' days late · interest owed'):(AGREED-Math.round(d))+' days to due date'}
 const mv=e=>{const q=svg.getBoundingClientRect(),x=e.clientX-q.left-q.width/2,y=e.clientY-q.top-q.height/2;let a=Math.atan2(y,x)+Math.PI/2;if(a<0)a+=Math.PI*2;target=a/(Math.PI*2)*MAX};svg.addEventListener('pointermove',mv);svg.addEventListener('pointerdown',mv);
 svg.addEventListener('pointerleave',()=>{target=75});
 (function loop(){cur+=(target-cur)*.12;draw(cur);requestAnimationFrame(loop)})();
})();
/* ---------- the 3D town story: one invoice, six acts, a question each ---------- */
const P=481440,late2int=late=>{if(late<=0)return 0;const m=Math.floor(late/30.4375);return P*(Math.pow(1+RED/12,m)*(1+RED*(late-m*30.4375)/365)-1)};
/* the town is path-traced offline (Blender Cycles: physical sky, soft sun shadows, haze, subsurface skin and leaves, wet-road reflections)
   into 60 frames along one camera path; scrolling scrubs through them with a cross-fade, and the canvas engine takes over if they fail */
function Frames(cv,n){const ctx=cv.getContext('2d'),small=Math.min(innerWidth,innerHeight*1.6)<820,dir=small?'/img/town/m/':'/img/town/',imgs=new Array(n);let p=0,mx=0,my=0,tx=0,ty=0,raf=0,dead=false,fails=0;
 const order=[];const seen=new Set();for(let s=16;s>=1;s=s>>1)for(let i=0;i<n;i+=s)if(!seen.has(i)){seen.add(i);order.push(i)}if(!seen.has(n-1))order.splice(1,0,n-1);
 let q=0;const next=()=>{if(q>=order.length||dead)return;const i=order[q++],im=new Image();im.decoding='async';im.onload=()=>{imgs[i]=im;kick();next()};im.onerror=()=>{if(++fails>3&&!imgs.some(Boolean)){dead=true;fallback()}next()};im.src=dir+'f'+String(i).padStart(3,'0')+'.jpg?v=5'};
 for(let k=0;k<3;k++)next();
 function near(i){for(let d=0;d<n;d++){if(imgs[i-d])return imgs[i-d];if(imgs[i+d])return imgs[i+d]}return null}
 function size(){const r=Math.min(devicePixelRatio||1,1.5);cv.width=Math.round(cv.clientWidth*r);cv.height=Math.round(cv.clientHeight*r);kick()}
 function cover(im,a){const W=cv.width,H=cv.height,k=Math.max(W/im.width,H/im.height)*1.06,w=im.width*k,h=im.height*k;ctx.globalAlpha=a;ctx.drawImage(im,(W-w)/2+tx*W*0.02,(H-h)/2+ty*H*0.02,w,h)}
 function draw(){raf=0;if(dead)return;tx+=(mx-tx)*0.08;ty+=(my-ty)*0.08;const f=p*(n-1),a=Math.floor(f),t=f-a,A=near(a),B=near(Math.min(n-1,a+1));if(!A)return;ctx.globalAlpha=1;cover(A,1);if(B&&B!==A&&t>0.01)cover(B,t);ctx.globalAlpha=1;if(Math.abs(mx-tx)+Math.abs(my-ty)>0.002)kick()}
 function kick(){if(!raf&&!document.hidden)raf=requestAnimationFrame(draw)}
 addEventListener('resize',size);addEventListener('pointermove',e=>{mx=(e.clientX/innerWidth-0.5);my=(e.clientY/innerHeight-0.5);kick()},{passive:true});size();
 return {set(o){if(o.p!=null&&o.p!==p){p=o.p;kick()}},stop(){dead=true},get dead(){return dead}}}
/* a photoreal clip, if one is added at /video/town-wide.mp4 (and town-tall.mp4 for phones), takes over from the frames */
function Clip(cv,src){const v=document.createElement('video');v.muted=true;v.playsInline=true;v.preload='auto';v.src=src;const ctx=cv.getContext('2d');let p=0,t=0,raf=0,ok=false;
 v.addEventListener('loadeddata',()=>{ok=true;kick()});function size(){const r=Math.min(devicePixelRatio||1,1.5);cv.width=Math.round(cv.clientWidth*r);cv.height=Math.round(cv.clientHeight*r);kick()}
 function draw(){raf=0;if(!ok||!v.duration)return;const tg=p*(v.duration-0.05);t+=(tg-t)*0.12;if(Math.abs(v.currentTime-t)>1/30)v.currentTime=t;const W=cv.width,H=cv.height,k=Math.max(W/v.videoWidth,H/v.videoHeight),w=v.videoWidth*k,h=v.videoHeight*k;ctx.drawImage(v,(W-w)/2,(H-h)/2,w,h);if(Math.abs(tg-t)>0.01)kick()}
 function kick(){if(!raf&&!document.hidden)raf=requestAnimationFrame(draw)}v.addEventListener('seeked',kick);addEventListener('resize',size);size();return {set(o){if(o.p!=null){p=o.p;kick()}}}}
let town=null;function fallback(){try{town=NT3D.create($('#town'))}catch(e){console.warn(e);document.body.classList.add('no3d')}}
/* the real town: Overture building outlines and heights over Esri satellite, lit by the sun where it stands right now (realtown.js).
   The Blender frames stay as the fallback if the building data can't load. */
const SHOTS=[{area:'bhiwandi',cx:0,cy:-30,yaw:-0.45,pitch:0.78,scale:0.95},{area:'bhiwandi',cx:4,cy:-73,yaw:-0.2,pitch:0.66,scale:2.3},{area:'bhiwandi',cx:60,cy:-10,yaw:0.35,pitch:0.82,scale:1.35},
 {area:'thane',cx:360,cy:110,yaw:-0.6,pitch:0.58,scale:1.45},{area:'thane',cx:410,cy:140,yaw:0.25,pitch:0.52,scale:2.5},{area:'belapur',cx:6,cy:12,yaw:-0.3,pitch:0.74,scale:1.5},{area:'bhiwandi',cx:4,cy:-73,yaw:0.55,pitch:0.8,scale:1.25}];
const PLACE={bhiwandi:'Bhiwandi',thane:'Ghodbunder Road, Thane',belapur:'CBD Belapur, Navi Mumbai'};
let real=null,lastShot=-1;
function startReal(){return fetch('/data/town.json?v=5').then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{if(town&&town.stop)town.stop();
 real=NTREAL.create($('#town'),d,{pins:[{area:'bhiwandi',x:4,y:-73,z:26,label:'Supplier’s workshop (sample firm)'},{area:'thane',x:409,y:144,z:118,label:'Buyer’s head office (sample firm)',color:'#d1495b'},{area:'belapur',x:6,y:12,z:30,label:'CBD Belapur',color:'#1f9d6a'}],
  onSun:(S,area)=>{const el=Math.round(S.el*180/Math.PI);const now=new Date().toLocaleTimeString('en-IN',{timeZone:'Asia/Kolkata',hour:'numeric',minute:'2-digit'});const t=`${PLACE[area]} · ${now} IST · ${el>0?'sun '+el+'° up':el>-6?'dusk':'night'}`;const h=$('#hLive');if(h&&h.dataset.t!==t){h.dataset.t=t;h.textContent=t+(WX?' · '+WX:'')}}});
 document.body.classList.add('realtown');town={set(o){const i=Math.min(6,Math.round(o.p*6));if(i!==lastShot){lastShot=i;real.go(SHOTS[i])}}};draw()}).catch(e=>{console.warn('real town',e)})}
let WX='';0&&fetch('https://api.open-meteo.com/v1/forecast?latitude=19.2967&longitude=73.0631&current=temperature_2m,weather_code&timezone=Asia%2FKolkata').then(r=>r.json()).then(d=>{const c=d.current;if(c)WX=Math.round(c.temperature_2m)+'°C'}).catch(()=>{});
/* the street film: one Bhiwandi lane, path-traced in Blender Cycles at seven moments of the story, cross-faded by scroll with a slow drift,
   and a living clip of the street for the first moment. Built from our own 3D set (tools/film). */
const MOMENTS=[['morn','Bhiwandi workshop · 8:40 am · the order is loaded'],['deliv','Buyer\'s plant, Chakan · Day 0 · delivered'],['noon','Buyer\'s office, Pune · Day 20 · waiting'],['late','CA\'s office, Thane · Day 46 · now late'],['dusk','Bhiwandi bypass · Day 60 · 6:50 pm · chasing'],['night','Facilitation Council · Day 76 · the case'],['next','Bhiwandi workshop · Day 91 · paid, next order']];
function Film(){const st=$('.stage'),box=document.createElement('div');box.id='film';box.setAttribute('aria-hidden','true');st.insertBefore(box,st.firstChild);$('#town').style.display='none';
 const small=innerWidth<720,reduce=matchMedia('(prefers-reduced-motion: reduce)').matches,V5='?v=5',CEN={morn:60,deliv:60,noon:60,late:58,dusk:55,night:50,next:60};
 const im=MOMENTS.map(([n],i)=>{const e=new Image();e.alt='';e.decoding='async';if(small)e.style.objectPosition=CEN[n]+'% 50%';if(i<2)e.src='/img/street/'+n+'.jpg'+V5;else e.dataset.src='/img/street/'+n+'.jpg'+V5;box.append(e);return e});
 const grain=document.createElement('div');grain.className='grain';box.append(grain);
 let p=0,at=-1,last=-9,live=null;const E=(a,b,v)=>{v=Math.min(1,Math.max(0,(v-a)/(b-a)));return v*v*(3-2*v)};
 /* live 3D people and traffic over each place (WebGL); without it the stills stay */
 if(/dbg/.test(location.search))document.title='reduce='+reduce+' small='+small;
 if(!reduce&&window.__live3d)window.__live3d.then(m=>{try{live=m.start(box,{small});live.set(Math.max(0,at))}catch(e){console.warn('live 3d',e);m.log&&m.log('start fail',e.stack)}}).catch(()=>{});
 function paint(){const t=p*6;at=at<0?t:at+(t-at)*(reduce?1:.18);if(Math.abs(at-t)<.002)at=t;if(live)live.set(at);
  if(Math.abs(at-last)<.001)return;last=at;let top=0;
  im.forEach((e,i)=>{const o=i?E(i-.55,i-.35,at):1;if(o>.001)top=i;if(e._o!==o){e._o=o;e.style.opacity=o}});
  im.forEach((e,i)=>{const hid=i<top-1||i>top;if((!hid||i===top+1)&&!e.src)e.src=e.dataset.src;e.style.visibility=hid?'hidden':''});
  const h=$('#hLive'),tx=MOMENTS[Math.min(6,Math.round(at))][1];if(h.textContent!==tx)h.textContent=tx}
 let raf=0;function tick(){raf=0;const r=st.getBoundingClientRect();if(r.bottom>0&&!document.hidden)paint();if(Math.abs(at-p*6)>.002)raf=requestAnimationFrame(tick)}
 const kick=()=>{if(!raf)raf=requestAnimationFrame(tick)};addEventListener('scroll',kick,{passive:true});addEventListener('resize',kick);document.addEventListener('visibilitychange',()=>{last=-9;kick()});
 document.body.classList.add('film');kick();return {set(o){if(o.p!=null){p=o.p;kick()}},stop(){}}}
try{town=Film()}catch(e){console.warn('film',e);try{town=Frames($('#town'),60)}catch(e2){fallback()}}
if(0){const tall=innerHeight>innerWidth,src='/video/town-'+(tall?'tall':'wide')+'.mp4';fetch(src,{method:'HEAD'}).then(r=>{if(r.ok&&/video/.test(r.headers.get('content-type')||'')){if(town&&town.stop)town.stop();const c=Clip($('#town'),src);town=c;draw()}}).catch(()=>{})}
const S=$('#story'),acts=$$('.act'),dock=$$('#dock button');const DAYS=[0,0,45,46,60,76,91];const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
let cur=-1,tk=false;
function draw(){tk=false;const r=S.getBoundingClientRect(),p=clamp(-r.top/(r.height-innerHeight));$('#prog').style.width=(p*100)+'%';
 const f=p*6,i=Math.min(6,Math.round(f)),k=Math.min(5,Math.floor(f)),u=f-k,day=Math.round(DAYS[k]+(DAYS[k+1]-DAYS[k])*u),late=Math.max(0,day-45),owed=late2int(late);
 $('#hDay').textContent=day;$('#hInt').textContent=inr(owed);$('#hInt').classList.toggle('red',late>0);
 if(town)town.set({p,day,late});
 if(i!==cur){cur=i;acts.forEach(a=>a.classList.toggle('on',+a.dataset.i===i));dock.forEach(b=>b.classList.toggle('on',+b.dataset.i===i))}
 $('#mInt').textContent=inr(owed);$('#mBar').style.width=Math.min(100,owed/12000*100)+'%';$('#mNote').textContent=late?`${late} days late. It grows by about ${inr(P*RED/365)} a day, and the rate compounds every month.`:'Not late yet. Interest starts the day after the due date.';
 const tl=clamp((f-4.6)/0.9);$$('#odrTicks li').forEach((li,j)=>li.classList.toggle('ok',tl*6>j+.2));
 const ri=late2int(46);$('#rInt').textContent=inr(ri);$('#rTot').textContent=inr(P+ri)}
addEventListener('scroll',()=>{if(!tk){tk=true;requestAnimationFrame(draw)}},{passive:true});addEventListener('resize',draw);draw();
dock.forEach(b=>b.addEventListener('click',()=>{const r=S.getBoundingClientRect(),top=scrollY+r.top;scrollTo({top:top+(+b.dataset.i/6)*(r.height-innerHeight)+2,behavior:'smooth'})}));
$('#objLate').addEventListener('change',e=>{const on=e.target.checked;$('#objOut').textContent=on?'Day 20 is after the 15-day window, so the complaint does not stop the clock. Still accepted on 4 Aug.':'No written objection within 15 days. Accepted on 4 Aug.';$('#objOut').classList.toggle('bad',on);$('#acStamp').textContent=on?'ACCEPTED · OBJECTION TOO LATE':'ACCEPTED ON DELIVERY'});
$('#agDays').addEventListener('input',e=>{const d=+e.target.value,law=d===0?15:Math.min(d,45);$('#agN').textContent=d===0?'none':d;$('#agSays').textContent=d===0?'Nothing written':'Day '+d;$('#agLaw').textContent='Day '+law;
 $('#agOut').textContent=d===0?'No written agreement, so payment is due in 15 days.':d>45?`Capped at 45 days. Interest starts on day 46, not day ${d+1}.`:`${d} days is within the limit. Interest starts on day ${d+1}.`;$('#agOut').classList.toggle('bad',d>45)});
/* the real reminder, from the server, in the buyer's language */
let DEMO=null;const demoP=api('demo').then(r=>{DEMO=r;return r});
async function phone(l){$('#phMsg').textContent='Writing…';try{const d=await demoP;const r=await api('draft',{workspace:d.workspace,invoice:'inv1',stage:'firm',lang:l});$('#phMsg').textContent=r.text;$('#phBy').textContent=r.by==='ai'?'Written by AI, every number checked':(r.note||'Fixed template, numbers from the engine')}catch(e){$('#phMsg').textContent=e.message}}
$$('#phLang button').forEach(b=>b.addEventListener('click',()=>{$$('#phLang button').forEach(x=>x.classList.toggle('on',x===b));phone(b.dataset.l)}));phone('en');
/* try it: the buyer's reply */
$$('#rpTry button').forEach(b=>b.addEventListener('click',()=>{$('#rpIn').value=b.textContent;$('#rpGo').click()}));
$('#rpGo').addEventListener('click',async()=>{const out=$('#rpOut'),txt=$('#rpIn').value.trim();if(!txt)return;out.innerHTML='<p class="mono">Reading…</p>';
 try{const d=await demoP;const r=await api('reply',{workspace:d.workspace,invoice:'inv7',text:txt});
  out.innerHTML=`<p><span class="pill ${r.kind==='paid'?'green':/dispute|denies/.test(r.kind)?'red':'saff'}">${esc(r.kind)}</span> <span class="mono hint">${esc(r.by)}</span></p>${r.quote?`<p class="q">“${esc(r.quote)}”</p>`:''}${r.summary?`<p>${esc(r.summary)}</p>`:''}<p><b>What to do next:</b> ${esc(r.next)}</p><p class="hint">Checked against sample invoice SPW/25-26/127 (MetroBuild), delivered 64 days ago.</p>`}
 catch(e){out.innerHTML='<p>'+esc(e.message)+'</p>'}});
/* try to break it: the number lock */
function cheat(){if(!DEMO)return;const c=DEMO.result.invoices.find(x=>x.id==='inv1');if(!c)return;const pay=new Date();pay.setDate(pay.getDate()+7);
 const L=[inr(c.outstanding),fdate(c.due_on),c.days_late+' days',inr(c.interest),c.rate+'%',inr(c.total_claim),fdate(NT.iso(pay)),c.number];
 $('#chText').textContent=`Dear Orion Autoparts team,\n\nInvoice ${c.number} for ${L[0]} was due on ${L[1]}. It is now ${L[2]} late, and interest of ${L[3]} at ${L[4]} a year has built up under Section 16 of the MSMED Act.\n\nPlease pay ${L[5]} by ${L[6]} so we can close this without going to the Facilitation Council.\n\nRegards,\nShreeji Precision Works`;
 const check=()=>{const t=$('#chText').textContent,miss=L.filter(x=>!t.includes(x));$('#chList').innerHTML=L.map(x=>`<li class="${t.includes(x)?'ok':'bad'}">${esc(x)}</li>`).join('');
  $('#chState').textContent=miss.length?`Refused: ${miss[0]} is no longer in the message, so Niptara sends the checked template instead.`:'All numbers match the invoice. This message can go.';$('#chState').classList.toggle('bad',miss.length>0)};
 $('#chText').addEventListener('input',check);check()}
demoP.then(cheat).catch(()=>{});
/* live server line and AI state */
api('health').then(h=>{$('#liveLine').textContent='Server up · version '+h.version+' · AI '+(h.ai?'on':'off until a Gemini or Groq key is added')+' · interest rate today 18.75%';
 const s=$('#aiState');s.textContent=h.ai?'AI is on right now':'AI is off on this server right now. Every rule still works; reading and writing fall back to fixed templates.';s.classList.add(h.ai?'on':'off')}).catch(()=>{$('#liveLine').textContent='Server not reachable right now.'});
/* stats and real cases */
api('cases').then(r=>{
 $('#stats').innerHTML=r.stats.map(s=>`<div><b>${esc(s.value)}</b><span>${esc(s.label)}</span><a class="mono" href="${esc(s.source)}" rel="noopener" target="_blank">${esc(s.source_name)} ↗</a></div>`).join('');
 $('#caseGrid').innerHTML=r.cases.map(c=>`<article class="card case"><div class="case-top mono"><span>${esc(c.court)}</span><span>${c.year}</span></div><h3>${esc(c.name)}</h3><p>${esc(c.facts)}</p>`+
  (c.calc?`<div class="worked"><div class="mono">Niptara's engine on the Council's numbers</div><div class="wk"><span>Principal</span><b>${inr(c.calc.principal)}</b></div><div class="wk"><span>${c.calc.rate}% from ${fdate(c.calc.from)} to ${fdate(c.calc.to)}</span><b>${c.calc.months} months ${c.calc.rest_days} days</b></div><div class="wk"><span>Interest</span><b class="red">${inr(c.calc.interest)}</b></div><small>${esc(c.calc.note)}</small></div>`:'')+
  `<p class="lesson"><b>What it means for you.</b> ${esc(c.lesson)}</p><a class="mono src" href="${esc(c.source)}" rel="noopener" target="_blank">${esc(c.source_name)} ↗</a></article>`).join('')}).catch(e=>{$('#caseGrid').innerHTML='<p>'+esc(e.message)+'</p>'});
/* the live sample ledger */
demoP.then(r=>{const res=r.result;$('#lgTot').textContent=short(res.totals.overdue)+' overdue · '+inr(res.totals.interest)+' interest today';
 const rows=res.invoices.filter(i=>i.outstanding>0).sort((a,b)=>b.days_late-a.days_late).slice(0,7);
 $('#lgBody').innerHTML=rows.map(i=>{const nx=(i.steps.find(s=>s.state==='now')||{}).label||'Nothing yet';return `<tr><td class="mono">${esc(i.number)}</td><td>${esc(i.party)}</td><td class="r">${inr(i.outstanding)}</td><td>${fdate(i.due_on)}</td><td class="r ${i.days_late>0?'red':''}">${i.days_late>0?i.days_late+' d':'in '+i.days_to_due+' d'}</td><td class="r">${i.interest>0?inr(i.interest):'–'}</td><td>${esc(nx)}</td></tr>`}).join('')}).catch(e=>{$('#lgBody').innerHTML='<tr><td colspan="7">'+esc(e.message)+'</td></tr>'});
/* live calculator on the real engine */
const d0=new Date();d0.setDate(d0.getDate()-100);$('#cDel').value=NT.iso(d0);
$('#calcForm').addEventListener('submit',async e=>{e.preventDefault();const out=$('#calcOut');out.innerHTML='<p class="mono">Working it out on the server…</p>';
 const amt=parseFloat(String($('#cAmt').value).replace(/[,₹\s]/g,''));if(!(amt>0)){out.innerHTML='<p>Enter an amount above zero.</p>';return}
 const inv={id:'x',party:'Your buyer',number:'Your invoice',amount:amt,delivered_on:$('#cDel').value,agreed_days:$('#cDays').value===''?null:+$('#cDays').value,payments:[]};
 try{const r=await api('compute',{workspace:{profile:{category:'micro'},invoices:[inv]}});const c=r.invoices[0];
  out.innerHTML=`<div class="tl"><div><b>${NT.fdate(c.accepted_on)}</b><span>accepted · ${esc(c.acceptance_note)}</span></div><div><b>${NT.fdate(c.due_on)}</b><span>due · ${esc(c.terms_note)}</span></div><div><b>${c.days_late} days</b><span>late today</span></div><div><b style="color:var(--red)">${inr(c.interest)}</b><span>interest at ${r.rate}% a year</span></div></div>
  <p style="margin:14px 0 0">Total claim today: <b>${inr(c.total_claim||c.outstanding)}</b>. Next step: <b>${esc((c.steps.find(s=>s.state==='now')||{}).label||'Nothing yet')}</b>.</p>
  <div class="ladder">${c.steps.map(s=>`<span class="${s.state}">${esc(s.label)}</span>`).join('')}</div>`}
 catch(err){out.innerHTML='<p>'+esc(err.message)+'</p>'}});
/* FAQ */
const FQ=[['Who does the law protect?','Micro and small enterprises registered on Udyam, selling goods or services. Medium enterprises and traders are not covered by the interest rule. The Supreme Court held in Silpi Industries (2021) that you should be registered before the supply.'],
['The order says 90 days credit. Is that allowed?','No. Section 15 caps credit at 45 days from acceptance, whatever the order says. With no written agreement, payment is due in 15 days.'],
['How is the interest worked out?','Section 16: compound interest with monthly rests at three times the Bank Rate notified by the RBI, from the day after the due date. The Bank Rate is 6.25% after the RBI\'s December 2026 policy, so the rate is 18.75% a year. Niptara compounds whole months and adds simple interest for the broken part of a month.'],
['The buyer complained about quality. Does the clock stop?','Only if the buyer objected in writing within 15 days of delivery. A later complaint does not stop the clock under Section 2(b). Niptara checks the dates for you.'],
['Where do I file a case?','Since 15 October 2025, new delayed-payment cases by micro and small enterprises go on the MSME ODR portal (odr.msme.gov.in). Niptara prepares the claim, the interest annexure and the checklist. You file it yourself.'],
['Does the AI decide how much I\'m owed?','No. Every rupee and date comes from fixed rules that follow the Act. The AI reads papers, writes messages and explains; each fact it reads must quote your document, and each message it writes must keep every number.'],
['What happens to my data?','Your workspace is saved to your own account. Personal numbers such as phone, email, PAN and bank account are masked before any text goes to an AI model.'],
['What did the 2026 amendment change?','Parliament passed the MSMED (Amendment) Bill in August 2026: mediation within 90 days, awards within 90 days of pleadings, 50% release if a buyer\'s challenge is pending over six months, and recovery as land revenue. Niptara shows these once they are in force; check the date with your CA.']];
$('#faqList').innerHTML=FQ.map(([q,a])=>`<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join('');
})();

/* Open demos: ask which person, then open that demo */
{const d=document.getElementById('demoPick');const open=()=>{if(d.showModal)d.showModal();else location.hash='demos'};document.querySelectorAll('#openDemos,[data-open-demos]').forEach(b=>b.addEventListener('click',open));d.addEventListener('click',e=>{if(e.target===d)d.close()})}
