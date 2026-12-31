"""Check released aggregate evidence without private data or external packages."""
import csv,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def run():
    claims=rows(ROOT/'manifests/claims.csv')
    for c in claims:
        p=ROOT/c['source']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==c['sha256'],str(p)
        selector=json.loads(c['selector'])
        found=[r for r in rows(p) if all(r.get(k)==str(v) for k,v in selector.items())]
        assert len(found)==1 and found[0][c['field']]==c['value'],c
    lineage=json.loads((ROOT/'figures/lineage.json').read_text())
    for fig in lineage:
        for path,h in fig['source_hashes'].items():
            assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h,path
        for ext in ['png','pdf','svg']:assert (ROOT/'figures'/f"{fig['figure']}.{ext}").is_file()
    from decimal import Decimal
    assert sum(Decimal(r['fractional_usd']) for r in rows(ROOT/'tables/domain_allocation.csv'))==Decimal('507639041.95')
    assert all(r['equal']=='True' for r in rows(ROOT/'tables/v1_reproduction.csv'))
    print(f'Passed: {len(claims)} claims, {len(lineage)} figure sets, allocation conservation and recorded V1 reproduction status. No private-data replay or human validation performed.')
if __name__=='__main__':run()
