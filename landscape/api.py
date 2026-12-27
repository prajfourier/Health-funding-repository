"""Budget-bounded REST acquisition with immutable responses and resumable queries."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'data' / 'landscape'

def stamp():
    return datetime.now(timezone.utc).isoformat()

def digest(value):
    return hashlib.sha256(value).hexdigest()

def save(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf8')
    tmp.replace(path)

class Stop(RuntimeError):
    pass

class Client:
    def __init__(self, base=BASE, budget=.085, use_key=False):
        self.base = Path(base)
        self.key = os.environ.get('OPENALEX_API_KEY') if use_key else None
        if use_key and (not self.key or os.environ.get('OPENALEX_FREE_ONLY_CONFIRMED') != '1'):
            raise Stop('A key and OPENALEX_FREE_ONLY_CONFIRMED=1 are required; confirm no prepaid spending first.')
        self.budget = budget
        self.ledger = self.base / 'requests.jsonl'
        self.base.mkdir(parents=True, exist_ok=True)
        self.spent = sum(r.get('reserved_usd', 0) for r in self.logs())
        self.remaining = None

    def logs(self):
        return [json.loads(s) for s in self.ledger.read_text(encoding='utf8').splitlines()] if self.ledger.exists() else []

    def log(self, value):
        with self.ledger.open('a', encoding='utf8') as f:
            f.write(json.dumps(value, ensure_ascii=False) + '\n')

    def get(self, entity, params):
        if entity.split('/')[0] not in {'awards','works','funders','institutions','topics'}:
            raise ValueError('Unsupported endpoint')
        if any('key' in k.lower() or 'token' in k.lower() for k in params):
            raise ValueError('Credentials must not enter query manifests')
        query = dict(endpoint='https://api.openalex.org/' + entity, params=params)
        sig = digest(json.dumps(query, sort_keys=True).encode())
        meta_path = self.base / 'cache' / (sig + '.json')
        if meta_path.exists():
            meta = json.loads(meta_path.read_text(encoding='utf8'))
            raw = (self.base / meta['raw']).read_bytes()
            if digest(raw) != meta['sha256']:
                raise Stop('Cached response hash mismatch')
            return json.loads(raw), meta
        cost = 0 if '/' in entity else .001 if params.get('search') or '.search:' in params.get('filter','') else .0001
        if params.get('cursor', '*') != '*' and not self.key:
            raise Stop('Cursor continuation requires a free-only API key')
        url = query['endpoint'] + '?' + urllib.parse.urlencode(params)
        headers = {'User-Agent':'HealthFundingFeasibility/1.0','Accept':'application/json'}
        if self.key:
            headers['Authorization'] = 'Bearer ' + self.key
        for attempt in range(4):
            if self.spent + cost > self.budget + 1e-9 or self.remaining is not None and self.remaining < cost:
                raise Stop('Configured usage or remaining free budget exhausted')
            self.spent += cost
            self.log(dict(utc=stamp(),query=query,signature=sig,reserved_usd=cost,event='attempt'))
            started = time.perf_counter()
            try:
                time.sleep(1.05)
                with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=50) as response:
                    raw = response.read()
                    rate = {k.lower():v for k,v in response.headers.items() if k.lower().startswith('x-ratelimit')}
                payload = json.loads(raw)
                if payload.get('meta',{}).get('timed_out'):
                    raise Stop('API query timed out; results not accepted')
                if 'results' not in payload and 'group_by' not in payload and 'id' not in payload:
                    raise Stop('Unexpected response schema')
                sha = digest(raw)
                rel = 'raw/' + sha + '.json'
                path = self.base / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                if not path.exists():
                    with path.open('xb') as f:
                        f.write(raw)
                meta = dict(**query,utc=stamp(),raw=rel,sha256=sha,bytes=len(raw),seconds=time.perf_counter()-started,
                            headers=rate,reported_count=payload.get('meta',{}).get('count'))
                save(meta_path,meta)
                self.log(dict(event='response',signature=sig,**meta))
                if 'x-ratelimit-remaining-usd' in rate:
                    self.remaining = float(rate['x-ratelimit-remaining-usd'])
                return payload, meta
            except urllib.error.HTTPError as e:
                body = e.read().decode('utf8',errors='replace')
                # Do not print server text, which can echo account or request details.
                self.log(dict(event='http_error',signature=sig,status=e.code,utc=stamp()))
                retry = e.headers.get('Retry-After','')
                if e.code == 429 and ('daily_budget' in body or retry.isdigit() and int(retry) > 60):
                    raise Stop('API free budget or pacing limit reached') from None
                if e.code not in (429,500,502,503,504) or attempt == 3:
                    raise Stop(f'HTTP {e.code} for {entity}') from None
                time.sleep(min(60,int(retry)) if retry.isdigit() else 2**attempt)
            except (urllib.error.URLError,TimeoutError):
                self.log(dict(event='network_error',signature=sig,utc=stamp()))
                if attempt == 3:
                    raise Stop('Network unavailable') from None
                time.sleep(2**attempt)

    def collect(self, name, entity, params, max_records=300000):
        """Persist each full page; count drift and duplicate IDs prevent a census claim."""
        params=dict(params)
        if params.get('search') and 'sort' not in params and entity in ('awards','works'):
            params['sort']='start_year:asc' if entity=='awards' else 'publication_date:asc'
        path = self.base / 'queries' / (name + '.json')
        identity = dict(entity=entity,params=params,max_records=max_records)
        state = json.loads(path.read_text(encoding='utf8')) if path.exists() else dict(identity=identity,pages=[],cursor='*',status='pending')
        if state['identity'] != identity:
            raise Stop('Checkpoint identity differs; use a new query name')
        if state['status'] == 'complete':
            return state
        seen = set()
        for m in state['pages']:
            raw = (self.base/m['raw']).read_bytes()
            if digest(raw) != m['sha256']:
                raise Stop('Checkpoint response hash mismatch')
            seen.update(r['id'] for r in json.loads(raw).get('results',[]))
        try:
            while state['cursor'] and len(seen) < max_records:
                p = dict(params,per_page=min(100,max_records-len(seen)),cursor=state['cursor'])
                if any(m['params'].get('cursor') == p['cursor'] for m in state['pages']):
                    raise Stop('Repeated cursor')
                payload,meta = self.get(entity,p)
                state['pages'].append(meta)
                rows = payload['results']
                seen.update(r['id'] for r in rows)
                state['cursor'] = payload['meta'].get('next_cursor') if rows else None
                state['unique_records'] = len(seen)
                state['status'] = 'running'
                save(path,state)
            counts = {m['reported_count'] for m in state['pages']}
            raw_n = sum(len(json.loads((self.base/m['raw']).read_bytes())['results']) for m in state['pages'])
            state['duplicate_records'] = raw_n - len(seen)
            state['count_drift'] = len(counts) != 1
            state['status'] = 'complete' if not state['cursor'] and counts == {len(seen)} and not state['duplicate_records'] else 'incomplete'
        except Stop as e:
            state['status'],state['reason'] = 'blocked',str(e)
        save(path,state)
        return state
