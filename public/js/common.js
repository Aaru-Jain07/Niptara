/* Shared by every page: language, API calls, rupees, toasts, the cursor and Munshi the robot helper. */
(function(){
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const store={get(k,d){try{const v=localStorage.getItem('nt:'+k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem('nt:'+k,JSON.stringify(v))}catch(e){}},del(k){try{localStorage.removeItem('nt:'+k)}catch(e){}}};
let lang=store.get('lang','en');
function t(k){const d=NT_DICT[lang]||{};return d[k]||NT_DICT.en[k]||k}
function loadFont(l){const f=NT_FONTS[l];if(!f||document.getElementById('font-'+l))return;const k=document.createElement('link');k.id='font-'+l;k.rel='stylesheet';k.href='https://fonts.googleapis.com/css2?family='+f+':wght@400;600;700&display=swap';document.head.appendChild(k)}
function apply(){document.documentElement.lang=lang;document.documentElement.dir=lang==='ur'?'rtl':'ltr';loadFont(lang);
 $$('[data-t]').forEach(e=>{e.textContent=t(e.dataset.t)});$$('[data-tph]').forEach(e=>{e.placeholder=t(e.dataset.tph)});
 $$('select.lang').forEach(s=>{s.value=lang});document.dispatchEvent(new CustomEvent('nt:lang',{detail:lang}))}
function setLang(l){lang=l;store.set('lang',l);apply()}
function langSelect(el){el.innerHTML=NT_LANGS.map(([c,n])=>`<option value="${c}">${n}</option>`).join('');el.value=lang;el.addEventListener('change',()=>setLang(el.value))}
async function api(path,body,opt={}){const h={'Content-Type':'application/json'};const tok=store.get('token');if(tok)h.Authorization='Bearer '+tok;
 const ctl=new AbortController();const tm=setTimeout(()=>ctl.abort(),opt.timeout||30000);
 try{const r=await fetch('/api/'+path,{method:opt.method||(body?'POST':'GET'),headers:h,body:body?JSON.stringify(body):undefined,signal:ctl.signal});
  let j={};try{j=await r.json()}catch(e){}
  if(!r.ok){const e=new Error(j.error||('The server answered '+r.status));e.status=r.status;e.data=j;throw e}return j}
 catch(e){if(e.name==='AbortError')throw new Error('The server took too long. Try again.');if(e instanceof TypeError)throw new Error('Could not reach the server. Check your connection.');throw e}
 finally{clearTimeout(tm)}}
function inr(x,dec){x=Number(x)||0;return '₹'+x.toLocaleString('en-IN',{maximumFractionDigits:dec||0,minimumFractionDigits:dec||0})}
function short(x){x=Number(x)||0;if(Math.abs(x)>=1e7)return '₹'+(x/1e7).toFixed(2).replace(/\.?0+$/,'')+' Cr';if(Math.abs(x)>=1e5)return '₹'+(x/1e5).toFixed(2).replace(/\.?0+$/,'')+' L';return inr(x)}
function fdate(s){if(!s)return '';const d=new Date(s+'T00:00:00');return d.toLocaleDateString('en-IN',{day:'numeric',month:'short',year:'numeric'})}
function iso(d){const z=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+z(d.getMonth()+1)+'-'+z(d.getDate())}
function esc(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
let tt;function toast(m,ms){let e=$('#toast');if(!e){e=document.createElement('div');e.id='toast';e.className='toast';e.setAttribute('role','status');document.body.appendChild(e)}e.textContent=m;e.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>e.classList.remove('on'),ms||3200)}
function count(el,to,ms,fmt){const from=0,st=performance.now();fmt=fmt||(v=>Math.round(v).toLocaleString('en-IN'));if(matchMedia('(prefers-reduced-motion: reduce)').matches){el.textContent=fmt(to);return}
 (function f(n){const p=Math.min(1,(n-st)/(ms||1200)),e=1-Math.pow(1-p,3);el.textContent=fmt(from+(to-from)*e);if(p<1)requestAnimationFrame(f)})(st)}
/* cursor reticle with live XY and magnetic buttons */
function reticle(){if(matchMedia('(pointer:coarse)').matches)return;const r=document.createElement('div');r.className='reticle';document.body.appendChild(r);let x=0,y=0,tx=0,ty=0;
 addEventListener('pointermove',e=>{tx=e.clientX;ty=e.clientY;r.dataset.xy=String(Math.round(tx)).padStart(4,'0')+' · '+String(Math.round(ty)).padStart(4,'0');const b=e.target.closest('a,button,input,select,textarea,[data-mag]');r.classList.toggle('big',!!b)},{passive:true});
 (function loop(){x+=(tx-x)*.35;y+=(ty-y)*.35;r.style.transform=`translate(${x}px,${y}px)`;requestAnimationFrame(loop)})();
 $$('[data-mag]').forEach(b=>{b.addEventListener('pointermove',e=>{const q=b.getBoundingClientRect();b.style.transform=`translate(${(e.clientX-q.left-q.width/2)*.18}px,${(e.clientY-q.top-q.height/2)*.25}px)`});b.addEventListener('pointerleave',()=>b.style.transform='')})}
/* scramble heading when it enters */
function scramble(el){const txt=el.textContent,ch='₹%#0123456789निपटारा';let i=0;const n=txt.length;if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 const id=setInterval(()=>{el.textContent=txt.split('').map((c,k)=>k<i||c===' '?c:ch[Math.floor(Math.random()*ch.length)]).join('');i+=Math.max(1,n/18);if(i>=n){clearInterval(id);el.textContent=txt}},40)}
function scrambleOnView(sel){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){scramble(e.target);io.unobserve(e.target)}}),{threshold:.6});$$(sel).forEach(e=>io.observe(e))}
/* Munshi, the robot helper */
const ROBOT=`<svg viewBox="0 0 64 64" aria-hidden="true"><rect x="14" y="18" width="36" height="30" rx="10" fill="#fbf7ef"/><rect x="20" y="26" width="24" height="12" rx="6" fill="#14302e"/><circle class="eye" cx="27" cy="32" r="3" fill="#e39b2d"/><circle class="eye" cx="37" cy="32" r="3" fill="#e39b2d"/><path d="M26 43h12" stroke="#14302e" stroke-width="2.4" stroke-linecap="round"/><path d="M32 18v-6" stroke="#fbf7ef" stroke-width="2.4"/><circle cx="32" cy="10" r="3.2" fill="#e39b2d"/><path d="M14 30h-4M50 30h4" stroke="#fbf7ef" stroke-width="3" stroke-linecap="round"/><path d="M22 18c2-5 18-5 20 0" fill="#e39b2d"/></svg>`;
function munshi(getWs){const fab=document.createElement('button');fab.className='munshi-fab';fab.setAttribute('aria-label',t('ask'));fab.innerHTML=ROBOT+`<span class="bubble" data-t="hello">${esc(t('hello'))}</span>`;
 const box=document.createElement('section');box.className='munshi card';box.setAttribute('aria-label','Munshi');
 box.innerHTML=`<header><div style="width:36px;height:36px;border-radius:50%;background:var(--ink);display:grid;place-items:center">${ROBOT.replace('<svg','<svg width="30" height="30"')}</div><div style="flex:1"><b>Munshi</b><div class="mono" style="color:var(--mute)">numbers from your books only</div></div><button class="icon-btn" aria-label="Close" data-x>✕</button></header><div class="log" aria-live="polite"></div><div class="chips"></div><form><button type="button" class="icon-btn" aria-label="Speak" data-mic>🎙</button><input data-tph="ask_ph" aria-label="Question"><button class="btn sm">Ask</button></form>`;
 document.body.append(fab,box);const log=$('.log',box),inp=$('input',box),chips=$('.chips',box);inp.placeholder=t('ask_ph');
 const add=(who,txt,meta)=>{const m=document.createElement('div');m.className='m '+who;m.textContent=txt;if(meta){const s=document.createElement('small');s.textContent=meta;m.appendChild(s)}log.appendChild(m);log.scrollTop=1e9;return m};
 const Q={en:["Who should I chase first?","How much interest am I owed?","Can I sell an invoice early?"],hi:["पहले किससे वसूली करूँ?","मुझे कितना ब्याज मिलना है?"],mr:["आधी कोणाकडे पाठपुरावा करू?","मला किती व्याज मिळायला हवे?"]};
 const fill=()=>{chips.innerHTML=(Q[lang]||Q.en).map(q=>`<button type="button">${esc(q)}</button>`).join('')};fill();document.addEventListener('nt:lang',fill);
 chips.addEventListener('click',e=>{if(e.target.tagName==='BUTTON'){inp.value=e.target.textContent;box.querySelector('form').requestSubmit()}});
 let said=false;const open=()=>{box.classList.add('on');if(!said){add('bot',t('hello'));said=true}inp.focus()};
 fab.addEventListener('click',()=>box.classList.contains('on')?box.classList.remove('on'):open());$('[data-x]',box).addEventListener('click',()=>box.classList.remove('on'));
 setTimeout(()=>{fab.classList.add('hello');setTimeout(()=>fab.classList.remove('hello'),5000)},2500);
 box.querySelector('form').addEventListener('submit',async e=>{e.preventDefault();const q=inp.value.trim();if(!q)return;inp.value='';add('me',q);const w=add('bot','…');
  try{const r=await api('ask',{question:q,workspace:getWs?getWs():null,lang});w.textContent=r.answer;const s=document.createElement('small');s.textContent=r.by==='ai'?'Written by AI from your numbers':'Fixed summary';w.appendChild(s);speak(r.answer)}catch(err){w.textContent=err.message}});
 const SR=window.SpeechRecognition||window.webkitSpeechRecognition;const mic=$('[data-mic]',box);
 if(!SR){mic.title='Voice input works in Chrome and Edge';mic.addEventListener('click',()=>toast('Voice input works in Chrome and Edge. You can type in any language.'))}
 else{let rec=null;mic.addEventListener('click',()=>{if(rec){rec.stop();return}rec=new SR();rec.lang=NT_SPEECH[lang]||'en-IN';rec.interimResults=false;mic.classList.add('rec');
  rec.onresult=ev=>{inp.value=ev.results[0][0].transcript;box.querySelector('form').requestSubmit()};rec.onend=()=>{mic.classList.remove('rec');rec=null};rec.onerror=()=>{toast('Could not hear that. Try again or type.')};rec.start()})}
 function speak(txt){try{if(!store.get('voice',false)||!speechSynthesis)return;const u=new SpeechSynthesisUtterance(txt);u.lang=NT_SPEECH[lang]||'en-IN';speechSynthesis.cancel();speechSynthesis.speak(u)}catch(e){}}
 return {open}}
window.NT={$, $$, store, t, apply, setLang, langSelect, api, inr, short, fdate, iso, esc, toast, count, reticle, scrambleOnView, munshi, get lang(){return lang}};
})();
