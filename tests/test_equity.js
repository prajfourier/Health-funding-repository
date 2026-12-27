const assert = require('node:assert/strict');
const {compare,readEvidence} = require('../assets/equity');
const ref = require('../assets/income');
const base = {scope:true, child_award:false, amount_usd:100};
const records = [
  {...base, id:'a', institution_awarded:[{country_code:'GB'}],
    recipient_countries:[{country_code:'NP',basis:'organisation_location'}],
    researcher_affiliations:[{country_code:'US',basis:'investigator_affiliation'}]},
  {...base, id:'b', amount_usd:null, country:'US',country_basis:'Matched institution location'},
  {...base, id:'c', amount_usd:0, country:'NP',country_basis:'Award recipient geography'},
  {...base, id:'d', child_award:true, country:'NP',country_basis:'Award recipient geography'},
  {...base, id:'e', recipient_countries:[{country_code:'CA'},{country_code:'US'}]},
  {...base, id:'f', scope:null}, {...base, id:'g', scope:false}
];
const original = compare(records,ref);
assert.equal(original.total,5);
assert.equal(original.views.site.absent,5);
assert.equal(original.views.affiliation.classified,1);
assert.equal(original.views.institution.classified,2);
assert.equal(original.views.recipient.classified,3);
assert.equal(original.paired.length,0);
const group = (view,name) => original.views[view].groups.find(x=>x.group===name);
const lower = group('recipient','Lower middle income');
assert.deepEqual([lower.awards,lower.known,lower.sumUSD,lower.medianUSD,lower.child],[3,2,100,50,1]);
assert.equal(group('recipient','Multiple countries').sumUSD,100);
assert.equal(group('site','High income').sumUSD,null);
assert.equal(group('institution','High income').missing,1);
const dataset = {dataset_type:'synthetic_demo', records};
const file = {version:'demo', dataset_type:'synthetic_demo',
  records:[{id:'a',kind:'site',country_code:'UG',source:'Fictional site register',status:'verified'}]};
const evidence = readEvidence(file,dataset);
const paired = compare(records,ref,{all:true,evidence});
assert.equal(paired.total,7);
assert.deepEqual(paired.paired.map(p=>[p.affiliation,p.site,p.sumUSD]),[['High income','Low income',100]]);
for (const view of Object.values(paired.views)) {
  assert.equal(view.groups.reduce((s,g)=>s+g.awards,0),7);
  assert.equal(view.groups.reduce((s,g)=>s+g.sumUSD,0),400);
}
for (const change of [{id:'absent'},{source:''},{status:'unverified'},{kind:'recipient'}]) {
  assert.throws(()=>readEvidence({...file,records:[{...file.records[0],...change}]},dataset));
}
assert.equal(compare([],ref).views.site.classified,0);
assert.equal(compare(records,{income:{}}).views.recipient.classified,0);
console.log('Equity evidence isolation, paired analysis, scope and monetary checks passed.');
