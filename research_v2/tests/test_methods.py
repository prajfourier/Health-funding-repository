"""Unit fixtures below are synthetic tests only; never used as study evidence."""
import unittest
import copy
import tempfile
from pathlib import Path
import numpy as np
from research_v2.common import money,load,OUT,read_csv,sha
from research_v2.analysis import overlap,available
from research_v2.model_pipeline import validate_output,schema,execute
from research_v2.review import LABEL_KEYS,allocate
from research_v2.evaluate import scores,confusion,kappa,validated_reference,design_intervals
from research_v2.burden import check_gate
from research_v2.audit import check_preserved
from research_v2.populations import ingest
from unittest.mock import patch
import json

class StatisticalTests(unittest.TestCase):
    def test_missing_not_zero(self):
        s=money([{'amount_usd':0},{'amount_usd':None}]);self.assertEqual(s['known_n'],1);self.assertEqual(s['observed_usd'],0)
    def test_all_missing_no_sum(self):self.assertIsNone(money([{'amount_usd':None}])['observed_usd'])
    def test_false_is_observed(self):self.assertTrue(available(False))
    def test_weighted_jaccard(self):
        a={'a':{'amount_usd':100},'b':{'amount_usd':900},'c':{'amount_usd':None}}
        s=overlap({'a','c'},{'a','b'},a);self.assertAlmostEqual(float(s['monetary_jaccard']),.1);self.assertAlmostEqual(s['count_jaccard'],1/3)
    def test_no_shared_known_money(self):
        s=overlap({'a'},{'b'},{'a':{'amount_usd':None},'b':{'amount_usd':5}});self.assertEqual(s['monetary_jaccard'],0)
    def test_zero_union_undefined(self):self.assertIsNone(overlap({'a'},{'a'},{'a':{'amount_usd':0}})['monetary_jaccard'])
    def test_negative_weights_refused(self):
        with self.assertRaises(ValueError):overlap({'a'},{'a'},{'a':{'amount_usd':-1}})
    def test_weighted_confusion(self):
        c=confusion([1,1,0,0],[1,0,1,0],[1,2,3,4]);np.testing.assert_array_equal(c,[1,3,2,4]);self.assertAlmostEqual(scores(c)['f1'],2/7)
    def test_kappa_perfect(self):self.assertEqual(kappa([1,0],[1,0],[1,1]),1)
    def test_kappa_degenerate(self):self.assertIsNone(kappa([1,1],[1,1],[1,1]))
    def test_blank_reviews_rejected(self):
        with self.assertRaises(ValueError):validated_reference({'x':{}},{'x':{}},{'x':{}})
    def test_census_zero_sampling_variance(self):
        y=np.array([[1]*6,[0]*6],bool);p=y.copy();k=[dict(stratum='census',N=2,n=2)]*2
        result=design_intervals(y,p,np.ones(2),k);self.assertTrue(all(r['estimate']==1 for r in result))
    def test_incomplete_stratum_refused(self):
        with self.assertRaises(ValueError):design_intervals(np.ones((2,6),bool),np.ones((2,6),bool),np.ones(2),[dict(stratum='s',N=10,n=3)]*2)
    def test_burden_gate_blocks_samples(self):
        with self.assertRaises(ValueError):check_gate({'funding_frame':'equal_sized_keyword_samples'})
    def test_allocation_caps(self):self.assertEqual(allocate({'a':[1],'b':[2,3,4]},4),{'a':1,'b':3})

