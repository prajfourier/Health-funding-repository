"""Verify real-run integrity, scientific accounting and reproducible artifacts."""
import csv
import json
import math
from decimal import Decimal
import duckdb
from landscape.api import ROOT, BASE, digest, save

def run():
    manifest=json.loads((BASE/'manifest.json').read_text(encoding='utf8'))
    checked=set()
    for kind in ['queries','samples','references','groups','availability']:
        for q in manifest[kind]:
            for m in [q['response'],*q.get('additional_pages',[])]:
                raw=(BASE/m['raw']).read_bytes()
                assert digest(raw)==m['sha256']
                checked.add(m['sha256'])
            if kind=='samples':
                rows=json.loads((BASE/q['response']['raw']).read_bytes())['results']
                field='start_year' if q['entity']=='awards' else 'publication_year'
                assert all(2015<=r[field]<=2025 for r in rows)
                assert len({r['id'] for r in rows})==q['unique']==q['retrieved']
    assert len(manifest['queries'])==48
    for domain in {q['domain'] for q in manifest.get('availability',[])}:
        a=[q for q in manifest['availability'] if q['domain']==domain]
        expected=next(q['count'] for q in manifest['queries'] if q['domain']==domain and q['entity']=='works' and q['strategy']=='any')
        assert len(a)==2 and sum(q['count'] for q in a)==expected
    db=duckdb.connect(str(BASE/'clean/landscape.duckdb'),read_only=True)
    checks={}
    for entity in ['awards','works']:
        n=db.execute(f'SELECT count(*) FROM {entity} WHERE NOT is_stub').fetchone()[0]
        member=db.execute('SELECT count(DISTINCT record_id) FROM membership WHERE entity=?',[entity]).fetchone()[0]
        assert n==member
        checks[entity]=n
    assert db.execute('SELECT count(*) FROM award_work e LEFT JOIN awards a ON e.award_id=a.id LEFT JOIN works w ON e.work_id=w.id WHERE a.id IS NULL OR w.id IS NULL').fetchone()[0]==0
    def read(name):
        with (ROOT/'reports/tables'/f'{name}.csv').open(encoding='utf8') as f:return list(csv.DictReader(f))
    equity=read('equity_country')
    for basis in {r['basis'] for r in equity}:
        rows=[r for r in equity if r['basis']==basis]
        assert math.isclose(sum(float(r['fractional_count']) for r in rows),int(rows[0]['denominator']),abs_tol=1e-8)
    topics=read('topic_domain_allocation')
    assert math.isclose(sum(float(r['fractional_count']) for r in topics),checks['awards'],abs_tol=1e-8)
    total=db.execute('SELECT sum(amount_usd) FROM awards WHERE NOT is_stub AND NOT excluded_child').fetchone()[0]
    allocated=sum(Decimal(r['fractional_nominal_usd']) for r in topics if r['fractional_nominal_usd'])
    assert abs(total-allocated)<Decimal('.01')
    queue=read('priority_30_issues')
    assert len(queue)==len({r['openalex_id'] for r in queue})==30
    for table, in db.execute('SHOW TABLES').fetchall():
        count=db.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
        parquet=str(BASE/'clean'/f'{table}.parquet')
        assert db.execute('SELECT count(*) FROM read_parquet(?)',[parquet]).fetchone()[0]==count
    db.close()
    result=dict(status='passed',raw_response_hashes=len(checked),observed=checks,checks=['year bounds','unique sample IDs','48 query definitions','entity membership','award-work reference integrity','fractional country conservation','fractional topic conservation','monetary conservation','30 unique priority IDs','Parquet row counts'])
    save(ROOT/'reports/validation.json',result)
    print(json.dumps(result))

if __name__=='__main__':run()
