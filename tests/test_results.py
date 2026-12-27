"""Aggregate release checks run in CI without the private award extract."""
import csv
import json
from pathlib import Path
import sys
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'study'))
from metrics import association, concentration, geography
from run import influence


class Results(unittest.TestCase):
    def test_grouping(self):
        awards = {'A':dict(amount_usd=None),'B':dict(amount_usd=0)}
        paper = dict(awards=['A','B','B','other'],type='article',oa=None,year=None)
        stats = association([paper],awards)
        self.assertEqual([x['n'] for x in stats],[0,0,1])
        self.assertEqual(stats[2]['missing'],1)
        self.assertEqual(geography('paper',[['NP','NP']],lambda r:r,{'NP':'LM'})[0]['n'],1)
        self.assertIsNone(concentration([dict(funder_id=None)])['hhi'])

    def test_partitions(self):
        out = BASE/'research/results'
        data = json.loads((out/'pilot.json').read_text(encoding='utf8'))
        s,t = data['summary'],data['tables']
        self.assertEqual(sum(s['work_types'].values()),s['works']['n'])
        self.assertEqual(sum(s['oa_status'].values()),s['papers']['n'])
        for key in ('publication_year','oa_by_amount'):
            for field in ('n','known','open','missing'):
                self.assertEqual(sum(row[field] for row in t[key]),s['papers'][field])
        for key in ('income','search_geography'):
            for unit in {g['unit'] for g in t[key]}:
                rows = [r for r in t[key] if r['unit']==unit]
                self.assertEqual(sum(x['n'] for x in rows),rows[0]['denominator'])
        for c in t['completeness']:
            self.assertEqual(c['known']+c['missing'],t['coverage'][0]['n'])
        self.assertEqual(sum(r['flags'] for r in t['audit_counts']),s['audit']['flags'])
        self.assertEqual(s['papers']['n'],s['any_lmic']+s['any_high']-s['mixed_income']+s['no_income'])
        for name,table in t.items():
            with (out/(name+'.csv')).open(encoding='utf8') as fp:
                actual = list(csv.DictReader(fp))
            self.assertEqual(actual,[{k:str(v) if v is not None else '' for k,v in r.items()} for r in table])

    def test_influence_drops_shared_papers(self):
        rows = [dict(id='A',amount_usd=None),dict(id='B',amount_usd=5)]
        paper = dict(awards=['A','B'],type='article',oa=True,year=2023)
        self.assertEqual(influence(rows,[paper])['valid'],0)
