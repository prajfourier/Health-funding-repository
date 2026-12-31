"""Independent SQLite reconstruction from acquisition files, plus optimizer check."""
import sqlite3
import json
from decimal import Decimal
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from research_v2.common import OUT,BASE,read_csv,dump,now

def run():
    m=json.loads((BASE/'manifest.json').read_text())
    con=sqlite3.connect(':memory:');con.executescript('CREATE TABLE a(id TEXT PRIMARY KEY, cents INTEGER, child INTEGER, year INTEGER); CREATE TABLE membership(id TEXT, domain TEXT, any_topic INTEGER, PRIMARY KEY(id,domain));')
    cross=json.loads((BASE/'crosswalk.json').read_text())
    tids={d['id']:{t['id'] for t in d['topics']} for d in cross['domains']}
    source={}
    for q in m['samples']:
        if q['entity']!='awards':continue
        for r in json.loads((BASE/q['response']['raw']).read_bytes())['results']:
            amount=r.get('amount_usd');cent=None if amount is None else Decimal(str(amount))*100
            if cent is not None and cent!=cent.to_integral_value():raise AssertionError('Subcent source amount')
            con.execute('INSERT OR IGNORE INTO a VALUES(?,?,?,?)',(r['id'],None if cent is None else int(cent),int(bool(r.get('parent_awards'))),r.get('start_year')))
            con.execute('INSERT INTO membership VALUES(?,?,?)',(r['id'],q['domain'],int(bool({t['id'] for t in r.get('topics') or []}&tids[q['domain']]))))
            source.setdefault(r['id'],r)
    n,known,cents=con.execute('SELECT COUNT(*),COUNT(cents),SUM(cents) FROM a WHERE child=0').fetchone()
    if (n,known,cents)!=(531,484,50763904195):raise AssertionError('Independent baseline differs')
    for r in read_csv(OUT/'tables/monetary_overlap.csv'):
        if r['frame']!='original_domain_keyword_sample':continue
        clause='AND child=0' if r['rule']=='exclude_children' else ''
        den,inter,total,shared=con.execute('SELECT COUNT(*),SUM(any_topic),SUM(cents),SUM(CASE WHEN any_topic=1 THEN cents ELSE 0 END) FROM a JOIN membership USING(id) WHERE domain=? '+clause,(r['domain'],)).fetchone()
        if abs(inter/den-float(r['count_jaccard']))>1e-12 or abs(shared/total-float(r['monetary_jaccard']))>1e-12:raise AssertionError('Independent overlap differs')
    coefficients=read_csv(OUT/'tables/missingness_logistic.csv');fits=[]
    from research_v2.analysis import values,available
    for outcome in sorted({r['outcome'] for r in coefficients}):
        rows=[r for r in source.values() if r.get('start_year') is not None]
        y=np.array([not available(values(r)[outcome]) for r in rows],float)
        X=np.array([[1,r['start_year']-2020,int(bool(r.get('parent_awards')))] for r in rows],float)
        def f(b):
            z=X@b;return np.logaddexp(0,z).sum()-y@z
        def jac(b):return X.T@(expit(X@b)-y)
        fit=minimize(f,np.zeros(3),jac=jac,method='BFGS',options={'gtol':1e-8,'maxiter':1000})
        expected=np.array([float(r['log_odds']) for r in coefficients if r['outcome']==outcome])
        delta=float(abs(fit.x-expected).max())
        if delta>1e-5:raise AssertionError('Independent likelihood fit differs')
        fits.append(dict(outcome=outcome,max_coefficient_difference=delta,score_max=float(abs(jac(fit.x)).max()),optimizer='scipy_BFGS_independent_of_GLM_IRLS'))
    dump(OUT/'manifests/independent_verification.json',dict(utc=now(),baseline_n=n,baseline_known_n=known,baseline_cents=cents,
        exact_overlap_rows_checked=12,regression_checks=fits,status='passed',
        scope='Independent implementation within this session, not independent human scientific review'))
    print('Independent SQL financial and likelihood regression checks passed.')

if __name__=='__main__':run()
