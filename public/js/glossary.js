/* Plain-language glossary. Opens from the book icon, the ? key, or /glossary. A reading aid, not legal or tax advice. */
(function(){
const G=[
['msme','MSME','Micro, Small and Medium Enterprise','Law','A business classed by its investment and turnover. From April 2025: micro up to ₹2.5 crore investment and ₹10 crore turnover, small up to ₹25 crore and ₹100 crore, medium up to ₹125 crore and ₹500 crore.','Settings › Business category',['udyam','msmed']],
['msmed','MSMED Act, 2006','Micro, Small and Medium Enterprises Development Act','Law','The law that sets the 45-day payment limit and the interest a buyer owes when it pays a micro or small supplier late. Medium firms and traders are not covered by the interest rule.','Landing › Law table',['s15','s16']],
['udyam','Udyam registration','','Law','The free government registration that proves you are a micro or small enterprise. The number looks like UDYAM-MH-26-0012345. You should be registered before the supply (Silpi Industries, 2021).','Settings › Udyam number',['msme','silpi']],
['s2b','Acceptance (s.2(b))','Section 2(b)','Law','Goods or services count as accepted on delivery unless the buyer objects in writing within 15 days. A complaint after 15 days does not move the clock.','Invoice detail › Accepted on',['s15']],
['s15','45-day limit (s.15)','Section 15','Law','The buyer must pay by the agreed date, and the agreed date can never be more than 45 days after acceptance. With no written agreement, payment is due in 15 days.','Invoice detail › Due on',['s2b','s16']],
['s16','Interest (s.16)','Section 16','Law','If the buyer pays late, it owes compound interest with monthly rests at three times the RBI Bank Rate, from the day after the due date. This is 18.75% a year today.','Overview › Interest owed',['bankrate','monthlyrest']],
['bankrate','Bank Rate','','Money','A rate the RBI notifies, used by the MSMED Act to set late-payment interest. It is 6.25% after the RBI policy of December 2026, so Section 16 interest is 18.75%.','Status page › Bank Rate',['s16']],
['monthlyrest','Monthly rests','','Money','Interest is added to the amount owed every month, and the next month\'s interest is worked out on the bigger figure. That is why an unpaid amount grows fast.','Recover › Interest annexure',['s16']],
['s17','Recovery (s.17)','Section 17','Law','The supplier can recover the amount due with Section 16 interest.','Recover',['s18']],
['s18','Council reference (s.18)','Section 18','Law','A supplier can take a dispute to the Micro and Small Enterprises Facilitation Council, which first tries conciliation and then decides by arbitration.','Recover › Build case',['msefc','odr']],
['msefc','MSEFC','Micro and Small Enterprises Facilitation Council','Law','The state body that hears delayed-payment cases under Section 18.','Recover › Build case',['s18','odr']],
['odr','MSME ODR portal','Online Dispute Resolution','Law','The government portal (odr.msme.gov.in) where micro and small firms file new delayed-payment cases since 15 October 2025. Niptara prepares the claim; you file it yourself.','Recover › ODR case',['samadhaan','s18']],
['samadhaan','MSME Samadhaan','','Law','The earlier government portal for delayed-payment cases. Its data shows 2,56,892 cases filed worth ₹55,244 crore.','Landing › numbers',['odr']],
['s22','Disclosure (s.22)','Section 22','Law','Buyers who must have their accounts audited have to show unpaid MSME dues and interest in their annual accounts.','Buyer desk',['msme1']],
['s23','No deduction for interest (s.23)','Section 23','Tax','Interest a buyer pays under the MSMED Act cannot be deducted when it works out its income tax.','Buyer desk',['43bh']],
['43bh','43B(h)','Income Tax Act section 43B(h)','Tax','If a buyer pays a micro or small supplier after the legal due date, the expense is allowed only in the year it is actually paid. Unpaid bills at year end can raise the buyer\'s tax.','Buyer desk › 43B(h)',['s23','fy']],
['msme1','MSME-1','MSME Form I','Tax','A half-yearly return to the Ministry of Corporate Affairs listing dues to MSMEs pending over 45 days. Filed by 30 April and 31 October.','Buyer desk › MSME-1',['s22']],
['treds','TReDS','Trade Receivables Discounting System','Money','RBI-licensed platforms (RXIL, M1xchange, Invoicemart and others) where a supplier can sell an approved invoice for cash before the due date. Companies with over ₹250 crore turnover must join.','Cash › TReDS',['discount']],
['discount','Discount rate','','Money','What a TReDS financier charges to pay you early, as a yearly rate. Niptara compares that cost with the interest you could claim by waiting.','Cash › TReDS',['treds']],
['gstin','GSTIN','Goods and Services Tax Identification Number','Tax','The 15-character GST number of a business. Niptara reads it from invoices to match buyers.','Invoice form',[]],
['fy','Financial year','','Tax','India\'s accounting year, 1 April to 31 March. 43B(h) and MSME-1 work by financial year.','Buyer desk',['43bh']],
['limitation','Limitation','Limitation Act, 1963','Law','A claim generally has to be filed within three years of the payment falling due, and this applies to Council cases (Sonali Power, 2025). Niptara warns you as an invoice gets near three years.','Overview › Warnings',['s18']],
['silpi','Silpi Industries','Silpi Industries v. Kerala SRTC (2021)','Case','Supreme Court case: you must be registered as an MSME before the supply to claim the Act\'s protection.','Landing › Real cases',['udyam']],
['ageing','Ageing','','Product','Your unpaid money grouped by how late it is: not due, 1 to 30 days, 31 to 60, 61 to 90, over 90.','Overview › Ageing',[]],
['stage','Stage','','Product','Where an invoice sits on the recovery ladder: friendly note, polite reminder, firm reminder, interest demand, legal notice, ODR case.','Invoices › Next step',['ladder']],
['ladder','Recovery ladder','','Product','The six steps Niptara suggests, each starting on a set day after the due date, so you never skip from polite to legal in one jump.','Recover',['stage']],
['risk','Risk grade','','Product','A grade from A to D for each buyer, worked out only from how late they have paid you before. The same history always gives the same grade.','Buyers',[]],
['replylink','Reply link','','Product','A page you send the buyer where they can promise a date, say they have paid, raise a dispute or ask a question. Their answer comes back to your invoice.','Recover › Share with buyer',['stage']],
['brief','Morning brief','','Product','A short list of who to chase today and what is at stake, written by the AI from your own numbers, or by fixed rules when the AI is off.','Overview › Today',['munshi']],
['munshi','Munshi','','Product','The helper in the corner of every page. Ask by voice or text in your language; it answers only from your own numbers.','Robot button, bottom right',['brief']],
['quotecheck','Quote check','','Product','When the AI reads a paper, each fact must quote the exact words it came from. A fact with no quote is dropped.','Read an invoice',['numberlock']],
['numberlock','Number lock','','Product','When the AI rewrites a reminder, every amount, rate and date must match the original. If one changes, Niptara uses the fixed template instead.','Recover › Message',['quotecheck']],
['guided','Guided path','','Product','Seven real tasks that walk you through Niptara as supplier, buyer and CA. Each step ticks only when the thing has really happened in your workspace.','Top bar › Guided path',[]],
['roles','Seats','','Product','Supplier, buyer and CA see the same rules from their own side. The sample business lets you switch between them.','Top bar › Seat',['guided']],
['utr','UTR','Unique Transaction Reference','Money','The reference number of a bank transfer (NEFT, RTGS or IMPS). Buyers give it on the reply link when they say they have paid.','Reply link',['replylink']],
['notice','Legal notice','','Law','A formal demand letter before a case, stating the amount, interest and the law. Niptara drafts it; you or your lawyer send it.','Recover › Legal notice',['ladder']],
['amend','MSMED Amendment 2026','','Law','Changes passed by Parliament in August 2026: mediation within 90 days, awards within 90 days of pleadings, part release of money when a buyer\'s challenge drags on, recovery as land revenue. Not in force until notified.','Landing › Law table',['s18']]
];
const CATS=['All','Law','Money','Tax','Case','Product'];
const $=(s,r=document)=>r.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let root,cat='All',q='';
function list(){const L=$('.list',root);const f=G.filter(g=>(cat==='All'||g[3]===cat)&&(!q||(g[1]+' '+g[2]+' '+g[4]).toLowerCase().includes(q)));
 L.innerHTML=f.length?'<dl>'+f.map(g=>`<div class="term" id="g-${g[0]}"><dt>${esc(g[1])}${g[2]?`<small>${esc(g[2])}</small>`:''}</dt><dd>${esc(g[4])}</dd>${g[5]?`<div class="where">Where: ${esc(g[5])}</div>`:''}${g[6].length?`<div class="see">See also: ${g[6].map(s=>{const x=G.find(y=>y[0]===s);return x?`<a data-go="${s}">${esc(x[1])}</a>`:''}).join(', ')}</div>`:''}</div>`).join('')+'</dl>':'<p>No term matches. Try another word.</p>'}
function build(){if(root)return;const back=document.createElement('div');back.className='gl-back';root=document.createElement('aside');root.className='gl';root.setAttribute('aria-label','Glossary');root.setAttribute('role','dialog');
 root.innerHTML=`<header><h2>Glossary</h2><span class="mono" style="color:var(--mute)">${G.length} terms</span><button class="icon-btn" aria-label="Close glossary" data-x>✕</button></header><div class="gl-tools"><input type="search" placeholder="Search a word, e.g. 43B(h) or acceptance" aria-label="Search the glossary"><div class="cats">${CATS.map(c=>`<button data-c="${c}" class="${c==='All'?'on':''}">${c}</button>`).join('')}</div></div><div class="list"></div><div class="disc">A reading aid, not legal or tax advice. Rules change; check with your CA.</div>`;
 document.body.append(back,root);back.addEventListener('click',close);$('[data-x]',root).addEventListener('click',close);
 $('input',root).addEventListener('input',e=>{q=e.target.value.trim().toLowerCase();list()});
 $('.cats',root).addEventListener('click',e=>{const b=e.target.closest('[data-c]');if(!b)return;cat=b.dataset.c;root.querySelectorAll('.cats button').forEach(x=>x.classList.toggle('on',x===b));list()});
 $('.list',root).addEventListener('click',e=>{const a=e.target.closest('[data-go]');if(a)go(a.dataset.go)});root._back=back;list()}
function go(id){cat='All';q='';$('input',root).value='';root.querySelectorAll('.cats button').forEach(x=>x.classList.toggle('on',x.dataset.c==='All'));list();const el=$('#g-'+id,root);if(el){el.classList.add('hl');el.scrollIntoView({block:'center'});setTimeout(()=>el.classList.remove('hl'),2200)}}
function open(id){build();root.classList.add('on');root._back.classList.add('on');if(id)go(id);else setTimeout(()=>$('input',root).focus(),50)}
function close(){if(!root)return;root.classList.remove('on');root._back.classList.remove('on')}
document.addEventListener('click',e=>{const b=e.target.closest('[data-gloss]');if(b){e.preventDefault();open(b.dataset.gloss||'')}});
document.addEventListener('keydown',e=>{if(e.key==='Escape')close();if(e.key==='?'&&!/INPUT|TEXTAREA|SELECT/.test((e.target.tagName||''))&&!e.target.isContentEditable){e.preventDefault();open()}});
window.NT_GLOSS={terms:G,open,close};
if(document.body.dataset.page==='glossary'){open(location.hash.slice(1)||'');}
})();
