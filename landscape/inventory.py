"""Inventory original implementation and local pilot evidence without copying data."""
import hashlib
import subprocess
from landscape.api import ROOT
from landscape.analyze import write_csv

def run():
    tracked=subprocess.check_output(['git','ls-files'],cwd=ROOT,text=True).splitlines()
    original=set(tracked)
    for folder in ['data','output']:
        original.update(str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/folder).rglob('*') if p.is_file() and 'landscape' not in p.parts and '__pycache__' not in p.parts and 'kernel' not in p.parts)
    rows=[]
    for name in sorted(original):
        p=ROOT/name
        if not p.is_file(): continue
        sha=hashlib.sha256()
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''):sha.update(chunk)
        rows.append(dict(path=name,bytes=p.stat().st_size,sha256=sha.hexdigest(),tracked=name in tracked,role='synthetic_fixture' if name=='data/demo.json' else 'local_evidence' if name.startswith(('data/','output/')) else 'implementation_or_released_output'))
    write_csv(ROOT/'reports/repository_inventory.csv',rows)
    print(len(rows),'original implementation/evidence files inventoried')

if __name__=='__main__':run()
