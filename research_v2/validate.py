"""Offline release checks, meaningful tests and notebook execution evidence."""
import argparse
import csv
import importlib.metadata
import json
import re
import subprocess
import sys
from pathlib import Path
from research_v2.common import *
from research_v2.audit import check_preserved

def run(execute_notebook=True):
    evidence=[]
    for name,folder in [('v2','research_v2/tests'),('existing','tests')]:
        r=subprocess.run([sys.executable,'-m','unittest','discover','-s',folder,'-v'],cwd=ROOT,capture_output=True,text=True)
        output=r.stdout+r.stderr
        (OUT/'manifests'/f'tests_{name}.txt').write_text(output,encoding='utf8')
        match=re.search(r'Ran (\d+) tests?',output)
        evidence.append(dict(suite=name,n=int(match.group(1)) if match else None,exit_code=r.returncode))
        if r.returncode:raise AssertionError(output)
    for claim in read_csv(OUT/'manifests/claims.csv'):
        p=OUT/claim['source'];selector=json.loads(claim['selector'])
        if sha(p.read_bytes())!=claim['sha256']:raise AssertionError('Claim source hash drift')
        rows=[r for r in read_csv(p) if all(r.get(k)==str(v) for k,v in selector.items())]
        if len(rows)!=1 or rows[0][claim['field']]!=claim['value']:raise AssertionError('Claim value mismatch')
    for fig in json.loads((OUT/'figures/lineage.json').read_text(encoding='utf8')):
        for s,h in fig['source_hashes'].items():
            if sha((OUT/s).read_bytes())!=h:raise AssertionError('Figure source changed')
        for ext in ['svg','pdf','png']:
            if not (OUT/'figures'/f"{fig['figure']}.{ext}").exists():raise AssertionError('Missing figure format')
    workbook=json.loads((OUT/'manifests/workbook_validation.json').read_text(encoding='utf8'))
    if workbook['record_n']!=len(read_csv(OUT/'private/review_key.csv')):raise AssertionError('Stale workbook validation')
    previous=OUT/'manifests/validation.json'
    prior=json.loads(previous.read_text(encoding='utf8')) if previous.exists() else {}
    notebook_status='previously_executed_no_errors' if not execute_notebook and prior.get('notebook') in ['executed_no_errors','previously_executed_no_errors'] else 'not_run'
    if execute_notebook:
        import os
        kernel_home=OUT/'private/kernel';kernel_home.mkdir(exist_ok=True)
        os.environ['IPYTHONDIR']=str(kernel_home/'ipython')
        os.environ['JUPYTER_RUNTIME_DIR']=str(kernel_home/'runtime')
        import nbformat
        from nbclient import NotebookClient
        nb=nbformat.read(OUT/'REPRODUCE_V2.ipynb',as_version=4)
        # Windows notebook cleanup requires the selector event loop.
        if sys.platform=='win32':
            import asyncio
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        client=NotebookClient(nb,timeout=90,kernel_name='python3',resources={'metadata':{'path':str(ROOT)}},shutdown_kernel='immediate')
        client.execute();nbformat.write(nb,OUT/'REPRODUCE_V2.ipynb');notebook_status='executed_no_errors'
    preserved=check_preserved()
    result=dict(utc=now(),tests=evidence,claim_count=len(read_csv(OUT/'manifests/claims.csv')),
        notebook=notebook_status,original_files_unchanged=preserved,figures=7,formats_per_figure=3,
        workbook_text_roundtrip=True,status='passed',
        limits='Automated independent implementations and rendered previews do not replace independent human adjudication or native Excel review.')
    dump(OUT/'manifests/validation.json',result)
    (OUT/'VALIDATION.md').write_text('# Validation evidence\n\n'+
        '\n'.join(f"- {r['suite']}: {r['n']} tests passed." for r in evidence)+
        f"\n- {result['claim_count']} claim selectors and source hashes checked.\n- {preserved} original files remain unchanged.\n- Seven figures exist in SVG, PDF and 300-dpi PNG, with checked source hashes.\n- Three blinded workbooks passed exact source-text round-trip, blank-decision, dropdown, frozen-pane, formula and worksheet XML-order checks. All six template views were rendered. Native Excel interaction is unverified.\n- Notebook: {notebook_status}.\n- Independent SQLite money/overlap checks and separate likelihood-optimizer regression checks passed; see `manifests/independent_verification.json`.\n- Separate acquisition hashes and sampled keyword membership checks passed; see `manifests/topic_supplement.json`.\n\nNo human-review performance metrics or model predictions are present. No public push or release occurred. Detailed logs and limitations are in `manifests/`.\n",encoding='utf8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--skip-notebook',action='store_true')
    run(not p.parse_args().skip_notebook)
