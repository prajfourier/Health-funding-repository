"""Blinded review design. Never overwrites reviewer files after initial export."""
import random
import shutil
from collections import defaultdict
from research_v2.common import *
from research_v2.analysis import classify,values,available

LABEL_KEYS=DOMAINS+['other_health','non_health','insufficient_information']
PURPOSES=['research','infrastructure_capacity','implementation_service','mixed','nonresearch','uncertain']
ERRORS=['incidental_mention','multidisciplinary','broad_ambiguous_terminology','negation',
    'insufficient_description','restrictive_crosswalk','potential_topic_assignment','infrastructure_capacity',
    'implementation_service','none_identified','uncertain']

def allocate(pools,n):
    """Balanced allocation capped at each stratum size, decided before random draws."""
    allocation={k:0 for k in sorted(pools)}
    for _ in range(n):
        candidates=[k for k in allocation if allocation[k]<len(pools[k])]
        if not candidates:break
        k=min(candidates,key=lambda k:(allocation[k],k))
        allocation[k]+=1
    return allocation

def run():
    _,crosswalk,awards,members=load()
    original=ROOT/'output/manuscript-review/classification_review_90.csv'
    legacy=read_csv(original)
    fixed={r['openalex_id'] for r in legacy}
    if len(fixed)!=90:raise AssertionError('Original review IDs changed')
    copy=OUT/'private/legacy_review_90_unchanged.csv'
    if not copy.exists():shutil.copyfile(original,copy)
    if sha(copy.read_bytes())!=sha(original.read_bytes()):raise AssertionError('Legacy review copy mismatch')
    pools=defaultdict(list)
    for i in sorted(set(awards)-fixed):
        d=next(d for d in DOMAINS if i in members[d])
        cls=classify(awards[i],d,crosswalk)
        stratum='primary_and_keyword' if cls['primary'] else 'secondary_and_keyword' if cls['any_topic'] else 'keyword_only'
        pools[d+':'+stratum].append(i)
    allocations=allocate(pools,150)
    rng=random.Random(20261231)
    selected=[];design=[]
    for i in sorted(fixed):selected.append((i,'legacy_certainty',90,90,1.0))
    design.append(dict(stratum='legacy_certainty',N=90,n=90,inclusion_probability=1.0,weight=1.0))
    for s,ids in sorted(pools.items()):
        n=allocations[s];N=len(ids)
        for i in rng.sample(sorted(ids),n):selected.append((i,s,N,n,n/N))
        design.append(dict(stratum=s,N=N,n=n,inclusion_probability=n/N,weight=N/n))
    supplement_path=OUT/'new_acquisition/topic_probe/topic_only_candidates.json'
    supplement=[]
    if supplement_path.exists():
        supplement=json.loads(supplement_path.read_text(encoding='utf8'))
        acquisition=json.loads((supplement_path.parent/'execution.json').read_text())
        # Deterministic selected appendix is described only on its own records;
        # do not assign probability weights to the candidate pool.
        N=len(supplement);n=len(supplement)
        if acquisition['status']!='completed_small_frame_membership_check':raise ValueError('Incomplete topic-only evidence')
        for r in supplement:
            if r['id'] in awards:raise ValueError('Supplement must be separate from frozen awards')
            awards[r['id']]=r;selected.append((r['id'],'new_topic_only_20261231',N,n,n/N))
        design.append(dict(stratum='new_topic_only_20261231',N=N,n=n,inclusion_probability=n/N,weight=N/n))
    selected.sort(key=lambda x:sha(('blind-order-v2:'+x[0]).encode()))
    key=[]; blinded=[]; annotations=[]
    for pos,(i,s,N,n,pi) in enumerate(selected,1):
        rid='V2-'+sha(('blind-v2:'+i).encode())[:12]
        key.append(dict(review_id=rid,award_id=i,stratum=s,N=N,n=n,inclusion_probability=pi,weight=1/pi,legacy=i in fixed,
            evaluation_frame='topic_only_appendix_30' if s=='new_topic_only_20261231' else 'frozen_union_580'))
        blinded.append(dict(review_id=rid,title=awards[i].get('display_name') or '',description=awards[i].get('description') or ''))
        annotations.append(dict(review_id=rid,**{d:'' for d in LABEL_KEYS},purpose='',evidence='',uncertainty_reason='',
            error_taxonomy='',reviewer_id='',review_date='',human_independent='',adjudication_status=''))
    write_csv(OUT/'private/review_key.csv',key)
    write_csv(OUT/'tables/review_design.csv',design)
    write_csv(OUT/'private/blinded_awards.csv',blinded)
    dump(OUT/'private/blinded_awards.json',blinded)
    for role in ['reviewer1','reviewer2','adjudication']:
        path=OUT/'private'/f'{role}.csv'
        if path.exists():
            prior=read_csv(path)
            if {r['review_id'] for r in prior}!={r['review_id'] for r in annotations}:
                if any(v for r in prior for k,v in r.items() if k!='review_id'):raise ValueError('Completed review exists: choose a new review version')
                write_csv(path,annotations)
        else:write_csv(path,annotations)
    # Geographic validation deliberately oversamples missing institution countries.
    gp=defaultdict(list)
    frozen_ids=set().union(*members.values())
    for i in sorted(frozen_ids):gp['institution_country_present' if available(values(awards[i])['institution_country']) else 'institution_country_missing'].append(i)
    geo=[];gkey=[]
    for s,ids in sorted(gp.items()):
        n=min(50,len(ids))
        for i in rng.sample(ids,n):
            rid='GEO-'+sha(('geo-v2:'+i).encode())[:12]
            geo.append(dict(review_id=rid,title=awards[i].get('display_name') or '',description=awards[i].get('description') or ''))
            gkey.append(dict(review_id=rid,award_id=i,stratum=s,N=len(ids),n=n,weight=len(ids)/n))
    geo.sort(key=lambda x:sha(x['review_id'].encode()))
    write_csv(OUT/'private/geography_blinded.csv',geo)
    dump(OUT/'private/geography_blinded.json',geo)
    write_csv(OUT/'private/geography_key.csv',gkey)
    dump(OUT/'manifests/review.json',dict(seed=20261231,legacy_preserved=len(fixed),additional=150,total=len(selected),
        frame_n=len(frozen_ids),geography_review_n=len(geo),independent_reviews_completed=0,
        new_topic_only_awards=len(supplement),topic_only_blocker='Complete population retrieval remains unexecuted; supplementary topic-only frame is separately dated.',
        legacy_sha256=sha(original.read_bytes()),design='Conditional fixed legacy certainty stratum plus stratified SRS of the remaining frame'))
    print('Prepared',len(selected),'blinded award records and',len(geo),'geography records.')

if __name__=='__main__':run()
