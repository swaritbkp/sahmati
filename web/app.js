// Sahmati browser app. Mirrors the Python rules: the reader quotes, plain code decides. Nothing leaves the page. Not legal advice.
const C={};for(const k in D.patterns)C[k]=D.patterns[k].map(p=>new RegExp(p,'im'));
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const split=t=>t.replace(/\r\n?/g,'\n').replace(/([^\n.!?:;])\n(?=[a-z0-9(\u201c\u2018])/g,'$1 ').split(/(?<=[.!?])\s+(?=[A-Z0-9"'(\[\u201c\u2018])|\n+/).map(s=>s.trim()).filter(s=>s.length>1);
const ITEMS=/\b(name|e-?mail|phone|mobile|address|date of birth|location|payment|card|upi|device id|ip address|photo|gender|age|pan|aadhaa?r|bank account|passport|advertising id|health|biometric|contacts|cookies)\b/gi;
const INP=/settings?\b|toggle|in[- ]app|preference (centre|center)|privacy choices|manage consent|unsubscribe link|one[- ]click|dashboard|\b\w+ ?> ?\w+/i;
function days(q){const W={one:1,two:2,three:3,fifteen:15,thirty:30,ninety:90};let v=[];
 for(const s of q){const m=s.match(/(\d{1,3}|one|two|three|fifteen|thirty|ninety)\s*(?:working\s*)?(days?|hours|weeks?|months?)/i);
  if(m){const n=W[m[1].toLowerCase()]||+m[1];const u=m[2].toLowerCase().replace(/s$/,'');v.push(n*({day:1,hour:0,week:7,month:30}[u])||1)}}
 return v.length?Math.min(...v):null}
function decide(r,q){const id=r.id;
 if(id==='N01'){const n=new Set((q.join(' ').match(ITEMS)||[]).map(x=>x.toLowerCase())).size;return [n>=3?'pass':n?'unclear':'gap',q]}
 if(id==='N02')return [q.length>=2?'pass':q.length?'unclear':'gap',q];
 if(id==='N03')return [q.length?'pass':'unclear',q];
 if(id==='N04')return [q.length?'gap':'pass',q];
 if(id==='N05'){const i=q.filter(s=>INP.test(s));return [i.length?'pass':'gap',i.length?i:q]}
 if(id==='N06'){const l=q.join(' ').toLowerCase();const p=[/access|summary|copy/,/correct|update|complete|rectif/,/eras|delet/].map(x=>x.test(l));return [p.every(Boolean)?'pass':p.some(Boolean)?'unclear':'gap',q]}
 if(id==='N09'){const role=q.some(s=>/officer|dpo|contact person|privacy contact/i.test(s)),mail=q.some(s=>s.includes('@'));return [role&&mail?'pass':q.length?'unclear':'gap',q]}
 if(id==='N10'){const d=days(q);return [d!==null&&d<=90?'pass':'gap',q]}
 return [q.length?'pass':'gap',q]}
let LAST=[];
function checkNotice(){if(!$('t').value.trim()){LAST=[];$('out').innerHTML='<p class="warn">Paste a privacy notice first.</p>';return;}const S=split($('t').value);let rows='',dm=0,dn=0,pm=0,pn=0;LAST=[];
 for(const r of D.rules){const q=S.filter(s=>(C[r.id]||[]).some(x=>x.test(s)));const [v,qs]=decide(r,q);
  if(r.tier==='duty'){dn++;dm+=v==='pass'}else{pn++;pm+=v==='pass'}
  const fix=(D.actions[r.id]||{}).founder||r.fix;const quote=qs.length?qs[0].slice(0,200):'';
  if(v!=='pass')LAST.push({r,quote});
  rows+=`<tr><td>${esc(r.title)}<br><small>${r.tier} · ${esc(r.cite.join('; '))}</small></td><td class="${v}">${v}</td><td>${quote?'<q>'+esc(quote)+'</q>':'not found in your text'}</td><td>${v==='pass'?'':esc(fix)}</td></tr>`}
 $('out').innerHTML=`<div class="scores"><div class="score"><b>${dm}/${dn}</b>legal duties met (from 13 May 2027)</div><div class="score"><b>${pm}/${pn}</b>good practice met</div></div><table><tr><th>Check</th><th>Result</th><th>What your notice says</th><th>Fix</th></tr>${rows}</table>`}
function irysPack(){if(!$('t').value.trim()){LAST=[];$('out').innerHTML='<p class="warn">Paste a privacy notice first.</p>';return;}if(!LAST.length)checkNotice();
 const g=LAST.map(x=>`- ${x.r.id} ${x.r.title} (${x.r.tier}; ${x.r.cite.join('; ')}): ${x.quote?'"'+x.quote+'"':'not found on page'}`).join('\n');
 navigator.clipboard.writeText(D.irys_prompt+'\n\nGaps Sahmati found:\n'+(g||'- none in the visible text')+'\n\nAttach: the full notice, terms of use, vendor contracts, screenshots of sign-up and privacy settings.');
 $('toirys').textContent='Copied. Paste it into Irys Workbench';
 let note=$('irys-note');if(!note){note=document.createElement('p');note.id='irys-note';note.className='warn';$('toirys').parentElement.insertAdjacentElement('afterend',note)}
 note.textContent='Copied review brief. Paste into an Irys Workbench Matter for cited clause-by-clause review—or run "sahmati blackboard" / "sahmati swarm" from the CLI to export directly into @iqidis/blackboard-mcp and Stateful Swarms.'}
function checkSignup(){if(!$('h').value.trim()){$('outh').innerHTML='<p class="warn">Paste sign-up HTML first.</p>';return;}const doc=new DOMParser().parseFromString($('h').value,'text/html');const hits=[];
 const srcs=[...doc.querySelectorAll('script[src],img[src],iframe[src]')].map(e=>e.getAttribute('src'));
 for(const s of srcs)for(const d of D.trackers)if(s.includes(d)&&!hits.includes('loads '+d))hits.push('loads '+d);
 const inline=[...doc.querySelectorAll('script:not([src])')].map(e=>e.textContent).join('\n');
 for(const [p,n] of D.inline)if(new RegExp(p).test(inline))hits.push(n);
 const lab=e=>{const l=e.closest('label')||(e.id&&doc.querySelector(`label[for="${(typeof CSS!=='undefined'&&CSS.escape)?CSS.escape(e.id):e.id.replace(/"/g,'')}"]`))||(e.nextElementSibling&&e.nextElementSibling.tagName==='LABEL'?e.nextElementSibling:null);return l?l.textContent.trim().slice(0,120):(e.getAttribute('aria-label')||e.getAttribute('name')||'a checkbox')};
 const pre=[...doc.querySelectorAll('input[type=checkbox][checked]')].map(lab);
 const li=a=>a.map(x=>`<li>${esc(x)}</li>`).join('');
 $('outh').innerHTML=`<h3 class="${hits.length?'gap':'pass'}">${hits.length?hits.length+(hits.length===1?' sign':' signs')+' of ad or analytics tags loading before any choice':'No known ad or analytics tags found in this HTML'}</h3><ul>${li(hits)}</ul>
 <h3 class="${pre.length?'gap':'pass'}">${pre.length?pre.length+' box(es) come pre-ticked':'No pre-ticked boxes'}</h3><ul>${li(pre)}</ul>
 <p class="warn">Why it matters: consent must be a clear action (s6(1)); for under-18s, no tracking or targeted ads (s9(3)). Whether analytics needs consent depends on the purpose. Not legal advice: treat this as a prompt to check, not a legal verdict. Blind spot: tags a tag manager adds later, or that load after a click, are not seen.</p>`}
function kitHtml(){const safe=s=>s.replace(/[<>"`]/g,'');const ps=safe($('kp').value).split(',').map(s=>s.trim()).filter(Boolean).map(s=>({id:s.replace(/\*$/,'').toLowerCase().replace(/[^a-z0-9]+/g,'_').replace(/^_|_$/g,''),label:s.replace(/\*$/,'').trim(),required:s.endsWith('*')}));
 return D.panel.replaceAll('__COMPANY__',safe($('kc').value)).replaceAll('__EMAIL__',safe($('ke').value)).replaceAll('__VERSION__','v1').replaceAll('__ROUTE__','Settings > Privacy').replace('__PURPOSES__',JSON.stringify(ps))}
function buildKit(){$('kf').srcdoc='<!doctype html><meta charset="utf-8"><body style="margin:12px">'+kitHtml()}
function state(){const S=D.state,pc=(a,b)=>Math.round(100*a/b);
 const bars=S.headline.map(([l,n])=>`<tr><td>${esc(l)}</td><td style="width:45%"><div class="bar"><i style="width:${pc(n,S.n)}%"></i></div></td><td><b>${n}</b> of ${S.n}</td></tr>`).join('');
 const sec=S.sectors.map(s=>`<tr><td>${esc(s.name)}</td><td>${s.n}</td><td>${s.deemed}</td><td>${s.inproduct}</td><td>${s.names_dpdp}</td></tr>`).join('');
 $('st').innerHTML=`<h2>${S.deemed} of ${S.n} (${pc(S.deemed,S.n)}%) Indian privacy notices still say "by using our service, you agree"</h2>
 <p>Public privacy pages of 81 Indian businesses, read 23–25 Dec 2026 (40 consumer startups, 41 large firms including listed banks, insurers, brokers and big apps). Mean readiness: <b>${esc(S.mean_score)}</b> items; only <b>${S.inproduct} of ${S.n} (${pc(S.inproduct,S.n)}%)</b> let users withdraw consent inside the product. Irys legal AI coded 77 of 81 (final); 4 notices Irys could not open were read by hand on 25 Dec. Brands are not named: most DPDP duties (G.S.R. 846(E), corrigenda G.S.R. 892(E)) apply from 13 May 2027.</p>
 <table><tr><th>What the notice shows (final Ch 01 cohort)</th><th></th><th>Count</th></tr>${bars}</table>
 <h3>By sector (Dec 24 coded baseline, before 4 hand reads)</h3><table><tr><th>Sector</th><th>Notices</th><th>"By using you agree"</th><th>Withdraw in the product</th><th>Name the DPDP Act</th></tr>${sec}</table>
 <p class="warn"><b>Not legal advice.</b> Labels and method: benchmark/README.md. Agreement between readers (59 notices double-coded) is reported item by item in Ch 01 Table 3.1/3.2. Sector rows reflect the Dec 24 coded subset (77 Irys + 4 rule-reader); headline totals reflect the final Dec 25 hand read. Full report: Licensed, Listed, Not Yet Ready.</p>`}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{document.querySelectorAll('nav button,.tab').forEach(x=>x.classList.remove('on'));b.classList.add('on');$(b.dataset.t).classList.add('on')});
$('go').onclick=checkNotice;$('toirys').onclick=irysPack;$('goh').onclick=checkSignup;$('gok').onclick=buildKit;
$('copyk').onclick=()=>{navigator.clipboard.writeText(kitHtml());$('copyk').textContent='Copied'};
state();buildKit();
