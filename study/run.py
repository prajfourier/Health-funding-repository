"""Run the frozen pilot offline. Release only aggregate results."""
from collections import Counter
import csv
from decimal import Decimal
import json
import platform

from analyze import ROOT, EXPECTED, snapshot, money, profile, partitions
from audit import screen
from link import save, stamp
from metrics import association, concentration, geography, income_table, publications, sensitivity
from reconcile import supplements, discrepancies

RESULTS = ROOT/'research/results'
PRIVATE = ROOT/'output/review'


def write_table(path, records):
    with path.open('w', encoding='utf8', newline='') as file:
        writer = csv.DictWriter(file,fieldnames=list(records[0]),lineterminator='\n')
        writer.writeheader()
        for row in records:
            writer.writerow({k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v
                             for k,v in row.items()})


def influence(rows, papers):
    by_id = {r['id']:r for r in rows}
    linked = {a for w in papers for a in w['awards'] if a in by_id}
    def gap(sample):
        a,b,_ = association(sample,by_id)
        if a['known'] and b['known']:
            return 100*(b['open']/b['known']-a['open']/a['known'])
    changes = [gap([w for w in papers if award not in w['awards']]) for award in sorted(linked)]
    valid = [v for v in changes if v is not None]
    return dict(gap_pp=gap(papers),linked_awards=len(linked),valid=len(valid),
                minimum=min(valid,default=None),maximum=max(valid,default=None))


def run():
    source = snapshot()
    rows = source['records']
    data, queries = supplements(rows)
    income = income_table()
    works, funders = (data[k]['records'] for k in ['works','funders'])
    summary,tables,edges,papers = publications(rows,works,income)
    summary['oa_sensitivity'] = influence(rows,papers)
    tables.update(sensitivity(data,rows,income))
    summary['source_date'] = source['generated_at']
    summary['work_date'] = queries['works']['end']
    dates = dict(awards_utc=source['generated_at'],works_utc=summary['work_date'])
    issues = screen(rows,works,funders) + discrepancies(rows,works,edges,dates)
    rules = Counter(i['rule'] for i in issues)
    summary['audit'] = dict(flags=len(issues), distinct=len({i['record_id'] for i in issues}),
                            candidate_groups=len({tuple(i['evidence']['key']) for i in issues
                                                  if i['rule']=='candidate_duplicate'}))
    tables['audit_counts'] = [dict(rule=k,flags=v) for k,v in rules.most_common()]
    research = [r for r in rows if r['scope'] is True]
    cohorts = {'All':rows,'Research':research,'Other feeds':[r for r in rows if r['provenance']!='hrsa_data_warehouse']}
    tables['coverage'] = [dict(cohort=k,**profile(g)) for k,g in cohorts.items()]
    tables['concentration'] = [dict(cohort=k,**concentration(g)) for k,g in cohorts.items()]
    tables['values'] = [dict(cohort=k,**{a:float(b) if isinstance(b,Decimal) else b
                         for a,b in money(g).items()}) for k,g in cohorts.items()]
    tables['provenance'] = [dict(feed=k,**profile(g)) for k,g in partitions(rows,'provenance')]
    tables['funder_names'] = [dict(name=k,**profile(g)) for k,g in partitions(rows,'funder')]
    tables['completeness'] = [dict(field=k,known=sum(r[k] is not None for r in rows),
                                  missing=sum(r[k] is None for r in rows)) for k in sorted(rows[0])]
    locations = {f['id']:f['country_code'] for f in funders}
    tables['income'] = geography('Award by funder',rows,
        lambda r:[locations[r['funder_id']]] if locations.get(r['funder_id']) else [],income)
    tables['income'] += geography('Paper by author affiliation',papers,lambda w:w['countries'],income)
    tables['income'] += geography('Funder registry',funders,
                                    lambda f:[f['country_code']] if f['country_code'] else [],income)
    tables['links_by_amount'] = []
    for name,g in list(cohorts.items())[:2]:
        for known in [True,False]:
            subset = [r for r in g if (r['amount_usd'] is not None)==known]
            tables['links_by_amount'].append(dict(cohort=name,usd_known=known,n=len(subset),
                                                   linked=sum(edges[r['id']]>0 for r in subset)))
    if sum(x['n'] for x in tables['publication_year'])!=len(papers) or sum(x['n'] for x in tables['oa_by_amount'])!=len(papers):
        raise ValueError('Paper totals disagree')
    manifest = dict(version='1.0.0', original=dict(endpoint=source['source'],utc=source['generated_at'],
                    sha256=EXPECTED,query=source['query'],returned=source['raw_records_retrieved'],
                    pagination='Original page log unavailable'),supplements=queries,
                    classification='World Bank FY2027', topic_version='maternal-primary-v1')
    RESULTS.mkdir(parents=True,exist_ok=True)
    PRIVATE.mkdir(parents=True,exist_ok=True)
    save(PRIVATE/'run.json',dict(executed_utc=stamp(),python=platform.python_version(),manifest=manifest))
    save(PRIVATE/'issues.json',issues)
    write_table(PRIVATE/'issues.csv',issues)
    save(RESULTS/'manifest.json',manifest)
    for name, records in tables.items():
        write_table(RESULTS/(name+'.csv'),records)
    save(RESULTS/'pilot.json',dict(summary=summary,tables=tables))
    print(len(rows),'awards,',len(works),'works,',len(papers),'papers,',len(issues),'review flags')


if __name__=='__main__':
    run()
