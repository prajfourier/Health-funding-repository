"""Integrity checks and V1 replay, redirected entirely into Version 2."""
import json
from collections import Counter
from pathlib import Path
from research_v2.common import *

def preserve():
    lock=OUT/'manifests/v1_preservation.json'
    if lock.exists():
        return json.loads(lock.read_text())
    files={}
    for top in ['data','research','study','landscape','reports','manuscript','notebooks','scripts','tests','output/evidence-v2','output/manuscript-review']:
        for p in (ROOT/top).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc':
                files[p.relative_to(ROOT).as_posix()]=sha(p.read_bytes())
    dump(lock, files)
    return files

def check_preserved():
    before=json.loads((OUT/'manifests/v1_preservation.json').read_text())
    changed=[p for p,h in before.items() if not (ROOT/p).exists() or sha((ROOT/p).read_bytes())!=h]
    if changed:
        raise AssertionError('V1 files changed: '+str(changed))
    return len(before)

def run():
    preserve()
    checks=json.loads((SNAPSHOT/'CHECKSUMS.json').read_text())
    for c in checks:
        p=SNAPSHOT/c['path']
        if not p.exists() or sha(p.read_bytes())!=c['sha256'] or p.stat().st_size!=c['bytes']:
            raise ValueError('Snapshot integrity failed: '+str(p))
    manifest,crosswalk,awards,members=load()
    references=[]
    for section in ['queries','samples','references','groups','availability']:
        for q in manifest.get(section,[]):
            for meta in [q['response'],*q.get('additional_pages',[])]:
                p=BASE/meta['raw']
                if sha(p.read_bytes()) != meta['sha256']:
                    raise ValueError('Acquisition hash mismatch: '+str(p))
                references.append(dict(section=section,query=q['name'],path=p.relative_to(ROOT).as_posix(),sha256=meta['sha256'],acquired_utc=meta['utc']))
    write_csv(OUT/'manifests/input_lineage.csv',references)
    # Existing code is replayed with all output globals redirected, never patched on disk.
    import landscape.strengthen as strengthen
    import manuscript.analysis as v1
    strengthen.BASE=BASE
    v1.BASE=BASE
    v1.OUT=OUT/'reproduction'
    v1.TABLES=v1.OUT/'tables'
    v1.PRIVATE=OUT/'private/v1_replay'
    v1.run()
    comparisons=[]
    for p in sorted((ROOT/'manuscript/tables').glob('*.csv')):
        other=v1.TABLES/p.name
        if p.name=='input_lineage.csv':
            a=read_csv(p); b=read_csv(other)
            for rows in [a,b]:
                for r in rows:r.pop('raw_path',None)
            same=a==b
        else:
            same=read_csv(p)==read_csv(other)
        comparisons.append(dict(table=p.name,equal=same,comparison='parsed_cells_except_input_path' if p.name=='input_lineage.csv' else 'parsed_cells'))
    write_csv(OUT/'tables/v1_reproduction.csv',comparisons)
    if not all(r['equal'] for r in comparisons):
        raise AssertionError('V1 replay differences require review')
    # Independent principal-result reconstruction without V1 summary functions.
    eligible=[r for r in awards.values() if not r.get('parent_awards')]
    principal=dict(memberships=sum(map(len,members.values())),unique_awards=len(awards),
        excluded_children=len(awards)-len(eligible),**money(eligible))
    expected={'memberships':600,'unique_awards':580,'excluded_children':49,'n':531,'known_n':484,'missing_n':47,'observed_usd':Decimal('507639041.95')}
    for k,v in expected.items():
        if principal[k]!=v:raise AssertionError((k,principal[k],v))
    # Count-query response records are a convenience appendix, not new population retrieval.
    cached={}; query_members=[]
    for q in manifest['queries']:
        if q['entity']=='awards':
            for r in json.loads((BASE/q['response']['raw']).read_bytes()).get('results',[]):
                cached.setdefault(r['id'],r)
                query_members.append(dict(id=r['id'],domain=q['domain'],strategy=q['strategy']))
    dump(OUT/'private/cached_query_awards.json',list(cached.values()))
    write_csv(OUT/'private/cached_query_memberships.csv',query_members)
    result=dict(utc=now(),snapshot_checksum_files=len(checks),manifest_references=len(references),
        unique_referenced_payloads=len({r['sha256'] for r in references}),reproduced_tables=len(comparisons),
        principal=principal,additional_cached_query_awards=len(set(cached)-set(awards)),
        preserved_files=check_preserved(),research_api_calls=0,llm_calls=0)
    dump(OUT/'manifests/audit.json',result)
    print(json.dumps(result,default=str,indent=2))

if __name__=='__main__':run()
