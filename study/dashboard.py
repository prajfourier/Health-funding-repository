"""Generate the offline study payload exclusively from validated aggregate tables."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build():
    data = json.loads((ROOT/'research/results/pilot.json').read_text(encoding='utf8'))
    keys = ['publication_year','searches','oa_by_amount','coverage','concentration','income','audit_counts']
    payload = dict(summary=data['summary'],tables={k:data['tables'][k] for k in keys})
    return 'window.PilotStudy = '+json.dumps(payload,sort_keys=True,allow_nan=False)+';\n'


if __name__=='__main__':
    (ROOT/'assets/study-data.js').write_text(build(),encoding='utf8',newline='\n')
