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
api('demo').then(r=>{const res=r.result;$('#lgTot').textContent=short(res.totals.overdue)+' overdue · '+inr(res.totals.interest)+' interest today';
 const rows=res.invoices.filter(i=>i.outstanding>0).sort((a,b)=>b.days_late-a.days_late).slice(0,7);
 $('#lgBody').innerHTML=rows.map(i=>{const nx=(i.steps.find(s=>s.state==='now')||{}).label||'Nothing yet';return `<tr><td class="mono">${esc(i.number)}</td><td>${esc(i.party)}</td><td class="r">${inr(i.outstanding)}</td><td>${fdate(i.due_on)}</td><td class="r ${i.days_late>0?'red':''}">${i.days_late>0?i.days_late+' d':'in '+i.days_to_due+' d'}</td><td class="r">${i.interest>0?inr(i.interest):'–'}</td><td>${esc(nx)}</td></tr>`}).join('')}).catch(e=>{$('#lgBody').innerHTML='<tr><td colspan="7">'+esc(e.message)+'</td></tr>'});
/* the photo story: four shots of one desk, one invoice */
const CAP=[['Day 0','Goods delivered, invoice raised','Kale Precision Works sends 2,400 bushes to a buyer in Chakan. The order says 90 days. Niptara reads the invoice and marks the real due date: day 45.'],
 ['Day 46','The buyer goes quiet','The first reminder goes out on WhatsApp in Hindi, from your own number. Interest has started on ₹4,81,440 at 18.75% a year, compounded each month.'],
 ['Day 76','Still nothing, so the case is ready','Claim text, a month-by-month interest annexure and the checklist for the MSME ODR portal. You file it yourself.'],
 ['Day 91','Paid in full, with interest','Faced with a claim that grows every month, many buyers settle. Niptara marks the invoice paid and updates the buyer\'s risk score.']];
const S=$('#story'),fr=$$('.fr'),cap=$('#cap'),clk=$('#storyClock');let last=-1,tk=false;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const owed=late=>late<=0?0:481440*(Math.pow(1+RED/12,Math.floor(late/30.4375))*(1+RED*(late-Math.floor(late/30.4375)*30.4375)/365)-1);
function draw(){tk=false;const r=S.getBoundingClientRect(),p=clamp(-r.top/(r.height-innerHeight));$('#prog').style.width=(p*100)+'%';
 const i=Math.min(3,Math.floor(p*4)),local=clamp(p*4-i);
 fr.forEach((f,k)=>{f.classList.toggle('on',k===i);if(k===i)f.style.transform=`scale(${1.04+local*.06}) translate(${(k%2?-1:1)*local*1.2}%,${-local*.8}%)`});
 const days=Math.round([0,46,76,91][i]+local*[46,30,15,0][i]),late=Math.max(0,days-45);
 clk.innerHTML=`Day ${days}<span>${late?late+' days late · '+inr(owed(late))+' interest':'within the 45 legal days'}</span>`;
 if(i!==last){last=i;const c=CAP[i];cap.innerHTML=`<div class="mono n">${c[0]}</div><h2>${esc(c[1])}</h2><p>${esc(c[2])}</p>`;cap.classList.remove('in');void cap.offsetWidth;cap.classList.add('in')}}
addEventListener('scroll',()=>{if(!tk){tk=true;requestAnimationFrame(draw)}},{passive:true});addEventListener('resize',draw);draw();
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
