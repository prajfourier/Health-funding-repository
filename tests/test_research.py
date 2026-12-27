import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'study'))
from audit import screen
from link import compact


class AuditTests(unittest.TestCase):
    def test_identifier_conflicts_and_candidates(self):
        a = dict(id='https://openalex.org/G1',funder='Example',funder_id='https://openalex.org/F1',
                 funder_award_id='A-12',title='An example',year=2020,scope=False,amount_usd=0)
        b = dict(a,id='https://openalex.org/G2',funder='Different',funder_award_id='A 12')
        flags = screen([a,b,dict(a,id=None,funder_id='https://openalex.org/F2')])
        rules = {x['rule'] for x in flags}
        self.assertTrue({'many_ids','many_names','award_number_collision','candidate_duplicate','award_id'} <= rules)
        self.assertTrue(all(x['status']=='unverified' for x in flags))
        self.assertFalse({'missing_scope','missing_amount_usd'} & rules)

    def test_work_minimization(self):
        w = compact('works',dict(id='W1',authorships=[
            dict(author={'name':'test'},institutions=[dict(id='I1',country_code='NP')]),
            dict(institutions=[])],awards=[dict(id='G1'),dict(id='G1')]))
        self.assertEqual(w['awards'],['G1'])
        self.assertEqual(w['countries'],['NP'])
        self.assertEqual(w['unresolved'],1)
        self.assertIsNone(w['oa'])
        self.assertNotIn('test',str(w))
