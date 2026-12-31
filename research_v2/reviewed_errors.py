"""Summarize adjudicated disagreement taxonomy only after actual independent review."""
from collections import Counter
from research_v2.common import *
from research_v2.review import ERRORS
from research_v2.evaluate import validated_reference
from research_v2.model_pipeline import model_records

def run():
    refs=[{r['review_id']:r for r in read_csv(OUT/'private'/f'{s}.csv')} for s in ['reviewer1','reviewer2','adjudication']]
    validated_reference(*refs)
    adjudication=refs[2];key={r['review_id']:r for r in read_csv(OUT/'private/review_key.csv')};records=model_records()
    categories={};examples=[]
    for rid,r in adjudication.items():
        labels={s.strip() for s in r.get('error_taxonomy','').split('|') if s.strip()}
        if not labels or not labels<=set(ERRORS):raise ValueError('Completed adjudicated error taxonomy required')
        for label in labels:categories.setdefault((key[rid]['evaluation_frame'],label),[]).append(rid)
        if labels-{'none_identified','uncertain'}:
            examples.append(dict(review_id=rid,taxonomy='|'.join(sorted(labels)),evidence=r.get('evidence',''),
                status='adjudicated_example_pending_disclosure_and_license_review'))
    rows=[]
    for (frame,category),ids in sorted(categories.items()):
        rs=[records[key[i]['award_id']] for i in ids]
        rows.append(dict(frame=frame,category=category,reviewed_n=len(ids),
            weighted_count=sum(float(key[i]['weight']) for i in ids),**money(rs),
            monetary_scope='unweighted_observed_review_records; categories may overlap; not estimated population errors'))
    write_csv(OUT/'tables/reviewed_error_taxonomy.csv',rows)
    write_csv(OUT/'private/reviewed_examples_not_for_release.csv',examples)

if __name__=='__main__':run()
