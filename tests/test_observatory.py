import sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from fetch_awards import normalize_award, validate_records, fetch_awards
class ObservatoryTests(unittest.TestCase):
    def test_evidence_preserved(self):
        raw={'id':'G1','topics':[{'id':'T1','score':0.8},{'id':'T2','score':0.2}], 'recipient_countries':[{'country_code':'NP','share':0.4,'basis':'reported'}], 'amount':0,'currency':'NPR','research_scope':{'is_research':None,'basis':'unknown'}}
        row=normalize_award(raw)
        for field in ('topics','recipient_countries','amount','currency','research_scope'):self.assertEqual(row[field],raw[field])
    def test_validation(self):
        for rows in ([{'id':'x'},{'id':'x'}],[{'id':'x','amount_usd':False}],[{'id':'x','topics':{}}]):
            with self.assertRaises(ValueError):validate_records(rows)
    def test_resume(self):
        with tempfile.TemporaryDirectory() as d:
            checkpoint=str(Path(d)/'state.json')
            pages=[{'results':[{'id':'G1'}],'meta':{'count':2,'next_cursor':'next'}},RuntimeError('interrupted')]
            with patch('fetch_awards.get_page',side_effect=pages),patch('fetch_awards.time.sleep'):
                with self.assertRaises(RuntimeError):fetch_awards('health','',2,'secret',checkpoint)
            self.assertNotIn('secret',Path(checkpoint).read_text())
            with patch('fetch_awards.get_page',return_value={'results':[{'id':'G2'}],'meta':{'next_cursor':None}}),patch('fetch_awards.time.sleep'):
                rows,_,_=fetch_awards('health','',2,'secret',checkpoint,True)
            self.assertEqual([r['id'] for r in rows],['G1','G2'])
            with self.assertRaises(RuntimeError):fetch_awards('different','',2,None,checkpoint,True)
