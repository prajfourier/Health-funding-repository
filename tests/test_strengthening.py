"""Offline tests for new scientific accounting and restart failure modes."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from landscape.api import Client, Stop, digest
from landscape.expand import collect_groups
from landscape.strengthen import selected_review


class StrengtheningTests(unittest.TestCase):
    def test_group_resume_and_single_value_reconciliation(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=Client(tmp); calls=[]
            def fake(entity,params):
                cursor=params['cursor']; calls.append(cursor)
                if cursor=='next' and calls.count('next')==1: raise Stop('Interrupted')
                p=dict(meta=dict(count=3,next_cursor='next' if cursor=='*' else None),
                    group_by=[dict(key='A' if cursor=='*' else None,count=2 if cursor=='*' else 1)])
                raw=json.dumps(p).encode(); sha=digest(raw); path=Path(tmp)/'raw'/f'{sha}.json'
                path.parent.mkdir(exist_ok=True); path.write_bytes(raw)
                return p,dict(raw=f'raw/{sha}.json',sha256=sha,params=params)
            with patch.object(c,'get',side_effect=fake):
                self.assertEqual(collect_groups(c,'g','awards',{})['status'],'blocked')
                result=collect_groups(c,'g','awards',{})
            self.assertEqual(result['status'],'complete')
            self.assertEqual(result['memberships'],3)
            self.assertEqual(calls.count('*'),1)
            self.assertIsNone(result['buckets'][1]['key'])

    def test_duplicate_groups_never_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=Client(tmp)
            p=dict(meta=dict(count=2,next_cursor=None),group_by=[dict(key='A',count=1)]*2)
            raw=json.dumps(p).encode(); (Path(tmp)/'p.json').write_bytes(raw)
            with patch.object(c,'get',return_value=(p,dict(raw='p.json',sha256=digest(raw),params={'cursor':'*'}))):
                result=collect_groups(c,'g','awards',{},True)
            self.assertEqual(result['status'],'incomplete')

    def test_review_unique_balanced_and_no_human_judgments(self):
        records={f'G{i}':dict(id=f'G{i}',display_name='Fictional research',topics=[]) for i in range(40)}
        membership={'a':set(list(records)[:20]),'b':set(list(records)[10:])}
        crosswalk={'domains':[dict(id=d,topics=[]) for d in membership]}
        selected=selected_review(records,membership,crosswalk,15)
        self.assertEqual(len(selected),30)
        self.assertEqual(len({r['openalex_id'] for r in selected}),30)
        self.assertTrue(all(r['human_relevance']=='' for r in selected))
        self.assertEqual(selected,selected_review(records,membership,crosswalk,15))


if __name__=='__main__': unittest.main()