class StructuredOutputTests(unittest.TestCase):
    def setUp(self):
        self.r={'id':'test','display_name':'Malaria research in Nepal','description':'A trial in Nepal.'}
        self.o={'award_id':'test','domains':[dict(label=d,decision='yes' if d=='malaria' else 'no',evidence=['Malaria'] if d=='malaria' else [],uncertainty_reason='') for d in LABEL_KEYS],
            'purpose':dict(label='research',evidence=['A trial'],uncertainty_reason=''),
            'locations':[dict(role='research_implementation',place_text='Nepal',country_code='NP',evidence='A trial in Nepal.',status='explicit',uncertainty_reason='')],
            'location_completeness':'assessed'}
    def test_valid_schema(self):validate_output(self.o,self.r)
    def test_fabricated_evidence_refused(self):
        self.o['purpose']['evidence']=['Made up']
        with self.assertRaises(ValueError):validate_output(self.o,self.r)
    def test_invalid_iso_refused(self):
        self.o['locations'][0]['country_code']='ZZ'
        with self.assertRaises(ValueError):validate_output(self.o,self.r)
    def test_inferred_transfer_refused(self):
        self.o['locations'][0].update(role='financial_recipient',status='inferred',uncertainty_reason='guess')
        with self.assertRaises(ValueError):validate_output(self.o,self.r)
    def test_duplicate_labels_refused(self):
        self.o['domains'][0]=self.o['domains'][1]
        with self.assertRaises(ValueError):validate_output(self.o,self.r)
    def test_wrong_award_refused(self):
        self.o['award_id']='other'
        with self.assertRaises(ValueError):validate_output(self.o,self.r)
    def test_execution_disabled_before_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            c=Path(tmp)/'config.json';a=Path(tmp)/'auth.json'
            c.write_text(json.dumps({'execute':False}));a.write_text('{}')
            with patch('urllib.request.urlopen') as network:
                with self.assertRaises(ValueError):execute(c,a,'core',1)
                network.assert_not_called()

class PopulationTests(unittest.TestCase):
    def fixture(self,folder,page):
        p=Path(folder)/'page.json';raw=json.dumps(page).encode();p.write_bytes(raw)
        m=Path(folder)/'manifest.json';m.write_text(json.dumps(dict(strategy='any_topic',domain='malaria',filter='test_fixture',acquired_utc='test',expected_count=1,pages=[dict(path=p.name,sha256=sha(raw))])))
        return m
    def test_unconsumed_cursor_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=self.fixture(tmp,dict(meta=dict(count=1,next_cursor='more'),results=[{'id':'unit-test'}]))
            with self.assertRaises(ValueError):ingest(m)
    def test_count_mismatch_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=self.fixture(tmp,dict(meta=dict(count=2,next_cursor=None),results=[{'id':'unit-test'}]))
            with self.assertRaises(ValueError):ingest(m)
    def test_hash_mismatch_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=self.fixture(tmp,dict(meta=dict(count=1,next_cursor=None),results=[{'id':'unit-test'}]))
            (Path(tmp)/'page.json').write_bytes(b'{}')
            with self.assertRaises(ValueError):ingest(m)
    def test_duplicate_ids_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            m=self.fixture(tmp,dict(meta=dict(count=1,next_cursor=None),results=[{'id':'unit-test'},{'id':'unit-test'}]))
            with self.assertRaises(ValueError):ingest(m)

class FrozenOutputTests(unittest.TestCase):
    def test_v1_unchanged(self):self.assertGreater(check_preserved(),700)
    def test_review_design(self):
        k=read_csv(OUT/'private/review_key.csv');self.assertEqual(len(k),270);self.assertEqual(sum(r['legacy']=='True' for r in k),90)
        self.assertAlmostEqual(sum(float(r['weight']) for r in k if r['evaluation_frame']=='frozen_union_580'),580)
        self.assertAlmostEqual(sum(float(r['weight']) for r in k if r['evaluation_frame']=='topic_only_appendix_30'),30)
    def test_review_blinding(self):
        rows=read_csv(OUT/'private/blinded_awards.csv');self.assertEqual(set(rows[0]),{'review_id','title','description'})
    def test_no_completed_human_labels(self):
        rows=read_csv(OUT/'private/reviewer1.csv');self.assertTrue(all(not r[d] for r in rows for d in LABEL_KEYS))
    def test_fractional_conservation(self):
        from decimal import Decimal
        total=sum(Decimal(r['fractional_usd']) for r in read_csv(OUT/'tables/domain_allocation.csv'))
        self.assertEqual(total,Decimal('507639041.95'))
    def test_reproduced_tables(self):self.assertTrue(all(r['equal']=='True' for r in read_csv(OUT/'tables/v1_reproduction.csv')))
    def test_topic_only_appendix_separate(self):
        _,_,frozen,_=load()
        selected=json.loads((OUT/'new_acquisition/topic_probe/topic_only_candidates.json').read_text(encoding='utf8'))
        self.assertEqual(len(selected),30);self.assertFalse(set(frozen)&{r['id'] for r in selected})

if __name__=='__main__':unittest.main()
