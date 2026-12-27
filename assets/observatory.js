/* Offline observatory components. No network requests or external dependencies. */
(function(root){
'use strict';
const fields=['amount_usd','currency','start_date','end_date','topic','country','scope','linked_outputs'];
const known=v=>v!==null&&v!==undefined&&v!=='';
function completeness(rows,key,columns=fields){const groups=new Map();for(const r of rows){const k=known(r[key])?typeof r[key]==='object'?JSON.stringify(r[key]):String(r[key]):'Unknown';if(!groups.has(k))groups.set(k,[]);groups.get(k).push(r)}return [...groups].map(([name,rs])=>({name,n:rs.length,cells:columns.map(f=>({field:f,known:rs.filter(r=>known(r[f])).length,missing:rs.filter(r=>!known(r[f])).length}))}));}
function issues(rows,columns=fields){return rows.flatMap(r=>columns.filter(f=>!known(r[f])).map(f=>({id:r.id+'|missing|'+f,award_id:r.id,issue:'Missing '+f,status:'unverified',source_evidence:r.source_url||'',provenance:r.provenance??null})).concat(r.start_date&&r.end_date&&r.start_date>r.end_date?[{id:r.id+'|dates',award_id:r.id,issue:'End precedes start',status:'unverified',source_evidence:r.source_url||''}]:[]));}
function classify(row,ref){return {health:ref?.health?.[row.primary_topic?.id]??'Unclassified',income:ref?.income?.[row.country]??'Unclassified'};}
function validateReference(ref){if(!ref||typeof ref.version!=='string'||!ref.version||typeof ref.source!=='string'||!ref.source||typeof ref.effective_date!=='string'||!ref.health||!ref.income)throw Error('Reference requires version, source, effective_date, health and income mappings.');for(const map of [ref.health,ref.income])if(Array.isArray(map)||typeof map!=='object'||Object.values(map).some(v=>typeof v!=='string'))throw Error('Classification mappings must contain string labels.');return ref;}
const api={completeness,issues,classify,validateReference};
if(typeof module!=='undefined')module.exports=api;
if(typeof document==='undefined')return;
let view='Funding Landscape',reference=null,lastDataset=null;const reviews=new Map();
function e(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;}
function download(name,value){const a=e('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
// Approximate label anchors, not national borders; unmapped countries are listed explicitly.
const anchors={US:[-98,39],CA:[-106,56],BR:[-52,-14],GB:[-2,54],DE:[10,51],FR:[2,46],NP:[84,28],IN:[79,22],CN:[104,35],JP:[138,36],AU:[134,-25],ZA:[25,-29],KE:[38,0],NG:[8,9],BD:[90,24],UG:[32,1],ET:[40,9],PK:[69,30],CH:[8,47],NL:[5,52]};
function table(headers){const t=e('table'),tr=e('tr');headers.forEach(x=>tr.append(e('th',x)));t.append(tr);return t;}
api.render=function(rows,dataset){
if(lastDataset!==dataset){reviews.clear();EquityView.reset();lastDataset=dataset;}
const tabs=document.getElementById('tabs');tabs.replaceChildren();
for(const name of ['Funding Landscape','Global Health Equity','Metadata Quality','Award Explorer','Methodology']){const b=e('button',name);b.setAttribute('aria-pressed',String(view===name));b.onclick=()=>{view=name;api.render(rows,dataset)};tabs.append(b)}
for(const section of document.querySelectorAll('[data-view]'))section.hidden=section.dataset.view!==view;
document.querySelector('.kpis').hidden=view==='Global Health Equity';
const equity=document.getElementById('equity');equity.replaceChildren();
const target=document.getElementById('observatory');target.replaceChildren();
if(view==='Funding Landscape'){target.append(e('h2','Scope of this view'),e('p','Selected records only. Recorded amounts are conditional on availability; missing values are not zero. No global representativeness is claimed.'));return;}
if(view==='Global Health Equity'){
EquityView.render(equity,rows,dataset,reference,download);
target.append(e('h2','Recipient map ? all filtered records'),e('p','Approximate longitude/latitude label map. Counts use one assigned country per award. Multiple-country awards remain separate; no money is allocated using assumed shares. Click a marker to filter.'));
const map=e('div');map.className='map';map.setAttribute('aria-label','Geographic award-count map');const counts=new Map();rows.forEach(r=>counts.set(r.country||'Unknown',(counts.get(r.country||'Unknown')||0)+1));const list=e('ul');
for(const [code,n] of counts){list.append(e('li',code+': '+n+(anchors[code]?'':' (not plotted)')));if(anchors[code]){const [lon,lat]=anchors[code],b=e('button',code+' '+n);b.style.left=((lon+180)/360*100)+'%';b.style.top=((90-lat)/180*100)+'%';b.onclick=()=>{document.getElementById('country').value=code;document.getElementById('country').dispatchEvent(new Event('change'))};map.append(b)}}target.append(map,list);
return;
}
const captured=dataset.schema_version==='1.0'?fields.filter(f=>!['currency','start_date','end_date'].includes(f)):fields;
if(view==='Metadata Quality'){
if(captured.length<fields.length)target.append(e('p','Schema 1.0 did not capture currency or exact dates. These fields are excluded from this review.'));
for(const key of ['funder','provenance','year']){target.append(e('h3','Completeness by '+key));const t=table(['Group / denominator',...captured]);t.className='heat';for(const g of completeness(rows,key,captured)){const tr=e('tr');tr.append(e('td',g.name+' / '+g.n));for(const c of g.cells){const td=e('td',c.known+' known / '+c.missing+' missing');td.style.backgroundColor='hsl(165 30% '+(97-35*c.known/g.n)+'%)';tr.append(td)}t.append(tr)}const wrap=e('div');wrap.style.overflow='auto';wrap.append(t);target.append(wrap)}return;
}
if(view==='Award Explorer'){
const generated=issues(rows,captured),exportButton=e('button','Export audit register (JSON)');exportButton.onclick=()=>download('audit-register.json',{schema_version:'1.0',dataset_type:dataset.dataset_type,manifest:dataset.manifest??null,classification:reference,issues:generated.map(i=>({...i,...reviews.get(i.id)}))});target.append(e('h2','Audit issue register'),e('p','Missingness flags require review; they are not proof of an error. Status and evidence edits persist during this dataset session. Export before closing.'),exportButton);
const t=table(['Award','Issue','Verification status','Source evidence / review notes']);t.className='audit';for(const i of generated){const tr=e('tr'),status=e('select'),input=e('input');['unverified','verified','dismissed'].forEach(s=>{const o=e('option',s);o.value=s;status.append(o)});const saved=reviews.get(i.id)||i;status.value=saved.status;input.value=saved.source_evidence;input.setAttribute('aria-label','Evidence for '+i.id);status.setAttribute('aria-label','Status for '+i.id);const save=()=>reviews.set(i.id,{status:status.value,source_evidence:input.value});status.onchange=save;input.oninput=save;tr.append(e('td',i.award_id),e('td',i.issue));for(const control of [status,input]){const td=e('td');td.append(control);tr.append(td)}t.append(tr)}target.append(t);return;
}
target.append(e('h2','Methodology and classification references'),e('p','The equity tab uses World Bank FY2027 groups by default. A nonempty imported income mapping replaces this reference. No health taxonomy is assumed. Import a reviewed reference JSON with version, source, effective_date, health (topic ID to label) and income (country code to group). Unmatched records remain Unclassified. Income classification is a fixed reference-date comparison, not a historical classification.'));
const input=e('input');input.type='file';input.accept='.json';input.setAttribute('aria-label','Import classification reference');const note=e('p',reference?'Loaded '+reference.version+' from '+reference.source:'No classification reference loaded.');input.onchange=async()=>{try{const next=validateReference(JSON.parse(await input.files[0].text()));Equity.validateIncome(next.income);reference=next;api.render(rows,dataset)}catch(err){note.textContent=err.message}};target.append(input,note,e('pre',JSON.stringify(dataset.manifest||{note:'Legacy dataset: no extraction manifest'},null,2)));
if(reference){const reset=e('button','Restore default reference');reset.onclick=()=>{reference=null;api.render(rows,dataset)};target.append(reset)}
const counts=new Map();rows.forEach(r=>{const label=classify(r,reference).health;counts.set(label,(counts.get(label)||0)+1)});for(const [k,n] of counts)target.append(e('p','Health classification '+k+': '+n));
};root.Observatory=api;
})(typeof globalThis!=='undefined'?globalThis:this);
