"""Replay and analyze separately dated anonymous topic/keyword membership evidence."""
import json
from research_v2.common import *
from research_v2.analysis import overlap,classify

def run():
    base=OUT/'new_acquisition/topic_probe';m=json.loads((base/'execution.json').read_text())
    if m['status']!='completed_small_frame_membership_check':raise ValueError('No complete membership-check evidence')
    records={};positive=set();cost=Decimal(0)
    for j,q in enumerate(m['requests']):
        raw=(base/q['path']).read_bytes()
        if sha(raw)!=q['sha256']:raise ValueError('New-acquisition hash mismatch')
        page=json.loads(raw)
        if j==0:records={r['id']:r for r in page['results']}
        else:
            got={r['id'] for r in page['results']}
            if len(got)!=page['meta']['count']:raise ValueError('Incomplete sampled keyword membership')
            positive|=got
        for k,v in q['rate_headers'].items():
            if k.lower()=='x-ratelimit-cost-usd':cost+=Decimal(v)
    _,crosswalk,frozen,_=load()
    if not positive<=records.keys():raise ValueError('Membership outside sampled frame')
    if not all(classify(r,'maternal_newborn',crosswalk)['any_topic'] for r in records.values()):raise ValueError('Topic crosswalk drift')
    selected=json.loads((base/'topic_only_candidates.json').read_text(encoding='utf8'))
    if len(selected)!=30 or any(r['id'] in positive or r['id'] in frozen for r in selected):raise ValueError('Topic-only supplement selection invalid')
    rows=[]
    for rule,eligible in [('all_records',set(records)),('exclude_children',{i for i,r in records.items() if not r.get('parent_awards')})]:
        rows.append(dict(domain='maternal_newborn',frame='separate_20261231_any_topic_sample',rule=rule,
            topic_only_observability='verified_by_complete_keyword_query_within_sampled_ID_batches',**overlap(eligible,positive&eligible,records)))
    write_csv(OUT/'tables/topic_sample_overlap.csv',rows)
    write_csv(OUT/'tables/topic_supplement_counts.csv',[dict(metric=k,n=v) for k,v in dict(sample_n=len(records),keyword_positive_n=len(positive),
        topic_only_n=len(set(records)-positive),selected_for_review=len(selected),requests=len(m['requests']),metered_free_allowance_usd=cost,paid_charges_usd=0).items()])
    dump(OUT/'manifests/topic_supplement.json',dict(utc=now(),sample_n=len(records),verified_keyword_matches=len(positive),
        topic_only_n=len(set(records)-positive),selected_n=len(selected),requests=len(m['requests']),
        metered_free_allowance_usd=str(cost),paid_charges_usd=0,authentication='anonymous_no_credentials',
        temporal_scope='2026-12-31; separate from 2026-12-27 frozen analysis',
        selection='30 deterministic hash-ordered unique topic-only candidates; descriptive validation appendix only',
        complete_population=False,status='passed',query_manifest='new_acquisition/topic_probe/execution.json'))
    print('Verified separate topic sample:',len(records),'awards;',len(set(records)-positive),'topic-only;',len(selected),'review candidates; free metering USD',cost)

if __name__=='__main__':run()
