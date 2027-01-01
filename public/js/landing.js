(function(){
const {$,$$,t,api,inr,esc,count}=NT;
$$('select.lang').forEach(NT.langSelect);NT.apply();NT.reticle();NT.scrambleOnView('.scr');NT.munshi(null);
const RED=.1875,AMT=480000,AGREED=45;
/* signature element: the settlement seal. The needle follows the cursor; each day shows the real Section 16 interest. */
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
 svg.addEventListener('pointermove',e=>{const q=svg.getBoundingClientRect(),x=e.clientX-q.left-q.width/2,y=e.clientY-q.top-q.height/2;let a=Math.atan2(y,x)+Math.PI/2;if(a<0)a+=Math.PI*2;target=a/(Math.PI*2)*MAX});
 svg.addEventListener('pointerleave',()=>{target=75});
 (function loop(){cur+=(target-cur)*.12;draw(cur);requestAnimationFrame(loop)})();
})();
/* stats count up */
const so=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;const b=e.target,v=+b.dataset.count,f=b.dataset.fmt;
 count(b,v,1400,x=>f==='lakh'?'₹'+x.toFixed(1)+' lakh cr':f==='cr'?'₹'+Math.round(x).toLocaleString('en-IN')+' cr':f==='pct'?x.toFixed(2)+'%':Math.round(x).toLocaleString('en-IN'));so.unobserve(b)}),{threshold:.6});
