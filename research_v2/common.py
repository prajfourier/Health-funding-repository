from pathlib import Path
import csv
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'research_v2'
SNAPSHOT = ROOT / 'output/evidence-v2/openalex-pilot-v1'
BASE = SNAPSHOT / 'data/landscape'
DOMAINS = ['maternal_newborn', 'hiv', 'tuberculosis', 'malaria', 'cancer', 'mental_health']
LABELS = ['Maternal/newborn', 'HIV/AIDS', 'Tuberculosis', 'Malaria', 'Cancer', 'Mental health']

def sha(data):
    return hashlib.sha256(data).hexdigest()

def now():
    return datetime.now(timezone.utc).isoformat()

def dump(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str, allow_nan=False)+'\n', encoding='utf8')

def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fields=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

def ratio(a, b):
    return a/b if b else None

def money(rows):
    rows = list(rows)
    amounts = [Decimal(str(r['amount_usd'])) for r in rows if r.get('amount_usd') is not None]
    return {'n':len(rows), 'known_n':len(amounts), 'missing_n':len(rows)-len(amounts),
            'known_fraction':ratio(len(amounts),len(rows)),
            'observed_usd':sum(amounts, Decimal(0)) if amounts else None}

def text_of(r):
    return (r.get('display_name') or '')+'\n'+(r.get('description') or '')

def load():
    manifest = json.loads((BASE/'manifest.json').read_text(encoding='utf8'))
    crosswalk = json.loads((BASE/'crosswalk.json').read_text(encoding='utf8'))
    awards, memberships = {}, {d:set() for d in DOMAINS}
    for q in manifest['samples']:
        if q['entity'] != 'awards':
            continue
        raw = (BASE/q['response']['raw']).read_bytes()
        if sha(raw) != q['response']['sha256']:
            raise ValueError('Frozen sample hash mismatch')
        for r in json.loads(raw)['results']:
            awards.setdefault(r['id'],r)
            memberships[q['domain']].add(r['id'])
    return manifest, crosswalk, awards, memberships
