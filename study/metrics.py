"""Pure descriptive measures. Award, work and authorship denominators stay separate."""
from collections import Counter, defaultdict
from itertools import combinations
import re

from analyze import ROOT


def income_table():
    text = (ROOT/'assets/income.js').read_text(encoding='utf8')
    groups = re.findall(r"'([^'\n]+ income)': '([A-Z ]+)'", text)
    income = {c:g for g,codes in groups for c in codes.split()}
    if len(groups)!=4 or len(income)!=219 or 'World Bank FY2027' not in text:
        raise ValueError('Income classification changed')
    return income


def geography(unit, rows, getter, income):
    counts = Counter()
    for row in rows:
        codes = set(getter(row))
        if not codes:
            label = 'Missing'
        elif len(codes)>1:
            label = 'Multiple countries'
        else:
            label = income.get(next(iter(codes)), 'Unclassified')
        counts[label] += 1
    return [dict(unit=unit, category=k, n=counts[k], denominator=len(rows))
            for k in [*dict.fromkeys(income.values()), 'Multiple countries','Unclassified','Missing']]


def concentration(rows):
    ids = Counter(r['funder_id'] for r in rows if r['funder_id'])
    n = sum(ids.values())
    return dict(awards=len(rows), identified=n, distinct=len(ids),
                largest=max(ids.values(),default=None), top5=sum(v for _,v in ids.most_common(5)),
                hhi=round(sum((v/n)**2 for v in ids.values()),6) if n else None)


def oa_stats(works):
    known = [w for w in works if type(w['oa']) is bool]
    return dict(n=len(works), known=len(known), open=sum(w['oa'] for w in known),
                missing=len(works)-len(known))


def association(papers, by_id):
    groups = defaultdict(list)
    for w in papers:
        flags = {by_id[a]['amount_usd'] is not None for a in w['awards'] if a in by_id}
        if not flags:
            raise ValueError('Unmatched paper')
        key = 'Mixed' if len(flags)>1 else 'All known' if True in flags else 'All missing'
        groups[key].append(w)
    return [dict(amount_group=k, **oa_stats(groups[k]),
                 articles=sum(w['type']=='article' for w in groups[k]),
                 since_2020=sum(w['year'] is not None and w['year']>=2020 for w in groups[k]),
                 unknown_year=sum(w['year'] is None for w in groups[k]))
            for k in ['All known','All missing','Mixed']]


def publications(rows, works, income):
    by_id = {r['id']:r for r in rows}
    edges = Counter()
    papers, multiple, before = [], 0, 0
    for w in works:
        matched = set(w['awards']).intersection(by_id)
        if not matched or w['unresolved'] > w['authorships']:
            raise ValueError('Check work linkage and authorships')
        edges.update(matched)
        multiple += len(matched)>1
        if w['type'] in ('article','review'):
            papers.append(w)
            starts = [by_id[a]['year'] for a in matched]
            if w['year'] and all(starts) and w['year'] < min(starts):
                before += 1
    years = sorted({w['year'] for w in works}, key=lambda y:y or 0)
    annual = [dict(year=y, all_works=sum(w['year']==y for w in works),
                   **oa_stats([w for w in papers if w['year']==y])) for y in years]
    codes = Counter(c for p in papers for c in sorted(set(p['countries'])))
    lm = {c for c,g in income.items() if g!='High income'}
    high = set(income)-lm
    any_lm = [p for p in papers if lm.intersection(p['countries'])]
    any_high = [p for p in papers if high.intersection(p['countries'])]
    no_map = sum(not set(p['countries']).intersection(income) for p in papers)
    summary = dict(works=oa_stats(works), papers=oa_stats(papers), links=sum(edges.values()),
                   linked_awards=len(edges), multi_award_works=multiple, pre_start=before,
                   original_links=sum(r['linked_outputs'] for r in rows),
                   institutions=len({i for w in papers for i in w['institutions']}),
                   countries=len(codes), no_country=sum(not p['countries'] for p in papers),
                   no_income=no_map, any_lmic=len(any_lm), any_high=len(any_high),
                   mixed_income=sum(bool(high.intersection(p['countries'])) for p in any_lm),
                   incomplete_authorships=sum(bool(p['unresolved']) for p in papers),
                   retracted=sum(w['retracted'] is True for w in papers),
                   work_types=dict(Counter(w['type'] for w in works)),
                   oa_status=dict(Counter(w['status'] or 'Unknown' for w in papers)))
    tables = dict(publication_year=annual,
                  author_countries=[dict(country=c,papers=n) for c,n in
                                    sorted(codes.items(),key=lambda x:(-x[1],x[0]))],
                  oa_by_amount=association(papers,by_id))
    return summary, tables, edges, papers


def sensitivity(inputs, rows, income):
    samples, geo, sets = [], [], {'Frozen':{r['id'] for r in rows}}
    for key in ['keyword','topic','intersection']:
        page = inputs[key]['pages'][0]
        sample = inputs[key]['records']
        sets[key] = {r['id'] for r in sample}
        samples.append(dict(strategy=key, reported=page['count'], n=len(sample),
                            research=sum(r['research'] is True for r in sample),
                            unknown_scope=sum(r['research'] is None for r in sample),
                            usd_known=sum(r['amount_known'] for r in sample),
                            funders=len({r['funder_id'] for r in sample if r['funder_id']}),
                            institution_known=sum(bool(r['institution']) for r in sample),
                            recipient_known=sum(bool(r['recipient']) for r in sample)))
        for k in ('institution','recipient'):
            geo.extend(geography(key+' '+k,sample,lambda r:r[k],income))
    overlap = [dict(first=a,second=b,shared=len(sets[a]&sets[b]),union=len(sets[a]|sets[b]))
               for a,b in combinations(sets,2)]
    return dict(searches=samples,overlap=overlap,search_geography=geo)