$$('[data-count]').forEach(b=>so.observe(b));
/* the scroll story: one street, six acts */
const NS='http://www.w3.org/2000/svg';const sc=$('#scene');
sc.innerHTML=`
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf7ef"/><stop offset="1" stop-color="#f3e6cf"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9fb9c4"/><stop offset="1" stop-color="#5d7f8c"/></linearGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#14302e" flood-opacity=".16"/></filter></defs>
<rect width="1200" height="680" fill="url(#sky)"/>
<circle id="sun" cx="980" cy="150" r="60" fill="#f6d7a0"/>
<g opacity=".35" fill="#d9ccb4"><rect x="60" y="300" width="70" height="230"/><rect x="140" y="260" width="50" height="270"/><rect x="820" y="280" width="60" height="250"/><rect x="890" y="240" width="40" height="290"/><rect x="1130" y="300" width="60" height="230"/></g>
<rect x="0" y="530" width="1200" height="150" fill="#e9dcc4"/><rect x="0" y="566" width="1200" height="40" fill="#cdbd9f"/>
<g id="dash" stroke="#fbf7ef" stroke-width="4" stroke-dasharray="26 22"><line x1="0" y1="586" x2="1200" y2="586"/></g>
<g id="shop" filter="url(#sh)"><rect x="170" y="380" width="250" height="150" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><path d="M160 384 L295 318 L430 384Z" fill="#c8472f"/><rect x="205" y="440" width="70" height="90" fill="#14302e"/><rect x="300" y="420" width="90" height="54" fill="#f6d7a0" stroke="#14302e"/><rect x="190" y="394" width="210" height="22" fill="#14302e"/><text x="295" y="410" fill="#fbf7ef" font-family="IBM Plex Mono" font-size="11" text-anchor="middle">SHREEJI PRECISION WORKS · SAMPLE</text>
 <g id="worker"><circle cx="340" cy="492" r="9" fill="#8a5a3b"/><path d="M328 530 L331 503 Q340 497 349 503 L352 530Z" fill="#2f6690"/><path d="M332 506 L318 520" stroke="#8a5a3b" stroke-width="5" stroke-linecap="round"/><rect x="302" y="516" width="26" height="14" fill="#6f817d"/></g></g>
<g id="tower" filter="url(#sh)"><rect x="880" y="180" width="200" height="350" fill="url(#glass)" stroke="#14302e" stroke-width="2"/><g fill="#e6eef0" opacity=".7" id="win"></g><rect x="930" y="470" width="100" height="60" fill="#14302e"/><rect x="900" y="196" width="160" height="26" fill="#14302e"/><text x="980" y="214" fill="#fbf7ef" font-family="IBM Plex Mono" font-size="12" text-anchor="middle">BUYER LTD</text>
 <g id="clerk"><circle cx="1050" cy="500" r="9" fill="#c79a74"/><path d="M1038 530 L1041 512 Q1050 506 1059 512 L1062 530Z" fill="#14302e"/></g></g>
<g id="truck" transform="translate(300,0)"><rect x="0" y="470" width="120" height="66" rx="4" fill="#e39b2d" stroke="#14302e" stroke-width="2"/><rect x="120" y="492" width="44" height="44" rx="4" fill="#14302e"/><rect x="128" y="498" width="28" height="16" fill="#9fb9c4"/><text x="60" y="508" font-family="IBM Plex Mono" font-size="12" text-anchor="middle" fill="#14302e">GOODS</text><circle cx="30" cy="540" r="12" fill="#14302e"/><circle cx="140" cy="540" r="12" fill="#14302e"/><circle cx="30" cy="540" r="4" fill="#fbf7ef"/><circle cx="140" cy="540" r="4" fill="#fbf7ef"/></g>
<g id="inv" opacity="0" filter="url(#sh)"><rect x="-40" y="-52" width="80" height="104" rx="4" fill="#fffdf8" stroke="#14302e"/><rect x="-28" y="-40" width="40" height="6" fill="#14302e"/><rect x="-28" y="-26" width="56" height="3" fill="#c9bfae"/><rect x="-28" y="-18" width="56" height="3" fill="#c9bfae"/><rect x="-28" y="-10" width="44" height="3" fill="#c9bfae"/><text x="0" y="22" font-family="Space Grotesk" font-weight="700" font-size="13" text-anchor="middle" fill="#14302e">₹4,80,000</text><rect id="invBand" x="-40" y="34" width="80" height="18" fill="#2e8b57"/><text id="invTxt" x="0" y="47" font-family="IBM Plex Mono" font-size="10" text-anchor="middle" fill="#fff">ON TIME</text></g>
<g id="cal" opacity="0" transform="translate(600,140)" filter="url(#sh)"><rect x="-80" y="-70" width="160" height="150" rx="12" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><rect x="-80" y="-70" width="160" height="40" rx="12" fill="#14302e"/><text x="0" y="-44" fill="#fbf7ef" font-family="IBM Plex Mono" font-size="13" text-anchor="middle">DAYS SINCE ACCEPTED</text><text id="calN" x="0" y="42" font-family="Space Grotesk" font-weight="700" font-size="64" text-anchor="middle" fill="#14302e">0</text><text id="calS" x="0" y="68" font-family="IBM Plex Mono" font-size="12" text-anchor="middle" fill="#2e8b57">due on day 45</text></g>
<g id="meter" opacity="0" transform="translate(600,330)"><rect x="-200" y="-14" width="400" height="28" rx="14" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><rect id="meterFill" x="-198" y="-12" width="0" height="24" rx="12" fill="#c8472f"/><text id="meterTxt" x="0" y="50" font-family="Space Grotesk" font-weight="700" font-size="30" text-anchor="middle" fill="#c8472f">₹0 interest</text></g>
<g id="msgs" opacity="0"></g>
<g id="file" opacity="0" transform="translate(600,300)" filter="url(#sh)"></g>
<g id="stamp" opacity="0" transform="translate(600,300) scale(2)"><circle r="92" fill="#e39b2d"/><circle r="78" fill="none" stroke="#fff3dc" stroke-width="3" stroke-dasharray="4 6"/><text y="-8" font-family="Noto Sans Devanagari,Space Grotesk" font-weight="700" font-size="40" text-anchor="middle" fill="#14302e">निपटारा</text><text y="30" font-family="IBM Plex Mono" font-size="15" text-anchor="middle" fill="#14302e">SETTLED · PAID IN FULL</text></g>
<g id="coins"></g>`;
let wh='';for(let r=0;r<8;r++)for(let c=0;c<5;c++)wh+=`<rect x="${898+c*36}" y="${236+r*28}" width="22" height="16"/>`;$('#win').innerHTML=wh;
const m=$('#msgs');const MS=[['Hello, invoice 118 is due on 15 Mar.','en'],['भुगतान 18 दिन देर से है, कृपया तारीख बताइए।','hi'],['कलम 16 नुसार व्याज ₹21,400 झाले आहे.','mr'],['LEGAL NOTICE under the MSMED Act, 2006','en']];
m.innerHTML=MS.map((x,i)=>`<g class="msg" transform="translate(${470+i*18},${150+i*82})" opacity="0"><rect x="0" y="0" width="${Math.max(260,x[0].length*8.2)}" height="56" rx="14" fill="${i===3?'#14302e':'#fffdf8'}" stroke="#14302e"/><text x="16" y="34" font-family="Space Grotesk,Noto Sans Devanagari" font-size="16" fill="${i===3?'#fbf7ef':'#14302e'}">${esc(x[0])}</text></g>`).join('');
const F=['Statement of claim','Annexure A · interest by month','Udyam certificate','Invoice and delivery proof','Reminders with dates'];
$('#file').innerHTML=F.map((x,i)=>`<g class="pg" opacity="0" transform="translate(${-130+i*8},${-110+i*26})"><rect width="260" height="60" rx="8" fill="#fffdf8" stroke="#14302e"/><rect x="14" y="14" width="10" height="10" fill="#2e8b57"/><text x="32" y="25" font-family="Space Grotesk" font-size="15" font-weight="600" fill="#14302e">${esc(x)}</text><text x="32" y="44" font-family="IBM Plex Mono" font-size="11" fill="#6f817d">ready for the MSME ODR portal</text></g>`).join('');
let ch='';for(let i=0;i<14;i++)ch+=`<g class="coin" opacity="0"><circle r="14" fill="#e39b2d" stroke="#b8731a" stroke-width="2"/><text y="5" font-size="14" font-weight="700" text-anchor="middle" fill="#14302e">₹</text></g>`;$('#coins').innerHTML=ch;
const ACT=[['01','a1','a1s'],['02','a2','a2s'],['03','a3','a3s'],['04','a4','a4s'],['05','a5','a5s'],['06','a6','a6s']];
function acts(){$('#acts').innerHTML=ACT.map(([n,h,s],i)=>`<div class="act" data-i="${i}"><div class="n">ACT ${n}</div><h2>${esc(t(h))}</h2><p>${esc(t(s))}</p>${i===2?'<span class="num" id="actNum">₹0</span>':''}</div>`).join('')}
acts();document.addEventListener('nt:lang',()=>{acts();last=-1;tick()});
const S=$('#story'),truck=$('#truck'),inv=$('#inv'),cal=$('#cal'),meter=$('#meter'),msgs=$$('.msg'),pgs=$$('.pg'),file=$('#file'),stamp=$('#stamp'),coins=$$('.coin'),worker=$('#worker'),clerk=$('#clerk');
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ease=x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2,seg=(p,a,b)=>clamp((p-a)/(b-a));
let last=-1,ticking=false;
function tick(){ticking=false;const r=S.getBoundingClientRect(),p=clamp(-r.top/(r.height-innerHeight));$('#prog').style.width=(p*100)+'%';
 const i=Math.min(5,Math.floor(p*6));if(i!==last){$$('.act').forEach(a=>a.classList.toggle('on',+a.dataset.i===i));last=i}
 const a1=ease(seg(p,0,.15));truck.setAttribute('transform',`translate(${300+a1*460},0)`);worker.setAttribute('transform',`translate(0,${Math.sin(p*60)*1.5})`);
 const ip=seg(p,.08,.2);inv.setAttribute('opacity',clamp(ip*3));inv.setAttribute('transform',`translate(${420+ease(ip)*180},${300-ease(ip)*40}) rotate(${-8+ip*8})`);
 const days=Math.round(seg(p,.17,.42)*96);cal.setAttribute('opacity',clamp(seg(p,.15,.2)*2)*(1-seg(p,.62,.68)));$('#calN').textContent=days;
 const late=days>45;$('#calN').setAttribute('fill',late?'#c8472f':'#14302e');$('#calS').textContent=late?(days-45)+' days late':'due on day 45';$('#calS').setAttribute('fill',late?'#c8472f':'#2e8b57');
 $('#invBand').setAttribute('fill',late?'#c8472f':'#2e8b57');$('#invTxt').textContent=late?'OVERDUE':'ON TIME';
 const ii=interest(Math.max(0,days-45));meter.setAttribute('opacity',clamp(seg(p,.32,.36)*2)*(1-seg(p,.5,.54)));$('#meterFill').setAttribute('width',Math.min(396,ii/40000*396));$('#meterTxt').textContent=inr(ii)+' interest';const an=$('#actNum');if(an)an.textContent=inr(ii)+' after '+Math.max(0,days-45)+' late days';
 msgs.forEach((g,k)=>{const q=seg(p,.5+k*.035,.53+k*.035);g.setAttribute('opacity',q*(1-seg(p,.66,.7)));g.setAttribute('transform',`translate(${470+k*18+(1-q)*40},${150+k*82})`)});
 file.setAttribute('opacity',seg(p,.66,.7)*(1-seg(p,.84,.87)));pgs.forEach((g,k)=>{g.setAttribute('opacity',seg(p,.68+k*.025,.7+k*.025))});
 const sp=seg(p,.85,.9);stamp.setAttribute('opacity',sp);stamp.setAttribute('transform',`translate(600,300) scale(${2-ease(sp)*1}) rotate(${(1-sp)*-20})`);
 coins.forEach((c,k)=>{const q=seg(p,.88+k*.006,.96+k*.004),x=980-ease(q)*(700-k*6),y=380-Math.sin(q*Math.PI)*(160+k*8);c.setAttribute('opacity',q>0&&q<1?1:0);c.setAttribute('transform',`translate(${x},${y})`)});
 clerk.setAttribute('transform',`translate(${p>.85?-8:0},0)`);$('#sun').setAttribute('cy',150+p*60);$('#dash').setAttribute('transform',`translate(${-(a1*200)%48},0)`)}
