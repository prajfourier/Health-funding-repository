"""Frozen-frame classification, monetary, missingness and robustness analyses."""
from collections import defaultdict, Counter
from itertools import combinations
import json
import re
import statistics
from research_v2.common import *

KEYWORDS = {
 'maternal_newborn':r'\b(maternal|neonatal|newborn)\b',
 'hiv':r'\b(HIV|AIDS)\b', 'tuberculosis':r'\btuberculosis\b',
 'malaria':r'\bmalaria\b', 'cancer':r'\b(cancer|neoplasm|oncology)\b',
 'mental_health':r'\b(mental\s+health|psychiatric|depression)\b'}

def classify(r, domain, crosswalk):
    d=next(x for x in crosswalk['domains'] if x['id']==domain)
    ids={t['id'] for t in d['topics']}
    return dict(primary=(r.get('primary_topic') or {}).get('id') in ids,
        any_topic=bool({t['id'] for t in r.get('topics') or []}&ids),
        local_keyword=bool(re.search(KEYWORDS[domain],text_of(r),re.I)))

def overlap(a,k,awards):
    if not (a|k)<=awards.keys():raise ValueError('Missing membership records')
    subsets={'intersection':a&k,'topic_only':a-k,'keyword_only':k-a,'union':a|k}
    st={name:money(awards[i] for i in sorted(ids)) for name,ids in subsets.items()}
    vals=[awards[i]['amount_usd'] for i in a|k if awards[i].get('amount_usd') is not None]
    if any(v<0 for v in vals):raise ValueError('Negative weights invalidate monetary Jaccard')
    num=st['intersection']['observed_usd']
    den=st['union']['observed_usd']
    # An empty known intersection has zero weight if the union has positive known weight.
    # An all-unknown union, or an all-zero union, has undefined monetary Jaccard.
    jmoney=(num or Decimal(0))/den if den else None
    return dict(count_jaccard=ratio(len(a&k),len(a|k)),monetary_jaccard=jmoney,
                **{f'{group}_{field}':v for group,s in st.items() for field,v in s.items()})

def values(r):
    return dict(amount_usd=r.get('amount_usd'),recipient_country=r.get('recipient_countries'),
        institution_country=[i.get('country_code') for i in r.get('institution_awarded') or [] if i.get('country_code')],
        recipient_institution=r.get('institution_awarded'),description=r.get('description'),
        research_classification=(r.get('research_scope') or {}).get('is_research'),
        primary_topic=r.get('primary_topic'),start_date=r.get('start_date'),end_date=r.get('end_date'))

def available(v):return v is not None and v!='' and v!=[] and v!={}

