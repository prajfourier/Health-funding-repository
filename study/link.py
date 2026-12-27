"""Optional network step. Materialize minimal work and funder evidence for the pilot."""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from analyze import ROOT, EXPECTED, snapshot

CACHE = ROOT / 'data' / 'linkage'
API = 'https://api.openalex.org/'
FIELDS = {'works': 'id,publication_year,type,open_access,authorships,awards,is_retracted',
          'funders': 'id,display_name,country_code',
          'awards': 'id,primary_topic,start_year,amount_usd,recipient_countries,institution_awarded,research_scope,funder'}


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, sort_keys=True, allow_nan=False), encoding='utf8')
    tmp.replace(path)


def get(entity, params):
    key = os.environ.get('OPENALEX_API_KEY')
    url = API + entity + '?' + urllib.parse.urlencode(params)
    request = urllib.request.Request(url)
    if key:
        request.add_unredirected_header('Authorization','Bearer '+key)
    for attempt in range(4):
        try:
            time.sleep(.35)
            with urllib.request.urlopen(request, timeout=55) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise RuntimeError(f'{entity} HTTP {e.code}. Check the filter or account budget.') from None
        except (TimeoutError, urllib.error.URLError):
            if attempt == 3:
                raise RuntimeError('OpenAlex connection failed') from None
        time.sleep(2 ** attempt)


def compact(entity, row):
    if entity == 'funders':
        return {k:row.get(k) for k in ('id','display_name','country_code')}
    if entity == 'awards':
        t = row.get('primary_topic') or {}
        countries = lambda key: sorted({x['country_code'] for x in row.get(key) or [] if x.get('country_code')})
        return dict(id=row['id'], topic=t.get('display_name'), topic_id=t.get('id'),
                    year=row.get('start_year'), amount_known=row.get('amount_usd') is not None,
                    research=(row.get('research_scope') or {}).get('is_research'),
                    recipient=countries('recipient_countries'), institution=countries('institution_awarded'),
                    funder_id=(row.get('funder') or {}).get('id'))
    auth = row.get('authorships') or []
    institutions = [i for a in auth for i in a.get('institutions') or []]
    oa = row.get('open_access') or {}
    return dict(id=row['id'], year=row.get('publication_year'), type=row.get('type'),
                oa=oa.get('is_oa'), status=oa.get('oa_status'), retracted=row.get('is_retracted'),
                awards=sorted({a['id'] for a in row.get('awards') or [] if a.get('id')}),
                authorships=len(auth), unresolved=sum(not a.get('institutions') for a in auth),
                institutions=sorted({i['id'] for i in institutions if i.get('id')}),
                countries=sorted({i['country_code'] for i in institutions if i.get('country_code')}))


def query(entity, filters, cap=10000):
    rows, pages = [], []
    for page in range(1,101):
        params = dict(**filters, select=FIELDS[entity], per_page=100, page=page)
        sig = hashlib.sha256(json.dumps([entity, params,'v1'],sort_keys=True).encode()).hexdigest()
        path = CACHE / 'pages' / (sig+'.json')
        if not path.exists():
            payload = get(entity, params)
            save(path,dict(query=params, endpoint=API+entity, utc=stamp(), count=payload['meta']['count'],
                           results=[compact(entity,r) for r in payload['results']]))
        data = json.loads(path.read_text())
        if data['query'] != params or pages and data['count'] != pages[0]['count']:
            raise ValueError('Page or count drift. Start a separate snapshot.')
        rows.extend(data.pop('results'))
        pages.append(data)
        if len(rows) >= min(cap, data['count']):
            if entity == 'works' and data['count'] > cap:
                raise ValueError('Work result exceeds page limit. Split the award batch.')
            break
        if len(rows) < page * 100:
            raise ValueError('Incomplete page')
    if len({r['id'] for r in rows}) != min(cap, pages[0]['count']) or len(rows)!=min(cap,pages[0]['count']):
        raise ValueError('Unexpected unique ID count')
    return rows,pages


def link(entity, rows):
    key, field = ('id','awards.id') if entity=='works' else ('funder_id','openalex_id')
    ids = sorted({r[key].split('/')[-1] for r in rows if r[key]})
    assert all(re.fullmatch(r'[FG][0-9]+',i) for i in ids)
    linked, log = {}, []
    for offset in range(0,len(ids),100):
        batch = ids[offset:offset+100]
        result,pages = query(entity, {'filter':field+':'+'|'.join(batch)})
        log.extend(pages)
        for r in result:
            if r['id'] in linked and linked[r['id']] != r:
                raise ValueError('Conflicting repeated ID')
            linked[r['id']] = r
        print(entity,offset,len(result),flush=True)
    save(CACHE/(entity+'.json'),dict(source_hash=EXPECTED,pages=log,records=list(linked.values())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('steps',nargs='+',choices=['works','funders','strategies'])
    args = parser.parse_args()
    for step in args.steps:
        if step == 'strategies':
            from strategies import retrieve
            retrieve(query)
        else:
            link(step,snapshot()['records'])
