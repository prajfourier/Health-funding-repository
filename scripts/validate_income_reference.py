"""Compare a locally saved World Bank API response with the fixed repository map."""
import argparse
import json
import re
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from landscape.api import ROOT, digest, save
from landscape.analyze import write_csv


def run(path):
    raw=Path(path).read_bytes(); payload=json.loads(raw)
    if payload[0]['pages']!=1 or len(payload[1])!=payload[0]['total']: raise ValueError('Incomplete reference')
    local={c:g for g,cs in re.findall(r"'([^'\n]+ income)': '([A-Z ]+)'",(ROOT/'assets/income.js').read_text()) for c in cs.split()}
    source={r['iso2Code']:r['incomeLevel']['value'].replace('-',' ') for r in payload[1] if r['incomeLevel']['id']!='NA'}
    rows=[]
    for code,group in sorted(local.items()):
        # Explicit territorial crosswalk, not a silent income inference.
        source_code='JG' if code in ('GG','JE') else code
        expected=source.get(source_code)
        rows.append(dict(code=code,local_income=group,source_code=source_code,source_income=expected,
            status='agreement' if expected==group else 'not_in_api_reference' if expected is None else 'discrepancy'))
    write_csv(ROOT/'reports/v2/income_mapping_validation.csv',rows)
    save(ROOT/'reports/v2/income_reference_provenance.json',dict(source='https://api.worldbank.org/v2/country?format=json&per_page=400',
        accessed='2026-12-29',raw_sha256=digest(raw),classification='FY2027 fixed snapshot; current API comparison, not historical validation',
        local_codes=len(local),agreements=sum(r['status']=='agreement' for r in rows),
        unmatched=[r['code'] for r in rows if r['status']=='not_in_api_reference'],
        discrepancies=sum(r['status']=='discrepancy' for r in rows),
        special_mapping='GG and JE compared with World Bank Channel Islands JG; TW checked separately against the country/lending groups page.'))
    print('Income-reference checks:',len(rows))


if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('saved_response'); run(ap.parse_args().saved_response)
