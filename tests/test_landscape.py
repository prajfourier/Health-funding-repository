"""Scientific accounting and acquisition invariants; no live API calls."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from landscape.api import Client, Stop, digest, save
from landscape.analyze import allocate, money
from landscape.acquire import parameters

class LandscapeTests(unittest.TestCase):
    def test_missing_zero_signed_and_hierarchy(self):
        rows=[dict(amount_usd=x,excluded_child=False,is_research=True) for x in [None,0,-2,10]]
        rows.append(dict(amount_usd=999,excluded_child=True,is_research=True))
        m=money(rows)
        self.assertEqual((m['known_usd'],m['missing_usd'],m['observed_nominal_usd']),(3,1,8))
        self.assertIsNone(money(rows[:1])['observed_nominal_usd'])

    def test_fractional_conservation_and_unknown(self):
        parts=allocate(['NP','US','NP'],120)
        self.assertEqual(sum(x[2] for x in parts),1)
        self.assertEqual(sum(x[3] for x in parts),120)
        self.assertEqual(allocate([],None),[('Unknown',1,1.,None)])

    def test_query_identity_and_intersection(self):
        p=parameters('works',{'search':'malaria'},'combined',['T1'])
        self.assertEqual(p,dict(search='malaria',filter='publication_year:2015-2025,topics.id:T1'))
        with self.assertRaises(ValueError): parameters('awards',{},'primary',[])

    def test_budget_stops_before_network_and_no_secret_query(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=Client(tmp,budget=0)
            with patch('urllib.request.urlopen') as net:
                with self.assertRaises(Stop): c.get('awards',dict(per_page=1))
                net.assert_not_called()
            with self.assertRaises(ValueError): c.get('awards',dict(api_key='secret'))

    def test_resume_cached_and_terminal_no_duplicate(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=Client(tmp)
            pages=[dict(meta=dict(count=2,next_cursor='next'),results=[dict(id='G1')]),dict(meta=dict(count=2,next_cursor=None),results=[dict(id='G2')])]
            def fake(entity,params):
                index=0 if params['cursor']=='*' else 1
                raw=json.dumps(pages[index]).encode(); sha=digest(raw)
                path=Path(tmp)/'raw'/f'{sha}.json'; path.parent.mkdir(exist_ok=True); path.write_bytes(raw)
                return pages[index],dict(raw=f'raw/{sha}.json',sha256=sha,params=params,reported_count=2)
            with patch.object(c,'get',side_effect=fake) as net:
                first=c.collect('test','awards',{},max_records=10)
                self.assertEqual(first['status'],'complete')
                self.assertEqual(first['unique_records'],2)
                c.collect('test','awards',{},max_records=10)
                self.assertEqual(net.call_count,2)
                with self.assertRaises(Stop): c.collect('test','awards',dict(search='changed'),max_records=10)

    def test_duplicate_and_drift_not_census(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=Client(tmp)
            raw=json.dumps(dict(meta=dict(count=2,next_cursor=None),results=[dict(id='G1'),dict(id='G1')])).encode()
            (Path(tmp)/'raw').mkdir(); (Path(tmp)/'raw/p.json').write_bytes(raw)
            with patch.object(c,'get',return_value=(json.loads(raw),dict(raw='raw/p.json',sha256=digest(raw),params=dict(cursor='*'),reported_count=2))):
                state=c.collect('x','awards',{})
            self.assertEqual(state['status'],'incomplete')
            self.assertEqual(state['duplicate_records'],1)

    def test_raw_cache_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=Client(tmp)
            q=dict(endpoint='https://api.openalex.org/awards',params=dict(per_page=1))
            sig=digest(json.dumps(q,sort_keys=True).encode())
            save(Path(tmp)/'cache'/f'{sig}.json',dict(raw='bad.json',sha256='wrong'))
            (Path(tmp)/'bad.json').write_text('{}')
            with self.assertRaises(Stop): c.get('awards',dict(per_page=1))

    def test_disk_entity_staging(self):
        try:
            from landscape.database import DiskRecords
        except ImportError:
            self.skipTest('DuckDB dependency installed in analysis stage')
        import sqlite3
        con=sqlite3.connect(':memory:')
        con.execute('CREATE TABLE records(entity TEXT,id TEXT,payload TEXT,sha TEXT,PRIMARY KEY(entity,id))')
        awards=DiskRecords(con,'awards'); works=DiskRecords(con,'works')
        awards['G1']=({'id':'G1','amount':None},'a')
        self.assertEqual(len(awards),1)
        self.assertIsNone(works.get('G1'))
        awards['G1']=({'id':'G1','amount':0},'b')
        self.assertEqual(dict(awards.items())['G1'][0]['amount'],0)
        self.assertEqual(awards.keys(),{'G1'})
        con.close()

if __name__=='__main__': unittest.main()