def run():
    manifest,crosswalk,awards,members=load()
    rows=list(awards.values())
    baseline={i for i,r in awards.items() if not r.get('parent_awards')}
    membership=[]; overlaps=[]; agreement=[]; stratified=[]; sens=[]
    labels={i:{d:classify(r,d,crosswalk) for d in DOMAINS} for i,r in awards.items()}
    for d in DOMAINS:
        for i in sorted(awards):
            membership.append(dict(award_id=i,domain=d,in_original_keyword_sample=i in members[d],
                **labels[i][d],eligible_nonchild=i in baseline))
        for rule,eligible in [('all_records',set(awards)),('exclude_children',baseline)]:
            frame=members[d]&eligible
            a={i for i in frame if labels[i][d]['any_topic']}
            overlaps.append(dict(domain=d,frame='original_domain_keyword_sample',rule=rule,
                topic_only_observability='structurally_unobserved',**overlap(a,frame,awards)))
            # Distinct analysis of classifiers, both observed on the complete local union.
            a={i for i in eligible if labels[i][d]['any_topic']}
            k={i for i in eligible if labels[i][d]['local_keyword']}
            overlaps.append(dict(domain=d,frame='580_award_union_local_classifiers',rule=rule,
                topic_only_observability='observed_local_text_classifier_only',**overlap(a,k,awards)))
        for x,y in combinations(['primary','any_topic','local_keyword'],2):
            a={i for i in awards if labels[i][d][x]};b={i for i in awards if labels[i][d][y]}
            agreement.append(dict(domain=d,method_a=x,method_b=y,frame_n=len(awards),
                both_positive_n=len(a&b),a_only_n=len(a-b),b_only_n=len(b-a),both_negative_n=len(set(awards)-(a|b)),
                jaccard=ratio(len(a&b),len(a|b)),raw_agreement=1-len(a^b)/len(awards),
                interpretation='descriptive_method_agreement_not_accuracy'))
    groups={('overall','unique_awards'):rows}
    for d in DOMAINS:groups['domain',d]=[awards[i] for i in sorted(members[d])]
    for r in rows:
        scope=(r.get('research_scope') or {}).get('is_research')
        for dim,key in [('funder',(r.get('funder') or {}).get('display_name') or 'Unknown'),
            ('start_year',str(r.get('start_year') or 'Unknown')),
            ('provenance',json.dumps(r.get('provenance'),sort_keys=True)),
            ('research_flag','true' if scope is True else 'false' if scope is False else 'unknown'),
            ('hierarchy','recorded_child' if r.get('parent_awards') else 'no_recorded_parent'),
            ('description_available',str(available(r.get('description'))).lower())]:
            groups.setdefault((dim,key),[]).append(r)
    for (dim,key),rs in groups.items():
        for field in values(rs[0]):
            n=sum(not available(values(r)[field]) for r in rs)
            stratified.append(dict(dimension=dim,group=key,field=field,n=len(rs),missing_n=n,available_n=len(rs)-n,missing_fraction=n/len(rs)))
    for d,ids in [('unique_awards',set(awards))]+list(members.items()):
        base=ids&baseline
        known=sorted([i for i in base if awards[i].get('amount_usd') is not None],key=lambda i:(-awards[i]['amount_usd'],i))
        import math
        cut=max(1,math.ceil(len(known)*.01))
        research={i for i in base if (awards[i].get('research_scope') or {}).get('is_research') is True}
        unknown={i for i in base if (awards[i].get('research_scope') or {}).get('is_research') is None}
        rules={'baseline_exclude_children':base,'retain_children':ids,'research_true':research,
            'research_true_or_unknown':research|unknown,'exclude_largest_known':base-set(known[:1]),
            'exclude_top_1pct_known':base-set(known[:cut]),
            'exclude_start_2020_2021':{i for i in base if awards[i].get('start_year') not in [2020,2021]}}
        if d in DOMAINS:
            rules.update({f'{m}_positive':{i for i in base if labels[i][d][m]} for m in ['primary','any_topic','local_keyword']})
        total=money(awards[i] for i in base)['observed_usd']
        for rule,selected in rules.items():
            st=money(awards[i] for i in selected)
            sens.append(dict(domain=d,rule=rule,**st,baseline_observed_usd=total,
                difference_usd=st['observed_usd']-total if st['observed_usd'] is not None else None,
                relative_change=ratio(st['observed_usd']-total,total) if st['observed_usd'] is not None else None))
    # Full/fractional attribution by sampled domain membership, not assumed scientific relevance.
    allocation=[]
    for d in DOMAINS:
        full=money(awards[i] for i in members[d]&baseline)
        fractional=sum((Decimal(str(awards[i]['amount_usd']))/sum(i in members[x] for x in DOMAINS)
            for i in members[d]&baseline if awards[i].get('amount_usd') is not None),Decimal(0))
        allocation.append(dict(domain=d,eligible_n=full['n'],known_n=full['known_n'],full_usd=full['observed_usd'],fractional_usd=fractional,
            interpretation='equal_split_over_observed_sample_memberships_not_true_disease_allocation'))
    write_csv(OUT/'private/classification_memberships.csv',membership)
    dump(OUT/'private/awards_frozen.json',rows)
    write_csv(OUT/'tables/monetary_overlap.csv',overlaps)
    write_csv(OUT/'tables/classifier_agreement.csv',agreement)
    write_csv(OUT/'tables/missingness_strata.csv',stratified)
    write_csv(OUT/'tables/robustness.csv',sens)
    write_csv(OUT/'tables/domain_allocation.csv',allocation)
    dump(OUT/'config/keywords.json',KEYWORDS)
    # Replay existing source observations without altering original files or dates.
    ledger=read_csv(ROOT/'output/evidence-v2/source_evidence_register.csv')
    for r in ledger:
        if json.loads(r['original_recorded_value'])!=awards[r['openalex_id']].get(r['field']):
            raise AssertionError('External ledger mismatch')
    nih=json.loads((ROOT/'output/evidence-v2/nih-source-private.json').read_text())
    checked=0
    for n in nih['results']:
        source=[r for r in ledger if r['evidence_url'].endswith('/'+str(n['appl_id']))]
        for r in source:
            expected={'amount':str(n['award_amount']),'start_date':n['project_start_date'][:10],
                'end_date':n['project_end_date'][:10],'funder_award_id':n['project_num']+'; subproject '+n['subproject_id']}[r['field']]
            if r['external_source_value']!=expected:raise AssertionError('NIH replay mismatch')
            checked+=1
    write_csv(OUT/'private/external_validation_ledger.csv',ledger)
    write_csv(OUT/'tables/external_replay_status.csv',[dict(status=k,n=v) for k,v in sorted(Counter(r['verification_status'] for r in ledger).items())])
    dump(OUT/'manifests/external_replay.json',dict(original_fields=len(ledger),nih_fields=checked,
        access_dates=sorted({r['date_accessed'] for r in ledger}),live_refresh=False,
        ledger_sha256=sha((ROOT/'output/evidence-v2/source_evidence_register.csv').read_bytes()),
        nih_sha256=sha((ROOT/'output/evidence-v2/nih-source-private.json').read_bytes())))
    dump(OUT/'manifests/analysis.json',dict(utc=now(),unique_awards=len(awards),new_awards=0,
        frames=['original_domain_keyword_sample','580_award_union_local_classifiers'],api_calls=0,
        llm_predictions=0,human_annotations=0,baseline=money(awards[i] for i in baseline)))
    print('Frozen-frame analysis completed.')

if __name__=='__main__':run()
