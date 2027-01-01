/* The ~22-second ad that opens the landing page once per tab. Drawn on a 2D canvas, so it plays on any browser.
   Score is made live with WebAudio: it starts muted and the first tap brings it in on the beat. */
(function(){
const ad=document.getElementById('ad');if(!ad)return;
let seen=false;try{seen=sessionStorage.getItem('nt:ad')==='1'}catch(e){}
if(seen||matchMedia('(prefers-reduced-motion: reduce)').matches||/[?&]noad/.test(location.search))return;
ad.classList.add('on');ad.setAttribute('aria-hidden','false');document.documentElement.style.overflow='hidden';
const cv=document.getElementById('adc'),g=cv.getContext('2d'),W=()=>cv.width,H=()=>cv.height;
function size(){const d=Math.min(devicePixelRatio||1,2);cv.width=innerWidth*d;cv.height=innerHeight*d}size();addEventListener('resize',size);
const WORDS={en:['Made.','Delivered.','Invoiced.','Waiting.','Day 45.','Day 90.','₹8.1 lakh crore stuck','18.75% a year','Chased.','Settled.'],
hi:['बनाया।','पहुँचाया।','बिल भेजा।','इंतज़ार।','45वाँ दिन।','90वाँ दिन।','₹8.1 लाख करोड़ अटके','18.75% सालाना','पीछा किया।','निपटारा।'],
mr:['बनवले.','पोहोचवले.','बिल पाठवले.','वाट पाहणे.','45 वा दिवस.','90 वा दिवस.','₹8.1 लाख कोटी अडकले','18.75% वार्षिक','पाठपुरावा.','निपटारा.']};
const INK='#14302e',PAPER='#fbf7ef',SAFF='#e39b2d',RED='#c8472f',GREEN='#2e8b57';
const CUT=2.0,N=10,END=N*CUT,TOTAL=END+4.2;let t0=performance.now(),done=false,lastCut=-1;
const word=document.getElementById('adWord'),name=document.getElementById('adName'),tag=document.getElementById('adTag');
function lang(){return WORDS[NT.lang]?NT.lang:'en'}
/* scenes: each gets local time u (0..1) and draws in a 1000x600 box */
function person(x,y,s,c){g.fillStyle='#8a5a3b';g.beginPath();g.arc(x,y-58*s,10*s,0,7);g.fill();g.fillStyle=c;g.beginPath();g.moveTo(x-14*s,y);g.lineTo(x-10*s,y-44*s);g.quadraticCurveTo(x,y-50*s,x+10*s,y-44*s);g.lineTo(x+14*s,y);g.fill()}
const S=[
u=>{g.fillStyle='#fffdf8';g.fillRect(180,200,460,300);g.strokeStyle=INK;g.lineWidth=3;g.strokeRect(180,200,460,300);g.fillStyle=RED;g.beginPath();g.moveTo(160,205);g.lineTo(410,90);g.lineTo(660,205);g.fill();g.fillStyle='#6f817d';g.fillRect(430,380,150,70);g.fillStyle=INK;g.beginPath();g.arc(505,415,22+4*Math.sin(u*40),0,7);g.fill();person(380,500,1.5,'#2f6690');for(let i=0;i<10;i++){g.fillStyle=SAFF;const a=u*30+i;g.fillRect(505+Math.cos(a)*60*u,415+Math.sin(a)*40*u,4,4)}},
u=>{g.fillStyle='#cdbd9f';g.fillRect(0,440,1000,80);g.strokeStyle=PAPER;g.setLineDash([40,30]);g.lineWidth=5;g.beginPath();g.moveTo(-u*140,480);g.lineTo(1000,480);g.stroke();g.setLineDash([]);const x=120+u*520;g.fillStyle=SAFF;g.fillRect(x,340,220,100);g.strokeStyle=INK;g.lineWidth=3;g.strokeRect(x,340,220,100);g.fillStyle=INK;g.fillRect(x+220,370,80,70);g.beginPath();g.arc(x+50,445,20,0,7);g.arc(x+260,445,20,0,7);g.fill();g.font='700 26px IBM Plex Mono';g.fillText('GOODS',x+60,400)},
u=>{g.save();g.translate(500,300);g.rotate(-.06+u*.06);g.fillStyle='#fffdf8';g.fillRect(-150,-200,300,400);g.strokeStyle=INK;g.lineWidth=3;g.strokeRect(-150,-200,300,400);g.fillStyle=INK;g.fillRect(-110,-160,120,16);g.fillStyle='#c9bfae';for(let i=0;i<5;i++)g.fillRect(-110,-110+i*30,220*(0.6+0.4*((i*7)%3)/2),8);g.fillStyle=INK;g.font='700 40px Space Grotesk';g.textAlign='center';g.fillText('₹4,80,000',0,120);g.fillStyle=GREEN;g.fillRect(-150,160,300,40);g.restore();g.textAlign='left'},
u=>{for(let i=0;i<6;i++){const k=(u*6+i)%6;g.save();g.translate(500-k*8,300-k*6);g.fillStyle=i%2?'#fffdf8':'#f3ecdf';g.fillRect(-130,-150,260,300);g.strokeStyle=INK;g.lineWidth=2;g.strokeRect(-130,-150,260,300);g.fillStyle=INK;g.fillRect(-130,-150,260,60);g.restore()}g.fillStyle=INK;g.font='700 120px Space Grotesk';g.textAlign='center';g.fillText(String(Math.round(10+u*30)),500,380);g.textAlign='left'},
u=>{g.strokeStyle=INK;g.lineWidth=6;g.beginPath();g.arc(500,300,200,0,7);g.stroke();g.strokeStyle=GREEN;g.lineWidth=18;g.beginPath();g.arc(500,300,222,-Math.PI/2,-Math.PI/2+Math.PI*2*(u*.37+.0));g.stroke();g.strokeStyle=INK;g.lineWidth=6;g.beginPath();g.moveTo(500,300);const a=-Math.PI/2+Math.PI*2*u*.375;g.lineTo(500+Math.cos(a)*170,300+Math.sin(a)*170);g.stroke()},
u=>{g.strokeStyle=INK;g.lineWidth=6;g.beginPath();g.arc(500,300,200,0,7);g.stroke();g.strokeStyle=GREEN;g.lineWidth=18;g.beginPath();g.arc(500,300,222,-Math.PI/2,-Math.PI/2+Math.PI*2*.375);g.stroke();g.strokeStyle=RED;g.beginPath();g.arc(500,300,222,-Math.PI/2+Math.PI*2*.375,-Math.PI/2+Math.PI*2*(.375+u*.375));g.stroke();g.strokeStyle=RED;g.lineWidth=6;g.beginPath();g.moveTo(500,300);const a=-Math.PI/2+Math.PI*2*(.375+u*.375);g.lineTo(500+Math.cos(a)*170,300+Math.sin(a)*170);g.stroke()},
u=>{g.fillStyle=INK;g.fillRect(0,0,1000,600);for(let i=0;i<40;i++){g.fillStyle=i%3?SAFF:'#f6d7a0';const x=(i*97)%1000,y=600-((u*500+i*53)%700);g.beginPath();g.arc(x,y,10+(i%4)*3,0,7);g.fill()}},
u=>{g.fillStyle='#fffdf8';g.fillRect(200,250,600,60);g.strokeStyle=INK;g.lineWidth=3;g.strokeRect(200,250,600,60);g.fillStyle=RED;g.fillRect(203,253,594*u,54)},
u=>{const M=['Hello, invoice 118 is due.','भुगतान 18 दिन देर से है।','कलम 16 नुसार व्याज','LEGAL NOTICE'];M.forEach((m,i)=>{const q=Math.max(0,Math.min(1,u*4-i));if(!q)return;g.globalAlpha=q;g.fillStyle=i===3?INK:'#fffdf8';g.strokeStyle=INK;g.lineWidth=2;const w=420,x=260+i*30,y=110+i*110;g.beginPath();g.roundRect?g.roundRect(x,y,w,70,18):g.rect(x,y,w,70);g.fill();g.stroke();g.fillStyle=i===3?PAPER:INK;g.font='600 24px Space Grotesk, Noto Sans Devanagari';g.fillText(m,x+22,y+44);g.globalAlpha=1})},
u=>{const s=1.6-Math.min(1,u*2.2)*.6;g.save();g.translate(500,300);g.scale(s,s);g.rotate((1-Math.min(1,u*2))*-.3);g.fillStyle=SAFF;g.beginPath();g.arc(0,0,150,0,7);g.fill();g.strokeStyle='#fff3dc';g.setLineDash([6,9]);g.lineWidth=4;g.beginPath();g.arc(0,0,126,0,7);g.stroke();g.setLineDash([]);g.fillStyle=INK;g.font='700 62px Noto Sans Devanagari, Space Grotesk';g.textAlign='center';g.fillText('निपटारा',0,10);g.font='20px IBM Plex Mono';g.fillText('PAID IN FULL',0,54);g.restore();g.textAlign='left'}];
function frame(now){if(done)return;const T=(now-t0)/1000;const w=W(),h=H();g.setTransform(1,0,0,1,0,0);g.fillStyle=PAPER;g.fillRect(0,0,w,h);
 if(T<END){const c=Math.floor(T/CUT),u=(T%CUT)/CUT;const sc=Math.min(w/1000,h/600)*(1.02+u*.08);g.setTransform(sc,0,0,sc,(w-1000*sc)/2-u*20*sc,(h-600*sc)/2);try{S[c](u)}catch(e){}
  if(u<.12){g.setTransform(1,0,0,1,0,0);g.fillStyle=PAPER;g.fillRect(0,0,w*(1-u/.12),h)}   // page-turn wipe
  if(c!==lastCut){lastCut=c;word.textContent=WORDS[lang()][c];word.classList.remove('slam');void word.offsetWidth;word.classList.add('slam');word.style.color=c===5||c===7?RED:c===9?GREEN:INK;hit(c)}
  word.style.opacity=u>.86?String(1-(u-.86)/.14):'1'}
 else{word.style.opacity='0';if(!name.classList.contains('draw')){name.classList.add('draw');setTimeout(()=>tag.classList.add('on'),1800);drop()}if(T>TOTAL)return finish()}
 requestAnimationFrame(frame)}
requestAnimationFrame(frame);
/* score */
let ac=null,master=null;
function tone(f,dur,type,vol,at){if(!ac)return;const o=ac.createOscillator(),v=ac.createGain();o.type=type||'sine';o.frequency.value=f;v.gain.setValueAtTime(0,at);v.gain.linearRampToValueAtTime(vol,at+.01);v.gain.exponentialRampToValueAtTime(.0001,at+dur);o.connect(v);v.connect(master);o.start(at);o.stop(at+dur+.05)}
function kick(at){if(!ac)return;const o=ac.createOscillator(),v=ac.createGain();o.frequency.setValueAtTime(140,at);o.frequency.exponentialRampToValueAtTime(40,at+.25);v.gain.setValueAtTime(.7,at);v.gain.exponentialRampToValueAtTime(.001,at+.3);o.connect(v);v.connect(master);o.start(at);o.stop(at+.35)}
const SC=[220,246.9,277.2,329.6,370,440];
function hit(c){if(!ac)return;const at=ac.currentTime;kick(at);kick(at+CUT/2);tone(SC[c%6]*2,.5,'triangle',.08,at);if(c===5||c===7)tone(110,1.2,'sawtooth',.05,at);for(let i=0;i<4;i++)tone(SC[(c+i)%6]*4,.12,'sine',.03,at+i*CUT/4)}
function drop(){if(!ac)return;const at=ac.currentTime;kick(at);[220,277.2,329.6,440].forEach((f,i)=>tone(f,2.8,'triangle',.07,at+i*.03));tone(55,2,'sine',.25,at)}
function sound(){try{if(!ac){ac=new (window.AudioContext||window.webkitAudioContext)();master=ac.createGain();master.gain.value=.55;master.connect(ac.destination)}ac.resume();document.getElementById('adSound').textContent='♪';lastCut=-1}catch(e){}}
document.getElementById('adSound').addEventListener('click',e=>{e.stopPropagation();sound()});
ad.addEventListener('click',e=>{if(e.target.closest('.ad-ui'))return;sound()});
function finish(){if(done)return;done=true;try{sessionStorage.setItem('nt:ad','1')}catch(e){}ad.style.transition='opacity .6s';ad.style.opacity='0';document.documentElement.style.overflow='';setTimeout(()=>{ad.classList.remove('on');ad.setAttribute('aria-hidden','true');if(ac)ac.close()},650)}
document.getElementById('adSkip').addEventListener('click',e=>{e.stopPropagation();finish()});
addEventListener('keydown',e=>{if(e.key==='Escape')finish()});addEventListener('wheel',()=>finish(),{once:true,passive:true});addEventListener('touchmove',()=>finish(),{once:true,passive:true});
})();
