"""Offline ingestion of separately acquired complete bounded populations.

No network or credentials. Supply independently authorized downloads and a
manifest with domain, strategy (any_topic/keyword), filter, acquired_utc,
expected_count and pages=[{path,sha256}]. Completeness is checked, not presumed.
"""
import argparse
from research_v2.common import *
from research_v2.analysis import overlap

def ingest(manifest_path):
    path=Path(manifest_path).resolve();m=json.loads(path.read_text())
    if m.get('strategy') not in ['any_topic','keyword'] or m.get('domain') not in DOMAINS:
        raise ValueError('Domain and explicit retrieval strategy required')
    if not m.get('filter') or not m.get('acquired_utc') or not m.get('pages'):raise ValueError('Acquisition provenance required')
    records={};counts=[]
    for j,p in enumerate(m['pages']):
        f=(path.parent/p['path']).resolve()
        if not f.is_relative_to(path.parent):raise ValueError('Page must remain inside supplied acquisition directory')
        raw=f.read_bytes()
        if sha(raw)!=p['sha256']:raise ValueError('Page hash mismatch')
        page=json.loads(raw);counts.append(page['meta']['count'])
        for r in page['results']:
            if r['id'] in records:raise ValueError('Duplicate IDs across pages; completeness unresolved')
            records[r['id']]=r
        if j==len(m['pages'])-1 and page['meta'].get('next_cursor'):
            raise ValueError('Unconsumed cursor: population incomplete')
    if set(counts)!={m['expected_count']} or len(records)!=m['expected_count']:
        raise ValueError('Population count drift or incomplete retrieval')
    return m,records

def compare(a_path,k_path):
    a,ar=ingest(a_path);k,kr=ingest(k_path)
    if a['strategy']!='any_topic' or k['strategy']!='keyword' or a['domain']!=k['domain']:
        raise ValueError('Incompatible frames')
    if a.get('bounds')!=k.get('bounds') or not a.get('bounds'):raise ValueError('Explicit identical year/funder bounds required')
    for i in ar.keys()&kr.keys():
        if {x:v for x,v in ar[i].items() if x!='relevance_score'}!={x:v for x,v in kr[i].items() if x!='relevance_score'}:
            raise ValueError('Shared award changed across retrievals; adjudicate before monetary comparison')
    records={**ar,**kr};eligible={i for i,r in records.items() if not r.get('parent_awards')}
    result=dict(domain=a['domain'],frame='complete_supplied_bounded_population',**overlap(set(ar)&eligible,set(kr)&eligible,records),
        acquisition_a=a['acquired_utc'],acquisition_k=k['acquired_utc'],bounds=json.dumps(a['bounds'],sort_keys=True))
    write_csv(OUT/'tables/new_population_overlap.csv',[result])
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--any-topic',required=True);p.add_argument('--keyword',required=True)
    args=p.parse_args();print(json.dumps(compare(args.any_topic,args.keyword),default=str))
