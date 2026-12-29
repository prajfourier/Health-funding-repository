"""Versioned, offline extension of the frozen pilot; never overwrites pilot outputs."""
from collections import Counter, defaultdict, deque
from decimal import Decimal
from itertools import combinations
import csv
import json
import re
import shutil
import time
import tracemalloc
import zipfile
from pathlib import Path
from landscape.api import ROOT, BASE, digest, save
from landscape.analyze import write_csv, money, allocate

OUT = ROOT / 'reports' / 'v2'
PRIVATE = ROOT / 'output' / 'evidence-v2'


def read_csv(path):
    with Path(path).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def load_samples():
    manifest = json.loads((BASE/'manifest.json').read_text(encoding='utf8'))
    records, membership = {}, defaultdict(set)
    for q in manifest['samples']:
        raw = (BASE/q['response']['raw']).read_bytes()
        if digest(raw) != q['response']['sha256']:
            raise ValueError('Frozen sample hash mismatch')
        if q['entity'] == 'awards':
            for r in json.loads(raw)['results']:
                records.setdefault(r['id'], r)
                membership[q['domain']].add(r['id'])
    return manifest, records, membership


def selected_review(records, membership, crosswalk, per_domain=15):
    selected, used = [], set()
    for d in crosswalk['domains']:
        tids = {t['id'] for t in d['topics']}
        pools = defaultdict(list)
        for rid in sorted(membership[d['id']]):
            if rid in used:
                continue
            r = records[rid]
            primary = (r.get('primary_topic') or {}).get('id') in tids
            any_topic = bool({t['id'] for t in r.get('topics') or []} & tids)
            stratum = 'primary_topic_and_keyword' if primary else 'secondary_topic_and_keyword' if any_topic else 'keyword_only'
            pools[stratum].append(rid)
        queues = {k: deque(sorted(v, key=lambda rid: digest(('review-v2:'+rid).encode()))) for k,v in sorted(pools.items())}
        count = 0
        while count < per_domain and any(queues.values()):
            for stratum, queue in queues.items():
                if not queue or count == per_domain:
                    continue
                rid = queue.popleft(); r = records[rid]; used.add(rid); count += 1
                selected.append(dict(openalex_id=rid,title=r.get('display_name'),description=r.get('description'),
                    source_url=r.get('landing_page_url') or rid,domain=d['id'],classification_strategy=stratum,
                    proposed_classification='candidate_domain_relevance_unadjudicated',activity_type_proposal='not_assessed',
                    available_stratum_n=len(pools[stratum]),human_relevance='',human_activity_type='',human_rationale='',
                    human_reviewer='',human_review_date='',human_evidence_url='',second_reviewer_decision=''))
    return selected


def group_audit(manifest):
    rows = []
    for g in manifest['groups']:
        buckets = g.get('buckets', [])
        total = sum(b['count'] for b in buckets)
        duplicate_keys = len(buckets)-len({b['key'] for b in buckets})
        multi = g['multi_valued']
        rows.append(dict(query=g['name'],population=g['count'],retrieved_categories=len(buckets),
            complete=g['complete'],has_next_cursor=g['has_next_cursor'],duplicate_category_keys=duplicate_keys,
            unknown_count=sum(b['count'] for b in buckets if b['key'] in (None,'unknown','null')),
            unknown_bucket_observed=any(b['key'] in (None,'unknown','null') for b in buckets),
            category_memberships=total,multi_valued=multi,memberships_minus_population=total-g['count'],
            reconciliation='incomplete' if not g['complete'] else 'membership_total_not_distinct_awards' if multi else 'agrees' if total==g['count'] and not duplicate_keys else 'requires_investigation'))
    return rows