addEventListener('scroll',()=>{if(!ticking){ticking=true;requestAnimationFrame(tick)}},{passive:true});addEventListener('resize',tick);tick();
/* features */
const I={read:'<path d="M10 6h20l8 8v28H10z" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><path d="M16 20h16M16 27h16M16 34h10" stroke="#e39b2d" stroke-width="2.4"/>',clock:'<circle cx="24" cy="24" r="17" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><path d="M24 13v11l8 5" stroke="#c8472f" stroke-width="2.6" fill="none" stroke-linecap="round"/>',rupee:'<circle cx="24" cy="24" r="17" fill="#e39b2d"/><path d="M16 15h16M16 21h16M21 15c6 0 8 3 8 6s-3 6-8 6l9 8" fill="none" stroke="#14302e" stroke-width="2.4" stroke-linecap="round"/>',chat:'<path d="M8 10h32v20H22l-8 7v-7H8z" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><path d="M14 18h20M14 24h12" stroke="#e39b2d" stroke-width="2.4"/>',case:'<rect x="8" y="14" width="32" height="24" rx="3" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><path d="M18 14v-5h12v5" fill="none" stroke="#14302e" stroke-width="2"/><path d="M8 24h32" stroke="#e39b2d" stroke-width="2.4"/>',cash:'<rect x="6" y="14" width="36" height="20" rx="3" fill="#d7eee0" stroke="#14302e" stroke-width="2"/><circle cx="24" cy="24" r="5" fill="#2e8b57"/>',risk:'<path d="M24 6l16 6v12c0 9-7 15-16 18C15 39 8 33 8 24V12z" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><path d="M17 24l5 5 9-10" stroke="#2e8b57" stroke-width="2.6" fill="none"/>',desk:'<rect x="8" y="12" width="32" height="24" rx="3" fill="#fffdf8" stroke="#14302e" stroke-width="2"/><path d="M14 30V22M22 30V18M30 30v-6" stroke="#c8472f" stroke-width="3"/>',bot:'<rect x="10" y="12" width="28" height="24" rx="8" fill="#14302e"/><circle cx="19" cy="24" r="3" fill="#e39b2d"/><circle cx="29" cy="24" r="3" fill="#e39b2d"/><path d="M24 12V6" stroke="#14302e" stroke-width="2"/>'};
const FT=[['read','Reads any paper','Invoices, POs, challans, Tally CSV and WhatsApp chats in 13 languages. Every fact shows the exact words it came from.',1],['clock','The legal clock','Acceptance, due date and the 45-day cap under Sections 2(b) and 15, with late objections caught.',0],['rupee','Interest by law','Section 16 compound interest with monthly rests, at 3 × the RBI Bank Rate, worked out per rupee and per payment.',0],
['chat','Reminders that escalate','Friendly, firm, interest demand, legal notice. Rewritten by AI in the buyer\'s language, numbers locked, sent from your own WhatsApp or email.',1],['case','Ready ODR case','Statement of claim, month-by-month interest annexure and a document checklist for the MSME ODR portal.',0],['cash','Cash now','Sell an invoice on TReDS today, or wait and claim interest. Niptara shows both in rupees.',0],
['risk','Buyer risk','A score from each buyer\'s real payment history with you, with the terms to ask for next time.',1],['desk','Buyer desk','For big buyers and their CAs: 43B(h) tax exposure, the MSME-1 list and invoices to pay this week.',0],['bot','Munshi, the helper','Ask by voice or text in your language. Munshi answers only from your numbers.',1]];
$('#fgrid').innerHTML=FT.map(([i,h,p,ai])=>`<article class="card plus feat"><svg viewBox="0 0 48 48" aria-hidden="true">${I[i]}</svg><h3>${esc(h)}</h3><p>${esc(p)}</p>${ai?'<span class="pill saff ai">AI inside, checked</span>':'<span class="pill green ai">Fixed rules</span>'}</article>`).join('');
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
