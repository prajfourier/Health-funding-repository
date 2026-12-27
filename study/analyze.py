"""Rebuild aggregate tables and report from the specified local v1 snapshot."""
import csv
import hashlib
import json
import platform
import statistics
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/maternal_health_1000.json'
OUT = ROOT / 'output/maternal_health'
EXPECTED = '74abda5af7705dc2219e1af977d0d7cd310b17c4401754a77cd00c4709162765'
CORE = ['country', 'scope', 'amount_usd', 'year', 'topic']
PROXIES = {'Matched institution location', 'Multiple institution countries'}
DIRECT = {'Award recipient geography', 'Multiple recipient countries'}
SCOPE = {True: 'Research', False: 'Flag false', None: 'Unknown'}
HRSA = 'hrsa_data_warehouse'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot():
    # Narrative and figure labels are specific to this file. Fail closed on drift.
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('Snapshot differs. Reassess the study and narrative before reuse.')
    data = json.loads(raw, parse_float=Decimal)
    rows = data['records']
    assert data['dataset_type'] == 'openalex_api_pilot' and data['schema_version'] == '1.0'
    assert len(rows) == len({r['id'] for r in rows}) == 1000
    for r in rows:
        assert r['id'] and set(r) == set(rows[0])
        assert (r['country'] is None) == (r['country_basis'] is None)
        assert r['country_basis'] in DIRECT | PROXIES | {None}
        assert type(r['child_award']) is bool and r['scope'] in SCOPE
        assert (r['amount_usd'] is None) == (r['amount_usd_basis'] is None)
        assert all(v != '' for v in r.values())
    return data


def partitions(rows, key):
    groups = defaultdict(list)
    for r in rows:
        label = r[key] if r[key] is not None else 'Missing'
        groups[label].append(r)
    return sorted(groups.items(), key=lambda p: (-len(p[1]), str(p[0])))


def profile(rows):
    n = len(rows)
    result = dict(n=n, research=sum(r['scope'] is True for r in rows),
                  flag_false=sum(r['scope'] is False for r in rows),
                  direct=sum(r['country_basis'] in DIRECT for r in rows),
                  proxy=sum(r['country_basis'] in PROXIES for r in rows),
                  multiple=sum(r['country'] == 'Multiple' for r in rows),
                  zero_links=sum(r['linked_outputs'] == 0 for r in rows),
                  complete_five=sum(all(r[k] is not None for k in CORE) for r in rows))
    for k in CORE:
        missing = sum(r[k] is None for r in rows)
        result[k+'_known'] = n - missing
        result[k+'_missing'] = missing
        result[k+'_missing_pct'] = round(100 * missing / n, 2)
    return result


def money(rows, positive=False):
    parents = [r for r in rows if not r['child_award']]
    known = [r['amount_usd'] for r in parents if r['amount_usd'] is not None]
    values = sorted(v for v in known if not positive or v > 0)
    n = len(values)
    result = dict(n=len(rows), child_excluded=len(rows)-len(parents),
                  unknown_nonchild=len(parents)-len(known), known_nonchild=len(known),
                  zero=known.count(0), negative=sum(v < 0 for v in known), analyzed=n)
    keys = ['min', 'q1', 'median', 'q3', 'max', 'mean', 'sum', 'top10_pct']
    if not n:
        return dict(result, **dict.fromkeys(keys))
    q = statistics.quantiles(values, method='inclusive') if n > 1 else values * 3
    total = sum(values)
    share = 100 * sum(values[-10:]) / total if n >= 10 and total > 0 else None
    stats = [values[0], *q, values[-1], total / n, total, share]
    return dict(result, **{k: round(v, 2) if v is not None else None
                          for k, v in zip(keys, stats)})


def write_table(name, entries):
    entries = list(entries)
    with (OUT / (name+'.csv')).open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(entries[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(entries)


def tables(rows):
    scope = [r for r in rows if r['scope'] is True]
    other = [r for r in rows if r['provenance'] != HRSA]
    groups = {'All': rows, 'Research': scope,
              'Flag false': [r for r in rows if r['scope'] is False],
              'Unknown': [r for r in rows if r['scope'] is None],
              'Outside HRSA feed': other}
    write_table('cohorts', (dict(cohort=k, **profile(g)) for k, g in groups.items()))
    write_table('amounts', (dict(cohort=k, rule=rule, **money(g, positive))
                            for k, g in groups.items()
                            for rule, positive in [('signed', False), ('positive only', True)]))
    for key in ['funder', 'provenance', 'year', 'topic', 'country', 'country_basis',
                'amount_usd_basis', 'domain', 'field']:
        # Generic group column avoids collisions with the summary fields.
        write_table('by_'+key, (dict(group=k, **profile(g)) for k, g in partitions(rows, key)))
    fields, patterns = [], []
    for name, group in groups.items():
        for key in sorted(rows[0]):
            n = len(group)
            m = sum(r[key] is None for r in group)
            fields.append(dict(cohort=name, field=key, n=n, known=n-m, missing=m,
                               missing_pct=round(100*m/n, 2)))
        counts = Counter(' + '.join(k for k in CORE if r[k] is None) or 'Complete'
                         for r in group)
        patterns.extend(dict(cohort=name, missing_fields=k, count=v, n=len(group))
                        for k, v in counts.most_common())
    write_table('completeness', fields)
    write_table('patterns', patterns)
    return groups


def main():
    from figures import render
    from report import report
    import matplotlib
    import numpy

    data = snapshot()
    OUT.mkdir(exist_ok=True, parents=True)
    groups = tables(data['records'])
    render(OUT, groups)
    report(OUT, groups, data)
    manifest = dict(source=SOURCE.name, sha256=EXPECTED, query=data['query'],
                    snapshot_utc=data['generated_at'], source_schema=data['schema_version'],
                    raw_retrieved=data['raw_records_retrieved'], unique=len(data['records']),
                    python=platform.python_version(), matplotlib=matplotlib.__version__,
                    numpy=numpy.__version__,
                    scripts={p.name: digest(p) for p in sorted(Path(__file__).parent.glob('*.py'))},
                    outputs={p.name: digest(p) for p in sorted(OUT.iterdir())
                             if p.suffix in {'.html', '.png', '.csv'}})
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    print('Rebuilt', len(manifest['outputs']), 'aggregate artifacts in', OUT)


if __name__ == '__main__':
    main()
