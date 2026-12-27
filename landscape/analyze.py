"""Generate auditable tables and reports from the separate live feasibility study."""
from collections import Counter, defaultdict
from decimal import Decimal
import csv
import json
import math
import re
from pathlib import Path
import statistics
from landscape.api import BASE, ROOT, digest, save

OUT=ROOT/'reports'

def write_csv(path,rows,fields=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    fields=fields or (list(rows[0]) if rows else [])
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n'); w.writeheader()
        for row in rows:
            w.writerow({k:json.dumps(v,ensure_ascii=False,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in row.items()})

def allocate(codes,amount=None):
    """Fraction across unique countries, then aggregate income groups; unknown gets its own unit."""
    codes=sorted(set(codes)) or ['Unknown']
    return [(c,1,1/len(codes),None if amount is None else Decimal(str(amount))/len(codes)) for c in codes]

def money(rows):
    eligible=[r for r in rows if not r['excluded_child']]
    known=[r for r in eligible if r['amount_usd'] is not None]
    total=sum((Decimal(str(r['amount_usd'])) for r in known),Decimal(0)) if known else None
    return dict(n=len(rows),excluded_children=len(rows)-len(eligible),known_usd=len(known),missing_usd=len(eligible)-len(known),observed_nominal_usd=total,negative_values=sum(r['amount_usd']<0 for r in known),research_true=sum(r['is_research'] is True for r in rows))

def markdown(rows,columns):
    lines=['| '+' | '.join(columns)+' |','|'+'|'.join('---' for _ in columns)+'|']
    for r in rows:
        lines.append('| '+' | '.join(str(r.get(c,'')) if r.get(c) is not None else 'NA' for c in columns)+' |')
    return '\n'.join(lines)

def run():
    import duckdb
    manifest=json.loads((BASE/'manifest.json').read_text(encoding='utf8'))
    crosswalk=json.loads((BASE/'crosswalk.json').read_text(encoding='utf8'))
    db=duckdb.connect(str(BASE/'clean/landscape.duckdb'),read_only=True)
    def query(sql):
        result=db.execute(sql)
        names=[d[0] for d in result.description]
        return [dict(zip(names,row)) for row in result.fetchall()]
    awards=query('SELECT * FROM awards WHERE NOT is_stub ORDER BY id')
    works=query('SELECT * FROM works WHERE NOT is_stub ORDER BY id')
    tables={}
    counts=[dict(entity=q['entity'],domain=q['domain'],strategy=q['strategy'],population_count=q['count'],utc=q['response']['utc'],query=json.dumps(q['response']['params'],sort_keys=True),raw_sha256=q['response']['sha256']) for q in manifest['queries']]
    tables['population_counts']=counts
    tables['population_funding_availability']=[dict(domain=q['domain'],availability=q['availability'],count=q['count'],raw_sha256=q['response']['sha256'],utc=q['response']['utc']) for q in manifest.get('availability',[])]
    tables['local_cohorts']=[dict(cohort='union_of_keyword_samples',**money(awards))]
    for d in crosswalk['domains']:
        ids={r['record_id'] for r in query(f"SELECT record_id FROM membership WHERE entity='awards' AND domain='{d['id']}'")}
        tables['local_cohorts'].append(dict(cohort=d['id'],**money([r for r in awards if r['id'] in ids])))
    tables['local_cohorts'].append(dict(cohort='research_true_only',**money([r for r in awards if r['is_research'] is True])))
    tables['annual_awards']=query('SELECT start_year, count(*) AS awards, count(amount_usd) FILTER (WHERE NOT excluded_child) AS known_usd, sum(amount_usd) FILTER (WHERE NOT excluded_child) AS observed_nominal_usd FROM awards WHERE NOT is_stub GROUP BY start_year ORDER BY start_year')
    tables['funder_concentration']=query('SELECT a.funder_id,f.name,count(*) AS awards,count(a.amount_usd) FILTER (WHERE NOT excluded_child) AS known_usd,sum(a.amount_usd) FILTER (WHERE NOT excluded_child) AS observed_nominal_usd FROM awards a LEFT JOIN funders f ON a.funder_id=f.id WHERE NOT a.is_stub GROUP BY a.funder_id,f.name ORDER BY awards DESC,a.funder_id')
    identified=[r for r in tables['funder_concentration'] if r['funder_id']]
    denominator=sum(r['awards'] for r in identified)
    tables['concentration_metrics']=[dict(unit='award_count',identified_awards=denominator,unknown_funder_awards=len(awards)-denominator,top_five_count=sum(r['awards'] for r in identified[:5]),top_five_share=sum(r['awards'] for r in identified[:5])/denominator if denominator else None,hhi=sum((r['awards']/denominator)**2 for r in identified) if denominator else None)]
    tables['annual_completeness']=query('SELECT start_year,count(*) AS awards,count(amount_usd) AS with_usd,count(start_date) AS with_start_date,count(end_date) AS with_end_date,count(primary_topic_id) AS with_primary_topic FROM awards WHERE NOT is_stub GROUP BY start_year ORDER BY start_year')
    tables['linkage_summary']=query("SELECT count(*) AS awards, count(*) FILTER(WHERE funded_outputs_count>0) AS with_reported_outputs, sum(funded_outputs_count) AS sum_reported_output_links, (SELECT count(DISTINCT aw.work_id) FROM award_work aw JOIN awards a ON a.id=aw.award_id WHERE NOT a.is_stub) AS distinct_observed_linked_work_ids FROM awards WHERE NOT is_stub")
    tables['work_metadata']=query("SELECT type,count(*) AS works,count(*) FILTER(WHERE id IN (SELECT work_id FROM award_work WHERE evidence='work_reverse')) AS with_award_links FROM works WHERE NOT is_stub GROUP BY type ORDER BY works DESC")
    fields=['amount','currency','amount_usd','amount_usd_basis','funder_id','start_date','end_date','start_year','end_year','primary_topic_id','is_research']
    tables['missingness']=[dict(entity='awards',field=f,denominator=len(awards),missing=sum(r[f] is None for r in awards),absent_from_schema=0) for f in fields]
    raw_awards={}; raw_works={}; sources={}
    for q in manifest['samples']:
        raw=(BASE/q['response']['raw']).read_bytes()
        if digest(raw)!=q['response']['sha256']: raise ValueError('Raw hash mismatch')
        for r in json.loads(raw)['results']:
            (raw_awards if q['entity']=='awards' else raw_works).setdefault(r['id'],r)
            sources.setdefault(r['id'],q['response']['sha256'])
    for f in ['recipient_countries','recipient_organizations','institution_awarded','parent_awards','topics','funded_outputs']:
        tables['missingness'].append(dict(entity='awards',field=f,denominator=len(raw_awards),missing=sum(not r.get(f) for r in raw_awards.values()),absent_from_schema=sum(f not in r for r in raw_awards.values())))
    # Empty hierarchy and outputs arrays are reported as empty, not proven missing/error.
    geo=defaultdict(set)
    for r in query('SELECT * FROM award_geography'):
        geo[(r['award_id'],r['basis'])].add(r['country_code'])
    funder_geo={r['id']:r['country_code'] for r in query('SELECT * FROM funders')}
    for r in awards:
        if funder_geo.get(r['funder_id']): geo[(r['id'],'funder')].add(funder_geo[r['funder_id']])
    income={r['code']:r['income_group'] for r in query('SELECT * FROM countries')}
    equity=[]
    for basis in ['funder','reported_recipient','recipient_institution','investigator_affiliation','investigator_institution','implementation_site']:
        buckets=defaultdict(lambda:dict(full=0,fractional=0.,usd=Decimal(0),known=0))
        for a in awards:
            for cc,full,fraction,usd in allocate(geo[(a['id'],basis)],a['amount_usd'] if not a['excluded_child'] else None):
                b=buckets[cc]; b['full']+=full; b['fractional']+=fraction
                if usd is not None: b['usd']+=usd; b['known']+=1
        for cc,b in sorted(buckets.items()):
            equity.append(dict(unit='award',basis=basis,country=cc,income_group=income.get(cc,'Unknown' if cc=='Unknown' else 'Unclassified'),full_count=b['full'],fractional_count=b['fractional'],fractional_nominal_usd=b['usd'] if b['known'] else None,denominator=len(awards)))
    work_geo=defaultdict(set)
    for r in query('SELECT * FROM work_institution'):
        if r['country_code']: work_geo[r['work_id']].add(r['country_code'])
    buckets=defaultdict(lambda:[0,0.])
    for w in works:
        for cc,full,fraction,_ in allocate(work_geo[w['id']]): buckets[cc][0]+=full; buckets[cc][1]+=fraction
    equity += [dict(unit='work',basis='author_institution',country=cc,income_group=income.get(cc,'Unknown' if cc=='Unknown' else 'Unclassified'),full_count=b[0],fractional_count=b[1],fractional_nominal_usd=None,denominator=len(works)) for cc,b in sorted(buckets.items())]
    tables['equity_country']=equity
    income_rows=[]
    for basis in sorted({r['basis'] for r in equity}):
        for group in sorted({r['income_group'] for r in equity if r['basis']==basis}):
            rows=[r for r in equity if r['basis']==basis and r['income_group']==group]
            income_rows.append(dict(basis=basis,income_group=group,country_full_memberships=sum(r['full_count'] for r in rows),fractional_record_count=sum(r['fractional_count'] for r in rows),denominator=rows[0]['denominator']))
    tables['equity_income']=income_rows
    sensitivity=[]; review=[]
    byid={r['id']:r for r in awards}
    for d in crosswalk['domains']:
        tids={t['id'] for t in d['topics']}
        for entity,rawmap in [('awards',raw_awards),('works',raw_works)]:
            members={r['record_id'] for r in query(f"SELECT record_id FROM membership WHERE entity='{entity}' AND domain='{d['id']}'")}
            strata=defaultdict(list)
            for rid in sorted(members):
                r=rawmap[rid]
                primary=(r.get('primary_topic') or {}).get('id') in tids
                anytopic=bool({t['id'] for t in r.get('topics') or []}&tids)
                strata['primary' if primary else 'secondary_only' if anytopic else 'keyword_only'].append(r)
            for label,rows in sorted(strata.items()):
                stats=money([byid[r['id']] for r in rows]) if entity=='awards' else dict(n=len(rows))
                sensitivity.append(dict(domain=d['id'],entity=entity,stratum=label,local_n=len(rows),known_usd=stats.get('known_usd'),nominal_usd=stats.get('observed_nominal_usd'),recipient_geo_known=sum(bool(geo[(r['id'],'reported_recipient')]) for r in rows) if entity=='awards' else None,denominator=len(members)))
                # Deterministic hash ordering, not first API rows; human review remains separate.
                for r in sorted(rows,key=lambda x:digest(('20261227'+x['id']).encode()))[:3]:
                    review.append(dict(entity=entity,domain=d['id'],stratum=label,id=r['id'],title=r.get('display_name'),source=r.get('landing_page_url') or r.get('doi') or r['id'],stratum_n=len(rows),selected_n=min(3,len(rows)),decision='pending',reviewer='',evidence='',raw_sha256=sources[r['id']]))
    tables['local_definition_sensitivity']=sensitivity
    domain_allocation=defaultdict(lambda:dict(full_count=0,fractional_count=0.,known=0,usd=Decimal(0)))
    for a in awards:
        topic_ids={t['id'] for t in raw_awards[a['id']].get('topics') or []}
        labels=[d['id'] for d in crosswalk['domains'] if topic_ids & {t['id'] for t in d['topics']}]
        for label,full,fraction,usd in allocate(labels,a['amount_usd'] if not a['excluded_child'] else None):
            b=domain_allocation[label]; b['full_count']+=full; b['fractional_count']+=fraction
            if usd is not None: b['usd']+=usd; b['known']+=1
    tables['topic_domain_allocation']=[dict(domain=k,full_count=v['full_count'],fractional_count=v['fractional_count'],fractional_nominal_usd=v['usd'] if v['known'] else None,denominator=len(awards)) for k,v in sorted(domain_allocation.items())]
    tables['classification_review_sample']=review
    groups=[]
    for q in manifest['groups']:
        for b in q.get('buckets',[]):
            groups.append(dict(entity=q['entity'],domain=q['domain'],field=q['field'],key=b['key'],label=b.get('key_display_name'),count=b['count'],population_count=q['count'],groups_complete=q['complete'],multi_valued=q['multi_valued'],raw_sha256=q['response']['sha256']))
    tables['population_groups']=groups
    issues=[]
    def flag(r,category,status,evidence,suggestion):
        issues.append(dict(openalex_id=r['id'],category=category,verification_status=status,evidence=evidence,source_link=r.get('landing_page_url') or r.get('doi') or r['id'],suggested_correction=suggestion,raw_sha256=sources[r['id']],external_verification='not_adjudicated'))
    collisions=defaultdict(list)
    for a in raw_awards.values():
        for f in ['amount','currency','amount_usd','funder','start_date','end_date','primary_topic']:
            if a.get(f) is None or f=='funder' and not (a.get(f) or {}).get('id'):
                flag(a,'missing_'+f,'ordinary_missing_information',dict(field=f,observed=a.get(f)),'Recover from dated funder evidence if applicable; no proposed value yet.')
        if not a.get('recipient_countries') and not a.get('institution_awarded'):
            flag(a,'recipient_unresolved','ordinary_missing_information',dict(reported=a.get('recipient_countries'),institutions=a.get('institution_awarded')),'Check original recipient; do not infer study site.')
        if a.get('amount_usd') is not None and a['amount_usd']<0:
            flag(a,'negative_amount','suspected_issue',dict(amount_usd=a['amount_usd']),'Check cancellation or adjustment; retain signed value until verified.')
        if a.get('start_date') and a.get('end_date') and a['start_date']>a['end_date']:
            flag(a,'reversed_dates','suspected_issue',dict(start=a['start_date'],end=a['end_date']),'Check source chronology and award amendments.')
        if (a.get('funded_outputs_count') or 0)>len(a.get('funded_outputs') or []):
            flag(a,'forward_link_truncation','documented_api_limit',dict(reported=a.get('funded_outputs_count'),retained=len(a.get('funded_outputs') or [])),'Fetch works using awards.id; not itself a metadata error.')
        if a.get('amount_usd') is not None and a.get('amount_usd_basis') is None:
            flag(a,'conversion_basis_missing','suspected_issue',dict(amount_usd=a['amount_usd']),'Check conversion provenance before monetary interpretation.')
        if a.get('funder_award_id'):
            key=((a.get('funder') or {}).get('id'),re.sub(r'\W','',a['funder_award_id']).casefold())
            collisions[key].append(a)
    for key,rows in collisions.items():
        if len(rows)>1:
            for a in rows: flag(a,'funder_number_collision','suspected_issue',dict(key=key,ids=[r['id'] for r in rows]),'Compare reporting units, renewals and hierarchy before merging.')
    for w in raw_works.values():
        if not work_geo[w['id']]: flag(w,'work_geography_unresolved','ordinary_missing_information',dict(authorships=len(w.get('authorships') or [])),'Inspect publication byline and ROR affiliation matching.')
    rank={'suspected_issue':0,'documented_api_limit':1,'ordinary_missing_information':2}
    chosen=[]; seen=set()
    # Round-robin categories with unique IDs, then deterministic hash fill.
    categories=defaultdict(list)
    for i in issues: categories[(rank[i['verification_status']],i['category'])].append(i)
    while len(chosen)<30 and any(categories.values()):
        for key in sorted(categories):
            candidates=categories[key]
            while candidates:
                item=candidates.pop(0)
                if item['openalex_id'] not in seen:
                    chosen.append(item); seen.add(item['openalex_id']); break
            if len(chosen)==30: break
    tables['metadata_issue_register']=issues
    tables['priority_30_issues']=chosen
    for name,rows in tables.items(): write_csv(OUT/'tables'/f'{name}.csv',rows)
    save(OUT/'query_manifest.json',manifest)
    save(OUT/'topic_crosswalk.json',crosswalk)
    # Data-free, exact monetary strings in the public summary.
    summary=dict(observed_awards=len(awards),observed_works=len(works),counts=len(counts),groups=len(manifest['groups']),issues=len(issues),priority_records=len(chosen),raw_bytes=sum(p.stat().st_size for p in (BASE/'raw').glob('*.json')),unique_raw_responses=len(list((BASE/'raw').glob('*.json'))),local_money={k:str(v) if isinstance(v,Decimal) else v for k,v in money(awards).items()})
    save(OUT/'summary.json',summary)
    sampled=manifest['samples']
    seconds=[q['response']['seconds']/max(1,q['retrieved']) for q in sampled]
    bytes_per=[q['response']['bytes']/max(1,q['retrieved']) for q in sampled]
    benchmark=[dict(target_records=n,cursor_calls=math.ceil(n/100),filter_usage_usd=round(math.ceil(n/100)*.0001,4),keyword_usage_usd=round(math.ceil(n/100)*.001,4),estimated_seconds_low=round(n*min(seconds)),estimated_seconds_high=round(n*max(seconds)),raw_mb_low=round(n*min(bytes_per)/1e6,1),raw_mb_high=round(n*max(bytes_per)/1e6,1)) for n in [150000,300000]]
    write_csv(OUT/'tables/scale_estimates.csv',benchmark)
    usage=[json.loads(s) for s in (BASE/'requests.jsonl').read_text().splitlines()]
    successful=[r for r in usage if r.get('event')=='response']
    actual=sum(float(r['headers'].get('x-ratelimit-cost-usd',0)) for r in successful)
    usage_stats=dict(attempts=sum(r['event']=='attempt' for r in usage),successful_responses=len(successful),reserved_usage_usd=manifest['usage_reserved_usd'],reported_cost_usd=actual,responses_with_cost_header=sum('x-ratelimit-cost-usd' in r['headers'] for r in successful),monetary_charges=0,authentication='anonymous')
    save(OUT/'usage.json',usage_stats)
    disclaimer='These are local seeded keyword samples, not a census or a global expenditure estimate. Domains overlap; do not add their totals. No expansion weights or precision claims are applied.'
    (OUT/'PILOT_STUDY.md').write_text(f'''# Six-domain funding feasibility pilot

Executed against live OpenAlex; response timestamps and hashes are in [query_manifest.json](query_manifest.json). Window: award start year and work publication year 2015–2025. The frozen maternal-health study remains separate.

Retrieved **{len(awards)} unique awards** and **{len(works)} unique works** across twelve 100-record seeded query samples. Ran **{len(counts)} population count queries** covering primary topics, any selected topic, keywords, and their intersection. These counts describe the matching index, not all health research. The API sample response count is the sample size; the separate count query supplies the population denominator.

{disclaimer}

## Design and inclusion

Six ICD-10-informed categories are mapped to explicit OpenAlex topic IDs in [topic_crosswalk.json](topic_crosswalk.json). This is a draft research crosswalk, not an official mapping. Cancer topic discovery retrieved only the first 100 of 265 candidates, and label matching cannot establish exhaustive disease coverage. Keywords include prevention and services beyond diagnostic codes. No language exclusion is applied, but English search vocabulary can miss other languages. All research flags are retained, with a true-only sensitivity. Complete extraction takes priority when the count is at most 100; larger queries use sample=100, seed=20261227. Saved IDs and raw responses define reproducibility because a live index can change despite a fixed seed.

## Local findings

{markdown(tables['local_cohorts'],['cohort','n','known_usd','missing_usd','excluded_children','observed_nominal_usd'])}

Award amounts are nominal recorded commitments. Year bins refer to starts, not annual spending. Results are conditional on metadata availability and selection. Observed money can span years outside the start window. See [funding analysis](FUNDING_LANDSCAPE.md), [quality audit](METADATA_QUALITY_AUDIT.md), [sensitivity](SENSITIVITY_ANALYSIS.md) and [scalability](SCALABILITY_AND_LIMITATIONS.md).

## Reproduce

Run `python -m landscape.database` then `python -m landscape.analyze` with the saved raw directory and manifest. The notebook `notebooks/03_landscape.ipynb` checks these artifacts and regenerates figures. Live acquisition commands are in `landscape/README.md`. Synthetic UI fixtures never enter these tables.
''',encoding='utf8')
    (OUT/'FUNDING_LANDSCAPE.md').write_text(f'''# Observed funding landscape

{disclaimer}

The deduplicated union contains {len(awards)} awards. {summary['local_money']['known_usd']} non-child records have USD values, totalling **USD {summary['local_money']['observed_nominal_usd']}**. This is a diagnostic sample total, never worldwide expenditure. Missing amounts stay null. Reported zeros and signed adjustments are preserved. Explicit sub-awards and components are excluded; undocumented hierarchy and duplicate transactions remain possible. Shared titles and grant numbers are investigation candidates, not automatic merges.

Tables: [cohorts](tables/local_cohorts.csv), [start-year cohorts](tables/annual_awards.csv), [funders](tables/funder_concentration.csv), [linkages](tables/linkage_summary.csv), [work types and funding links](tables/work_metadata.csv).

Publication counts cannot be converted into money. The work sample comes from separate publication-year queries; it is not the complete output of the award sample. Shared sampling seeds and overlapping domains do not establish statistical independence. Forward award links are capped at 100 and stored as ID-only work stubs. Reverse links come from sampled full work records. Stub rows are excluded from observed-record counts and monetary analysis. Link evidence is retained separately and distinct pairs must be used for counts. A zero recorded link is not proof of no funded research.

## Equity framework

[Country allocation](tables/equity_country.csv) separates funder, reported recipient, matched recipient institution, investigator affiliation, investigator institution and work-author institution. Implementation location is unknown without independent evidence; no location is inferred from other roles. Each basis retains an Unknown category. Full counting gives one membership to each distinct country; fractional counting divides one record and its known amount among its distinct countries. This is an attribution convention, not observed budget distribution. Country-full memberships can count multiple countries in the same income group; they are not distinct full-count income-group awards.

[Income-group sensitivity](tables/equity_income.csv) uses the existing repository FY2027 classification as a fixed reference. The external World Bank page was consulted, but the complete local mapping has not been independently reconciled in this run. Historical annual classifications and need denominators remain unimplemented. No inequity ranking or claim about local spending is justified by these samples.

No inflation adjustment is applied. OpenAlex's USD conversion basis is retained. A future constant-price analysis needs a declared deflator, base year and commitment-versus-disbursement convention. NIH yearly source amounts are retained separately, never added again to project totals.
''',encoding='utf8')
    (OUT/'METADATA_QUALITY_AUDIT.md').write_text(f'''# Metadata quality observatory

The new raw-record screens produced **{len(issues)} observations** and a **{len(chosen)}-record priority queue**. [Full issue register](../docs/DATA_ACCESS.md#private-review-artifacts) · [Priority records](../docs/DATA_ACCESS.md#private-review-artifacts) · [Field availability](tables/missingness.csv).

Each issue contains an OpenAlex ID, observed evidence, raw response hash, source link, category, verification status and correction procedure. Ordinary missing information, suspected inconsistencies and documented API truncation are separate. **No suspected issue is automatically a verified discrepancy.** A correction value is never invented.

Empty recipient, topic and output lists are availability observations. Empty parent lists do not prove that no parent exists; hierarchy coverage cannot be quantified against a complete ground truth. The omitted-field count distinguishes uncaptured schema from returned empty values. An API result is not an independent source check. The frozen study's 1,137 flags remain a separate historical register.

Three CORDIS control awards were checked against official project pages: [795635](https://cordis.europa.eu/project/id/795635), [731046](https://cordis.europa.eu/project/id/731046) and [642434](https://cordis.europa.eu/project/id/642434). All 15 compared grant-number, original amount, currency and start/end-date fields agree. These are source agreements, not discovered discrepancies. The small accessible control set is not representative; browser-returned source pages may be cached. USD conversions and beneficiary allocation were not independently verified. [Field comparisons](../docs/DATA_ACCESS.md#private-review-artifacts) are regenerated from `landscape/external_evidence.json` using `python -m landscape.external`.

## Investigation protocol

Prioritize date/value inconsistencies and identifier collisions, then sample missingness by provenance and include unflagged controls. Compare the same grant number, recipient, funding period and reporting unit against funder pages, Crossref grant records or Europe PMC acknowledgments. Record retrieval date, exact field values and evidence locator; distinguish funder-source omissions, index transformations, legitimate amendments and snapshot drift. Two reviewers should adjudicate proposed corrections. No issues have been submitted externally. Source-access attempts and any confirmed comparisons are recorded separately in `external_checks.csv` when available.
''',encoding='utf8')
    (OUT/'SENSITIVITY_ANALYSIS.md').write_text(f'''# Definition sensitivity

[Population counts](tables/population_counts.csv) compare four exact query definitions within 2015–2025. Primary selects `primary_topic.id`; any selects `topics.id`; keyword uses the explicit domain search; combined is **any-topic AND keyword**, not a union. Primary-topic and any-topic populations are not confined to the four health-science fields. Counts are separate API observations and may drift between requests.

{markdown([r for r in counts if r['entity']=='awards'],['domain','strategy','population_count'])}

[Local sensitivity](tables/local_definition_sensitivity.csv) compares primary, secondary-topic-only and keyword-only strata **within the keyword samples**, including known money and recipient geography. This does not measure the funding distribution among topic-only records outside the keyword frame. The six samples overlap and their union is not a self-weighting population sample. No significance tests or global extrapolations are reported.

[Classification review sample](../docs/DATA_ACCESS.md#private-review-artifacts) uses deterministic hash selection of up to three records per domain/entity/topic-overlap stratum. It supplies titles, source pointers, stratum sizes and blank human-review fields. Independent classification accuracy evaluation has **not** been completed. Reviewers must examine descriptions, not only titles, and retain ambiguous cases. Weighted precision would require stratum weighting and uncertainty; recall needs an independent reference frame.

An [AI-assisted first-pass screen](../docs/DATA_ACCESS.md#private-review-artifacts) examined one award per observed domain/overlap stratum: 18 records, with 11 provisional research-relevant decisions, four uncertain cases, one research-support conference and two delivery-only or incidental-mention exclusions. This post hoc single-reviewer screen is not a gold standard or a precision estimate. It identifies concrete failure modes: an HIV keyword match whose stated targets are other virus families, and a mental-health topic match funding arts outreach rather than a stated research study. Human adjudication remains pending. Several title-only decisions require source completion.

The provisional crosswalk is particularly restrictive for cancer and mental health. English keywords, broad full-text search and ambiguous terms such as AIDS/depression may overinclude records. Topic assignment itself is model-derived. These limitations are findings about feasibility and scope, not validation of a final health taxonomy.
''',encoding='utf8')
    incomplete=sum(not q.get('complete',False) for q in manifest['groups'])
    benchmark_path=OUT/'normalization_benchmark.json'
    normalization=json.loads(benchmark_path.read_text()) if benchmark_path.exists() else {}
    memory_note=(f"Measured pilot normalization: {normalization['seconds']:.1f} seconds; Python-traced peak {normalization['python_traced_peak_bytes']/1e6:.1f} MB; process peak working set {(normalization.get('process_peak_working_set_bytes') or 0)/1e6:.1f} MB. Linear same-mix Python-memory projections are {normalization['linear_python_memory_mb_150000']:.0f} MB for 150,000 and {normalization['linear_python_memory_mb_300000']:.0f} MB for 300,000 award/work records, plus native-engine and other memory. These projections are not stress-test results." if normalization else 'Normalization memory benchmark unavailable.')
    (OUT/'SCALABILITY_AND_LIMITATIONS.md').write_text(f'''# Scalability, usage and limits

Observed new data: {len(awards)} full awards, {len(works)} full works; {summary['unique_raw_responses']} immutable raw responses occupying {summary['raw_bytes']:,} bytes. {len(manifest['references'])} reference queries cover topic discovery and related registries. Usage log: {usage_stats['attempts']} reserved attempts, {usage_stats['successful_responses']} successful responses; USD {usage_stats['reserved_usage_usd']:.4f} conservative usage reservation. Cost headers were present on {usage_stats['responses_with_cost_header']} responses and totalled USD {actual:.4f} of API usage. **Monetary charges: USD 0**, anonymous free access only. Failed network attempts are conservatively reserved and are not evidence of billed usage.

## Measured-batch projections

{markdown(benchmark,list(benchmark[0]))}

Ranges use minimum/maximum observed bytes and seconds per record across 100-record samples, including pacing and network time. Random-sample latency is not a validated cursor-throughput benchmark. Storage estimates cover raw entity responses only; allow additional space for caches, database, Parquet, joins and temporary spill. DuckDB is configured with a 512 MB engine memory limit; this does not bound Python memory. The normalizer stages full entity objects in a temporary SQLite database and deserializes them individually. Membership and linkage sets still grow with the corpus, and the pipeline **has not been stress-tested at 150,000–300,000 records**. The cursor collector stores page references and IDs rather than full objects in checkpoints, but its seen-ID set also grows.

{memory_note} Full measurements: [normalization_benchmark.json](normalization_benchmark.json).

Official [API pricing](https://help.openalex.org/access/example-costs/) at review: list/filter USD 0.0001/call; search USD 0.001/call; group_by follows the underlying query rate. A free account has a USD 1/day usage allocation; anonymous access has USD 0.10/day shared by network. These are usage-equivalent prices, not automatic monetary charges. No prepaid usage was enabled. Counts, retries, overlapping domains, registry hydration and linkage requests add overhead to projections.

## Aggregate coverage

{len(manifest['groups'])} grouped queries completed; {incomplete} are marked incomplete/conservatively truncated. [Population groups](tables/population_groups.csv) use the any-topic definition, independently of local keyword samples. Unknown buckets are requested explicitly. `groups_count` describes a page, not all categories. Multi-valued memberships may sum above the population. Group counts do not provide total award money. Unsupported fields and failures remain in the manifest. No truncated top-category page is presented as a complete distribution.

The API rejected `group_by=has_awards`. Separate [award-ID availability counts](tables/population_funding_availability.csv) instead use `awards.id:null` and `awards.id:!null`, where successfully validated. These measure recorded grant links, not all forms of funding acknowledgment. A work with no matched award may still identify a funder.

## Access and outstanding work

No API key was available. Cursor continuation past the first page needs a free key, so a full census and 150,000–300,000-record extraction were not performed. Supply a free-only key through `OPENALEX_API_KEY` and confirm no prepaid spending, or provide raw files and manifests. The generic resumable collector supports complete bounded populations; run benchmark and count checks before raising its limits. Prefer complete year/domain partitions where affordable; do not union convenience samples and claim a census.

Remaining scientific work: complete and independently adjudicate the topic crosswalk; review classification samples; verify candidate metadata issues externally; reconcile historical income groups and study sites; reverse-query every sampled award for complete output links; test large-scale ingestion; estimate external registry coverage. This is application evidence of executed feasibility and identified limitations, not a completed global landscape.
''',encoding='utf8')
    db.close()
    print(json.dumps(summary))

if __name__=='__main__': run()
