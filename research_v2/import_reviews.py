"""Import returned workbook decisions into a separate reviewed CSV directory.

Import never overwrites blank templates or prior decisions. Copy the verified
exports into the evaluator paths only after coordinator confirmation.
"""
import argparse
from openpyxl import load_workbook
from research_v2.common import *

def import_book(path,role):
    if role not in ['reviewer1','reviewer2','adjudication']:raise ValueError('Unknown reviewer role')
    w=load_workbook(path,data_only=False,read_only=True)
    s=w['Decisions'];headers=[c.value for c in s[5]][1:]
    while headers and headers[-1] is None:headers.pop()
    rows=[]
    for row in s.iter_rows(min_row=6,values_only=True):
        if not row[1]:continue
        if any(isinstance(x,str) and x.startswith('=') for x in row):raise ValueError('Formulas are not review decisions')
        rows.append(dict(zip(headers,[v if v is not None else '' for v in row[1:len(headers)+1]])))
    expected={r['review_id'] for r in read_csv(OUT/'private/review_key.csv')}
    if len(rows)!=len(expected) or {r['review_id'] for r in rows}!=expected:raise ValueError('Review IDs altered, omitted or duplicated')
    target=OUT/'private/returned_reviews'/f'{role}_{sha(Path(path).read_bytes())[:12]}.csv'
    if target.exists():raise ValueError('This workbook has already been imported')
    write_csv(target,rows)
    dump(target.with_suffix('.json'),dict(utc=now(),source_sha256=sha(Path(path).read_bytes()),role=role,n=len(rows),
        completed_disease_rows=sum(all(r.get(d) in ['yes','no','uncertain'] for d in DOMAINS) for r in rows)))
    return target

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('workbook');p.add_argument('--role',required=True)
    a=p.parse_args();print(import_book(a.workbook,a.role))