def run():
    started=time.perf_counter(); tracemalloc.start()
    manifest, records, membership = load_samples()
    crosswalk=json.loads((BASE/'crosswalk.json').read_text(encoding='utf8'))
    OUT.mkdir(parents=True, exist_ok=True); PRIVATE.mkdir(parents=True, exist_ok=True)
    normalized={rid:dict(amount_usd=r.get('amount_usd'),excluded_child=bool(r.get('parent_awards')),
        is_research=r.get('research_scope',{}).get('is_research') if isinstance(r.get('research_scope'),dict) else None) for rid,r in records.items()}
    cohorts=[]
    for domain, ids in [('unique_sample_union',set(records)), *membership.items()]:
        m=money([normalized[rid] for rid in sorted(ids)])
        eligible=m['n']-m['excluded_children']
        cohorts.append(dict(domain=domain,**m,eligible_denominator=eligible,
            missing_fraction_eligible=m['missing_usd']/eligible if eligible else None))
    write_csv(OUT/'cohorts.csv',cohorts)
    overlaps=[dict(domain_a=a,domain_b=b,shared_unique_awards=len(membership[a]&membership[b]),
        union_unique_awards=len(membership[a]|membership[b])) for a,b in combinations(membership,2)]
    write_csv(OUT/'domain_overlap.csv',overlaps)
    write_csv(OUT/'aggregate_audit.csv',group_audit(manifest))
    strategies=[]
    for entity in ('awards','works'):
        for domain in membership:
            qs={q['strategy']:q for q in manifest['queries'] if q['entity']==entity and q['domain']==domain}
            t,k,i=[qs[s]['count'] for s in ('any','keyword','combined')]
            strategies.append(dict(entity=entity,domain=domain,topic=t,keyword=k,intersection=i,
                union_cross_query_estimate=t+k-i,bounds_valid=0<=i<=min(t,k),
                observation_start=min(q['response']['utc'] for q in qs.values()),
                observation_end=max(q['response']['utc'] for q in qs.values()),status='not_simultaneous_union_census'))
    write_csv(OUT/'retrieval_strategies.csv',strategies)
    review=selected_review(records,membership,crosswalk)
    write_csv(PRIVATE/'classification_review_90.csv',review)
    write_csv(OUT/'review_sampling.csv',[dict(domain=d,stratum=s,n=n) for (d,s),n in sorted(Counter((r['domain'],r['classification_strategy']) for r in review).items())])
    income={code:group for group,codes in re.findall(r"'([^'\n]+ income)': '([A-Z ]+)'",(ROOT/'assets/income.js').read_text()) for code in codes.split()}
    funders=defaultdict(list); years=defaultdict(list); countries=defaultdict(list); incomes=defaultdict(list)
    fraction=defaultdict(lambda:dict(n=0.,eligible=0.,known=0.,usd=Decimal(0)))
    for rid,r in records.items():
        funders[((r.get('funder') or {}).get('id') or 'Unknown',(r.get('funder') or {}).get('display_name') or 'Unknown')].append(normalized[rid])
        years[r.get('start_year') or 'Unknown'].append(normalized[rid])
        codes=sorted({x['country_code'] for x in r.get('institution_awarded') or [] if x.get('country_code')}) or ['Unknown']
        for cc in codes:
            countries[cc].append(normalized[rid])
        # Distinct award per income group differs from summed country memberships.
        for group in {income.get(cc,'Unknown' if cc=='Unknown' else 'Unclassified') for cc in codes}:
            incomes[group].append(normalized[rid])
        for cc,_,weight,usd in allocate(codes,r.get('amount_usd') if not r.get('parent_awards') else None):
            group=income.get(cc,'Unknown' if cc=='Unknown' else 'Unclassified'); b=fraction[group]
            b['n']+=weight
            if not r.get('parent_awards'): b['eligible']+=weight
            if usd is not None: b['usd']+=usd; b['known']+=weight
    write_csv(OUT/'funder_amounts.csv',[dict(funder_id=fid,funder_name=name,**money(rows)) for (fid,name),rows in sorted(funders.items())])
    write_csv(OUT/'annual_amounts.csv',[dict(start_year=year,**money(rows)) for year,rows in sorted(years.items(),key=lambda kv:str(kv[0]))])
    write_csv(OUT/'recipient_country_amounts.csv',[dict(country=cc,**money(rows)) for cc,rows in sorted(countries.items())])
    write_csv(OUT/'recipient_income_amounts.csv',[dict(income_group=g,**money(incomes[g]),fractional_awards=b['n'],
        fractional_eligible=b['eligible'],fractional_known=b['known'],fractional_nominal_usd=b['usd'] if b['known'] else None,
        denominator=len(records),classification='FY2027 fixed; not historical') for g,b in sorted(fraction.items())])
    # Candidate categories are observations, not established errors.
    issues=read_csv(ROOT/'reports/tables/metadata_issue_register.csv')
    candidates=[]; covered=set()
    for issue in issues:
        rid=issue['openalex_id']
        if rid not in records: continue
        r=records[rid]; fid=(r.get('funder') or {}).get('id'); key=(issue['category'],fid)
        if key in covered: continue
        covered.add(key)
        candidates.append(dict(openalex_id=rid,funder=(r.get('funder') or {}).get('display_name'),field=issue['category'],
            original_recorded_value=issue['evidence'],external_source_value='',evidence_url=issue['source_link'],
            date_accessed='',potential_issue=issue['category'],verification_status='candidate_not_externally_verified',
            suggested_correction='',limitations='Missingness is not proof of an indexing error; source comparison pending.'))
    # Include hierarchy and geographic contrasts without asserting contradictions.
    for category,predicate in [('grant_hierarchy',lambda r:bool(r.get('parent_awards'))),
        ('geographic_roles',lambda r:bool(r.get('institution_awarded')) and not r.get('recipient_countries'))]:
        selected_funders=set()
        for rid,r in sorted(records.items()):
            fid=(r.get('funder') or {}).get('id')
            if predicate(r) and fid not in selected_funders:
                selected_funders.add(fid)
                candidates.append(dict(openalex_id=rid,funder=(r.get('funder') or {}).get('display_name'),field=category,
                    original_recorded_value=json.dumps({k:r.get(k) for k in ['parent_awards','recipient_countries','institution_awarded']},ensure_ascii=False),
                    external_source_value='',evidence_url=r.get('landing_page_url') or rid,date_accessed='',potential_issue=category,
                    verification_status='candidate_not_externally_verified',suggested_correction='',limitations='Legitimate hierarchy or distinct geographic roles may explain the observation.'))
                if len(selected_funders)==3: break
    # Exact within-funder identifier collision screen; never manufacture a candidate.
    identifiers=defaultdict(list)
    for rid,r in records.items():
        if r.get('funder_award_id'):
            identifiers[((r.get('funder') or {}).get('id'),r['funder_award_id'])].append(rid)
    collisions=[ids for ids in identifiers.values() if len(ids)>1]
    write_csv(PRIVATE/'candidate_evidence_register.csv',candidates)
    save(OUT/'summary.json',dict(dataset='frozen-pilot-reanalysis-v2',new_awards_acquired=0,
        unique_awards=len(records),sample_memberships=sum(map(len,membership.values())),review_unique_awards=len(review),
        incomplete_groups=sum(not g['complete'] for g in manifest['groups']),issue_observations=len(issues),
        candidate_observations=len(candidates),exact_within_funder_identifier_collisions=len(collisions),
        eligible_awards=cohorts[0]['eligible_denominator'],known_amount_awards=cohorts[0]['known_usd'],
        observed_nominal_usd=str(cohorts[0]['observed_nominal_usd']),human_reviews_completed=0))
    # Minimal OpenAlex-only snapshot sufficient to rebuild existing normalization.
    deposit=PRIVATE/'openalex-pilot-v1'
    deposit.mkdir(exist_ok=True)
    selected={BASE/'manifest.json':Path('data/landscape/manifest.json'),BASE/'crosswalk.json':Path('data/landscape/crosswalk.json')}
    # Derived OpenAlex-only observations; no external checks or human decisions.
    for name in ('metadata_issue_register.csv','priority_30_issues.csv'):
        selected[ROOT/'reports/tables'/name]=Path('reports/tables')/name
    for section in ('queries','samples','references','groups','availability'):
        for q in manifest.get(section,[]):
            for meta in [q['response'],*q.get('additional_pages',[])]:
                src=BASE/meta['raw']
                if digest(src.read_bytes())!=meta['sha256']: raise ValueError('Deposit hash mismatch')
                selected[src]=Path('data/landscape')/meta['raw']
    checksums=[]
    for src,rel in sorted(selected.items(),key=lambda kv:str(kv[1])):
        dest=deposit/rel; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dest)
        checksums.append(dict(path=rel.as_posix(),sha256=digest(dest.read_bytes()),bytes=dest.stat().st_size))
    save(deposit/'CHECKSUMS.json',checksums)
    (deposit/'README.txt').write_text('REVIEW CANDIDATE - NOT PUBLICLY RELEASED\nOpenAlex metadata and derived observations, CC0 source. Frozen acquisition 2026-12-27.\nExtract data/ and reports/ into a matching repository checkout. Run python -m landscape.database then python -m landscape.strengthen.\nIncludes unadjudicated metadata observations and priority queue; these are not verified errors.\nOriginal OpenAlex descriptions may contain names and other record-level details; review before release.\nNo external full text, private review decisions, credentials or API request logs included.\n',encoding='utf8')
    with zipfile.ZipFile(PRIVATE/'openalex-pilot-v1-review.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(deposit.rglob('*')):
            if p.is_file(): z.write(p,p.relative_to(deposit).as_posix())
    peak=tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    save(PRIVATE/'reanalysis_measurements.json',dict(seconds=time.perf_counter()-started,python_traced_peak_bytes=peak,
        deposit_bytes=sum(r['bytes'] for r in checksums),zip_bytes=(PRIVATE/'openalex-pilot-v1-review.zip').stat().st_size,
        live_api_requests=0,monetary_charges_usd=0,measurement_scope='offline reanalysis; not download throughput'))
    print(json.dumps(json.loads((OUT/'summary.json').read_text()),indent=2))


if __name__=='__main__': run()
