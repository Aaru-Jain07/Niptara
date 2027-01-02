/* One question at a time, then the real page for your case. Nothing here is a sample: the answers become your own workspace in this browser. */
(function(){
const {$,api,inr,fdate,esc,store}=NT;
document.querySelectorAll('select.lang').forEach(NT.langSelect);NT.apply();
const qs=new URLSearchParams(location.search);let role=qs.get('role');
const today=new Date(),iso=d=>NT.iso(d),ago=n=>{const d=new Date(today);d.setDate(d.getDate()-n);return iso(d)};
const ic={
 owed:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#fdf1de"/><path d="M15 18h18M15 24h18M20 18c8 0 8 12 0 12l9 8" fill="none" stroke="#c27a12" stroke-width="3" stroke-linecap="round"/></svg>',
 pay:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#e3ebf8"/><rect x="11" y="16" width="26" height="17" rx="3" fill="none" stroke="#1b6f73" stroke-width="3"/><path d="M11 22h26" stroke="#1b6f73" stroke-width="3"/></svg>',
 ca:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#e6f4ee"/><path d="M15 14h14l5 5v16H15z" fill="none" stroke="#1f9d6a" stroke-width="3" stroke-linejoin="round"/><path d="M19 24h10M19 29h8" stroke="#1f9d6a" stroke-width="3" stroke-linecap="round"/></svg>',
 late:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#fbe8eb"/><circle cx="24" cy="25" r="11" fill="none" stroke="#d1495b" stroke-width="3"/><path d="M24 19v6l4 3" stroke="#d1495b" stroke-width="3" stroke-linecap="round" fill="none"/></svg>',
 ahead:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#e6f4ee"/><path d="M16 25l6 6 11-13" fill="none" stroke="#1f9d6a" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
 dispute:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#fdf1de"/><path d="M24 14l11 20H13z" fill="none" stroke="#c27a12" stroke-width="3" stroke-linejoin="round"/><path d="M24 22v5M24 30v1" stroke="#c27a12" stroke-width="3" stroke-linecap="round"/></svg>',
 yes:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#e6f4ee"/><path d="M16 25l6 6 11-13" fill="none" stroke="#1f9d6a" stroke-width="3.5" stroke-linecap="round"/></svg>',
 no:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#fbe8eb"/><path d="M17 17l14 14M31 17L17 31" stroke="#d1495b" stroke-width="3.5" stroke-linecap="round"/></svg>',
 maybe:'<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" fill="#e3ebf8"/><path d="M19 19a5 5 0 1 1 7 5c-2 1-2 2-2 4M24 33v1" fill="none" stroke="#1b6f73" stroke-width="3" stroke-linecap="round"/></svg>'};
const BG={supplier:'/img/model/f000.jpg',buyer:'/img/model/f020.jpg',ca:'/img/model/f030.jpg',none:'/img/model/f056.jpg'};
const A={};let i=0;
const FLOWS={
 supplier:[
  {k:'state',h:'Is a buyer late in paying you?',why:'This decides the first thing Niptara does for you.',opts:[['late','Yes, the date has passed','late'],['ahead','Not yet, I want to stay ahead','ahead'],['dispute','They say something is wrong with the goods','dispute']]},
  {k:'buyer',h:'Who is the buyer?',why:'The company name, as it appears on your invoice.',input:'text',ph:'For example, Orion Autoparts Ltd',def:'My buyer'},
  {k:'amount',h:'How much is the invoice?',why:'The full invoice amount in rupees, including GST.',input:'num',ph:'480000',chips:[['50,000',50000],['2 lakh',200000],['5 lakh',500000],['12 lakh',1200000]]},
  {k:'delivered',h:'When did you deliver the goods?',why:'The legal clock starts on the day of delivery (Section 2(b)).',input:'date',chips:[['30 days ago',30],['60 days ago',60],['90 days ago',90],['150 days ago',150]]},
  {k:'days',h:'What credit did you agree in writing?',why:'The law caps it at 45 days, and at 15 days if nothing is in writing (Section 15).',opts:[['0','Nothing in writing','maybe'],['30','30 days','yes'],['45','45 days','yes'],['60','60 days','late'],['90','90 days','late']]},
  {k:'objection',h:'When did the buyer complain in writing?',why:'A complaint more than 15 days after delivery does not stop the clock.',when:()=>A.state==='dispute',opts:[['in','Within 15 days of delivery','dispute'],['late','More than 15 days after','late'],['never','Only on the phone, never in writing','no']]},
  {k:'udyam',h:'Which Udyam category is your business?',why:'Section 16 interest protects micro and small suppliers registered before the supply.',opts:[['micro','Micro','yes'],['small','Small','yes'],['medium','Medium','maybe'],['none','Not registered yet','no']]}],
 buyer:[
  {k:'msme',h:'Do you buy from micro or small businesses?',why:'The 45-day rule and the 43B(h) tax rule apply to payments to them.',opts:[['yes','Yes, several','yes'],['some','A few, I am not sure which','maybe'],['no','No','no']]},
  {k:'company',h:'Is your business a company?',why:'Companies file the MSME-1 return every half year.',opts:[['yes','Yes, a Pvt Ltd or Ltd company','yes'],['no','No, a firm, LLP or proprietor','no']]},
  {k:'turnover',h:'Is your yearly turnover above ₹250 crore?',why:'Then you must be on a TReDS platform, where suppliers can sell your invoices for cash.',opts:[['yes','Yes','yes'],['no','No','no']]},
  {k:'ledger',h:'Do you have your purchase ledger as a CSV file?',why:'Columns: supplier, category, activity, invoice, invoice_date, amount, agreed_days, paid_on, paid_amount.',file:true}],
 ca:[
  {k:'count',h:'How many of your clients deal with micro and small firms?',why:'Niptara keeps each client in its own books.',opts:[['few','1 to 5','yes'],['some','6 to 20','yes'],['many','More than 20','yes']]},
  {k:'side',h:'Which side are most of them on?',why:'Suppliers chase payments; buyers need 43B(h) and MSME-1.',opts:[['supplier','Suppliers who are owed money','owed'],['buyer','Buyers who pay MSMEs','pay'],['both','Both','ca']]},
  {k:'client',h:'What is your first client called?',why:'You can add the rest inside.',input:'text',ph:'Client business name',def:'First client'}]};
function setBg(){const u=BG[role||'none'];const im=new Image();im.onload=()=>{$('#bgf').style.backgroundImage=`url(${u})`};im.src=u}
function steps(){return role?FLOWS[role].filter(s=>!s.when||s.when()):[]}
function render(){setBg();const S=steps();const box=$('#q');
 if(!role){$('#bar').style.width='4%';box.innerHTML=`<section class="q"><p class="mono">Step 1</p><h1>Who are you?</h1><p class="why">Answer a few questions and Niptara opens the page for your case.</p><div class="opts">${[['supplier','I am owed money','Supplier','owed'],['buyer','I pay micro and small suppliers','Buyer','pay'],['ca','I advise clients','Chartered accountant','ca']].map(([k,l,s,g])=>`<button class="opt" data-role="${k}">${ic[g]}<span>${l}<small>${s}</small></span></button>`).join('')}</div></section>`;
  box.querySelectorAll('[data-role]').forEach(b=>b.onclick=()=>{role=b.dataset.role;history.replaceState(null,'','?role='+role);i=0;render()});return}
 if(i>=S.length)return result();
 const s=S[i];$('#bar').style.width=((i+1)/(S.length+1)*100)+'%';
 let body='';
 if(s.opts)body=`<div class="opts">${s.opts.map(([v,l,g])=>`<button class="opt ${A[s.k]===v?'on':''}" data-v="${esc(v)}">${ic[g]||''}<span>${esc(l)}</span></button>`).join('')}</div>`;
 else if(s.file)body=`<div class="opts"><label class="opt" for="lf">${ic.yes}<span>Choose the CSV file<small id="lfn">${A.ledger?'File ready':'It stays in your browser until you save it'}</small></span></label><button class="opt" data-v="">${ic.maybe}<span>I will add it later</span></button></div><input type="file" id="lf" accept=".csv,text/csv" hidden>`;
 else{const v=A[s.k]!=null?A[s.k]:'';const t=s.input==='date'?'date':s.input==='num'?'text':'text';
  body=`<form class="field" id="ff"><input id="fi" type="${t}" ${s.input==='num'?'inputmode="numeric"':''} placeholder="${esc(s.ph||'')}" value="${esc(s.input==='date'&&!v?ago(60):v)}" aria-label="${esc(s.h)}"><button class="btn saff">Next</button></form>${s.chips?`<div class="chips">${s.chips.map(([l,v])=>`<button type="button" data-c="${v}">${esc(l)}</button>`).join('')}</div>`:''}`}
 box.innerHTML=`<section class="q"><p class="mono">Question ${i+1} of ${S.length}</p><h1>${esc(s.h)}</h1><p class="why">${esc(s.why)}</p>${body}<div class="nav2"><button class="btn ghost sm" id="bk">Back</button>${s.opts||s.file?'':'<span></span>'}</div></section>`;
 $('#bk').onclick=()=>{if(i===0){role=null;history.replaceState(null,'','/start');}else i--;render()};
 box.querySelectorAll('[data-v]').forEach(b=>b.onclick=()=>{A[s.k]=b.dataset.v;i++;render()});
 const lf=$('#lf');if(lf)lf.onchange=async e=>{const f=e.target.files[0];if(!f)return;A.ledger=await f.text();i++;render()};
 const ff=$('#ff');if(ff){const fi=$('#fi');fi.focus();ff.onsubmit=e=>{e.preventDefault();let v=fi.value.trim();if(s.input==='num'){v=+v.replace(/[^\d.]/g,'');if(!v)return fi.focus()}if(!v)v=s.def||'';if(!v)return fi.focus();A[s.k]=v;i++;render()};
  box.querySelectorAll('[data-c]').forEach(c=>c.onclick=()=>{fi.value=s.input==='date'?ago(+c.dataset.c):c.dataset.c;ff.requestSubmit()})}}
function workspace(){
 if(role==='supplier'){const cat=A.udyam==='small'?'small':A.udyam==='medium'?'medium':'micro';
  const inv={id:'inv1',party:A.buyer||'My buyer',number:'INV-1',amount:+A.amount,invoice_date:A.delivered,delivered_on:A.delivered,agreed_days:A.days==='0'?null:+A.days,payments:[],source:'start'};
  if(A.state==='dispute'&&A.objection==='in'){const d=new Date(A.delivered);d.setDate(d.getDate()+7);inv.objection_on=iso(d);inv.objection_note='Buyer raised a written complaint within 15 days.'}
  if(A.state==='dispute'&&A.objection==='late'){const d=new Date(A.delivered);d.setDate(d.getDate()+20);inv.objection_on=iso(d);inv.objection_note='Buyer complained in writing more than 15 days after delivery.'}
  return {profile:{name:'',udyam:'',category:cat,activity:'manufacturing',lang:NT.lang,role:'supplier',registered:A.udyam!=='none'},invoices:[inv],buyers:{},events:[],flags:{},shares:[],ledger:'',clients:[]}}
 if(role==='buyer')return {profile:{name:'',category:'large',lang:NT.lang,role:'buyer',company:A.company==='yes',turnover_over_250:A.turnover==='yes'},invoices:[],buyers:{},events:[],flags:{},shares:[],ledger:A.ledger||'',clients:[]};
 const blankC=t=>({profile:{name:A.client||'First client',category:t==='supplier'?'micro':'large',role:t},invoices:[],buyers:{},events:[],flags:{},shares:[],ledger:'',clients:[]});
 const t=A.side==='buyer'?'buyer':'supplier';
 return {profile:{name:'',lang:NT.lang,role:'ca'},invoices:[],buyers:{},events:[],flags:{},shares:[],ledger:'',clients:[{id:'c1',name:A.client||'First client',type:t,workspace:blankC(t)}]}}
async function result(){$('#bar').style.width='100%';const box=$('#q');box.innerHTML='<section class="q"><p class="mono">Working it out…</p></section>';const ws=workspace();let html='',go='overview',warn=[];
 try{
  if(role==='supplier'){const r=await api('compute',{workspace:ws});const c=r.invoices[0];go=c.days_late>60?'recover':c.status==='overdue'?'recover':'invoices';
   if(A.udyam==='medium')warn.push('Section 16 interest protects micro and small suppliers. As a medium business you can still chase the money, but the compound interest rule does not apply.');
   if(A.udyam==='none')warn.push('The Act protects suppliers registered on Udyam before the supply (Silpi Industries, Supreme Court 2021). Register on udyamregistration.gov.in before your next supply.');
   html=`<h1>${c.status==='overdue'?`${esc(ws.invoices[0].party)} is ${c.days_late} days late.`:c.status==='disputed'?'The clock is on hold while the complaint is open.':`Payment is due on ${fdate(c.due_on)}.`}</h1>
   <p class="why">${esc(c.acceptance_note.charAt(0).toUpperCase()+c.acceptance_note.slice(1))}${c.terms_note?' · '+esc(c.terms_note):''}</p>
   <dl><div><dt>Legal due date</dt><dd>${fdate(c.due_on)}</dd></div><div><dt>Days late</dt><dd class="${c.days_late?'red':'green'}">${c.days_late}</dd></div><div><dt>Interest owed today</dt><dd class="${c.interest?'red':''}">${inr(c.interest)}</dd></div><div><dt>Claim today</dt><dd>${inr(c.total_claim||c.outstanding)}</dd></div></dl>
   <p><b>Next step:</b> ${esc((c.steps.find(s=>s.state==='now')||{}).label||'Nothing to send yet. Niptara reminds you three days before the due date.')}</p>`}
  else if(role==='buyer'){go='payables';let d=null;if(ws.ledger){try{d=await api('buyer-check',{csv:ws.ledger})}catch(e){}}
   const L=[];if(A.msme!=='no')L.push('Pay micro and small suppliers within 45 days of acceptance, or by the agreed date if it is earlier (Section 15).','Late payments carry compound interest at 18.75% a year, and that interest is not deductible (Sections 16 and 23).','A bill still unpaid past its legal date on 31 March is not deductible that year (Income Tax Section 43B(h)).');
   if(A.company==='yes')L.push('File MSME-1 with the MCA: by 30 April for October to March, and by 31 October for April to September.');if(A.turnover==='yes')L.push('You must be registered on a TReDS platform, so suppliers can sell your invoices for cash.');
   html=`<h1>${A.msme==='no'?'The MSMED rules may not touch you yet.':'Here is what applies to you.'}</h1><ul>${L.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>${d?`<dl><div><dt>MSME bills checked</dt><dd>${d.rows}</dd></div><div><dt>43B(h) at risk</dt><dd class="red">${inr(d.this_year.disallowed)}</dd></div><div><dt>Interest owed</dt><dd class="red">${inr(d.interest_payable)}</dd></div></dl>`:'<p class="why">Add your ledger inside to see the bills at risk.</p>'}`}
  else{go='clients';html=`<h1>Your client list is ready.</h1><p class="why">${esc(A.client||'First client')} is in as a ${A.side==='buyer'?'buyer':'supplier'}. Add the rest, then open each client to work in their books.</p>`}
 }catch(e){html=`<h1>Could not reach the server.</h1><p class="why">${esc(e.message)}</p>`}
 box.innerHTML=`<section class="q res"><p class="mono">Your case</p>${html}${warn.map(w=>`<p class="warn">${esc(w)}</p>`).join('')}
  <div class="nav2"><button class="btn ghost sm" id="bk">Back</button><span style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn ghost" href="/signin?role=${role}" id="acct">Save with an account</a><button class="btn saff" id="open">Open my page</button></span></div>
  <p class="hint" style="margin-top:10px">Your answers stay in this browser until you make an account. Niptara is not legal advice; check the numbers with your CA before you file.</p></section>`;
 $('#bk').onclick=()=>{i=steps().length-1;render()};
 $('#acct').onclick=()=>{store.set('signup-role',role);store.set('pending-ws',ws)};
 $('#open').onclick=()=>{store.set('mode','local');store.set('local-ws',ws);store.set('signup-role',role);store.del('ca-client');location.href='/app#'+go}}
render();
})();
