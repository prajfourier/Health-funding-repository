"""Compare documented external control observations with frozen raw OpenAlex fields."""
import json
from decimal import Decimal
from landscape.api import BASE, ROOT
from landscape.analyze import write_csv

def run():
    required=[ROOT/'landscape/external_evidence.json',ROOT/'landscape/classification_screen.json',BASE/'manifest.json']
    if any(not p.exists() for p in required):
        raise SystemExit('This step requires the private frozen raw snapshot and review evidence files. See docs/DATA_ACCESS.md; public aggregate review does not require this step.')
    evidence=json.loads((ROOT/'landscape/external_evidence.json').read_text())
    m=json.loads((BASE/'manifest.json').read_text())
    awards={r['id']:r for q in m['samples'] if q['entity']=='awards' for r in json.loads((BASE/q['response']['raw']).read_bytes())['results']}
    rows=[]
    for e in evidence['records']:
        a=awards[e['id']]
        for source_field,api_field in [('grant_id','funder_award_id'),('amount','amount'),('currency','currency'),('start_date','start_date'),('end_date','end_date')]:
            observed=a.get(api_field); expected=e[source_field]
            agrees=Decimal(str(observed))==Decimal(expected) if api_field=='amount' and observed is not None else observed==expected
            rows.append(dict(openalex_id=e['id'],field=api_field,openalex_value=observed,external_value=expected,status='source_agreement' if agrees else 'candidate_discrepancy',source_link=e['source'],evidence_locator=e['locator'],review_date=evidence['review_date'],reviewer=evidence['reviewer']))
    write_csv(ROOT/'reports/tables/external_checks.csv',rows)
    print(len(rows),'field comparisons;',sum(r['status']=='source_agreement' for r in rows),'agreements')
    screen=json.loads((ROOT/'landscape/classification_screen.json').read_text())
    screening=[]
    for r in screen['records']:
        assert r['id'] in awards
        screening.append(dict(**r,review_date=screen['review_date'],reviewer=screen['reviewer'],title=awards[r['id']].get('display_name'),source=awards[r['id']].get('landing_page_url') or r['id']))
    write_csv(ROOT/'reports/tables/classification_first_pass.csv',screening)

if __name__=='__main__':run()
