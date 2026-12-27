// Reproduce the maternal health pilot's research-only comparison offline.
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const {compare} = require('../assets/equity');
const reference = require('../assets/income');
const root = path.resolve(__dirname,'..');
const out = path.join(root,'output/equity');
const input = fs.readFileSync(path.join(root,'data/maternal_health_1000.json'));
const sha256 = createHash('sha256').update(input).digest('hex');
if (sha256 !== '74abda5af7705dc2219e1af977d0d7cd310b17c4401754a77cd00c4709162765') {
  throw Error('Expected the original December 2026 pilot file. Use the dashboard for other inputs.');
}
const dataset = JSON.parse(input);
const result = compare(dataset.records,reference);
const lines = ['dimension,group,awards,child_excluded,unknown_child_status,known_usd,missing_usd,sum_usd,median_usd'];
for (const [kind,view] of Object.entries(result.views)) {
  for (const g of view.groups) {
    lines.push([kind,g.group,g.awards,g.child,g.unknownHierarchy,g.known,g.missing,
                g.sumUSD?.toFixed(2),g.medianUSD?.toFixed(2)].join(','));
  }
}
fs.mkdirSync(out,{recursive:true});
fs.writeFileSync(path.join(out,'research_by_income.csv'),lines.join('\n')+'\n');
fs.writeFileSync(path.join(out,'comparison.json'),JSON.stringify({
  extracted:dataset.generated_at, query:dataset.query, sha256, reference,
  method:'Research flag true. Each dimension independently partitions the same sample. Nominal USD excludes child awards and unknown child flags. No imputation or international allocation.',
  ...result
},null,2)+'\n');
console.log('Exported research-only comparison in',out);
