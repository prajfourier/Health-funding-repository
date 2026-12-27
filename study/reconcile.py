"""Validate the private linkage snapshots and prepare evidence for manual review."""
import json
import re

from analyze import EXPECTED, ROOT, digest
from link import CACHE
from strategies import TOPICS


def supplements(rows):
    locks = json.loads((ROOT/'research/input-lock.json').read_text())
    data, queries = {}, {}
    for name, sha in locks.items():
        path = CACHE/(name+'.json')
        if digest(path) != sha:
            raise ValueError(f'{name} snapshot differs from the pilot. Preserve a separate analysis version.')
        d = json.loads(path.read_text(encoding='utf8'))
        records, pages = d['records'], d['pages']
        if d['source_hash'] != EXPECTED or len(set(r['id'] for r in records)) != len(records):
            raise ValueError('Check snapshot identity or repeated IDs')
        if name in ('works','funders'):
            key = 'id' if name=='works' else 'funder_id'
            expected = {r[key].split('/')[-1] for r in rows if r[key]}
            requested = {i for p in pages for i in p['query']['filter'].split(':')[1].split('|')}
            if requested != expected:
                raise ValueError('Incomplete ID coverage')
        elif len(records)!=1000 or name!='keyword' and any(r['topic'] not in TOPICS for r in records):
            raise ValueError('Revisit topic dictionary or retrieval limit')
        if name=='works':
            for w in records:
                if not re.fullmatch(r'https://openalex.org/W\d+',w['id']) or type(w['oa']) not in (bool,type(None)):
                    raise ValueError('Invalid work ID or OA flag')
        data[name] = d
        # Private cache keeps full batch parameters. Public manifest describes their derivation.
        query = dict(pages[0]['query'])
        query.pop('page')
        if name in ('works','funders'):
            query['filter'] = query['filter'].split(':')[0]+':{sorted distinct short IDs in batches of 100 joined by |}'
        queries[name] = dict(endpoint=pages[0]['endpoint'],params=query,
                             page_numbers=[p['query']['page'] for p in pages],
                             start=pages[0]['utc'],end=pages[-1]['utc'],unique=len(records),
                             reported_by_batch=[p['count'] for p in pages if p['query']['page']==1],
                             sha256=sha)
    return data,queries


def discrepancies(rows, works, edges, dates):
    issues = []
    def add(r,rule,description,verification,evidence):
        issues.append(dict(record_id=r['id'],rule=rule,status='unverified',description=description,
                           source=r.get('source_url') or r['id'],provenance=r.get('provenance'),
                           verification=verification,evidence=dict(**dates,**evidence)))
    by_id = {r['id']:r for r in rows}
    for r in rows:
        if edges[r['id']]!=r['linked_outputs']:
            add(r,'link_count_change','Saved output count differs from current work links',
                'Repeat the awards.id query, compare merged works, update dates and missing reverse links.',
                dict(saved=r['linked_outputs'],observed=edges[r['id']],filter='awards.id:'+r['id'].split('/')[-1]))
    for w in works:
        starts = {i:by_id[i]['year'] for i in w['awards'] if i in by_id}
        if (w['type'] in ('article','review') and w['year'] and starts and
                all(starts.values()) and w['year']<min(starts.values())):
            add(w,'pre_start','Publication year precedes all linked sample starts',
                'Check online-first date, award renewal history, acknowledgments and link attribution.',
                dict(year=w['year'],award_starts=starts))
    return issues
