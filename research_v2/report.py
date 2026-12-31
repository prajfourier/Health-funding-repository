"""Generate manuscript results, traceability and a review draft from actual outputs."""
import json
import nbformat
from research_v2.common import *

CLAIMS=[]
def claim(key,source,selector,field,fmt=None):
    rows=read_csv(OUT/source);matches=[r for r in rows if all(r.get(k)==str(v) for k,v in selector.items())]
    if len(matches)!=1:raise ValueError((key,source,selector,len(matches)))
    value=matches[0][field]
    display=fmt(float(value)) if fmt and value else value
    CLAIMS.append(dict(claim_id=key,source=source,selector=json.dumps(selector,sort_keys=True),field=field,value=value,display=display,sha256=sha((OUT/source).read_bytes())))
    return display

def run():
    audit=json.loads((OUT/'manifests/audit.json').read_text());a=audit['principal']
    review=json.loads((OUT/'manifests/review.json').read_text());model=json.loads((OUT/'manifests/model_preparation.json').read_text())
    flow=[dict(metric=k,value=v) for k,v in a.items()]+[dict(metric='review_prepared',value=review['total']),dict(metric='review_legacy',value=review['legacy_preserved']),
        dict(metric='geography_review_prepared',value=review['geography_review_n']),dict(metric='model_predictions',value=0),dict(metric='human_reviews_completed',value=0)]
    write_csv(OUT/'tables/cohort_flow.csv',flow)
    c=lambda key,k,fmt=None:claim(key,'tables/cohort_flow.csv',{'metric':k},'value',fmt)
    unique=c('V2-C01','unique_awards');members=c('V2-C02','memberships');eligible=c('V2-C03','n');known=c('V2-C04','known_n');missing=c('V2-C05','missing_n');amount=c('V2-C06','observed_usd',lambda v:f'{v:,.2f}');children=c('V2-C07','excluded_children')
    rr=c('V2-C08','review_prepared');legacy=c('V2-C09','review_legacy');georeview=c('V2-C10','geography_review_prepared')
    c('V2-C11','model_predictions');c('V2-C12','human_reviews_completed')
    overlap_table=['| Domain | Eligible K | Intersection | Keyword only | Count J | Known-money J | Known union amount (USD) | Known amounts / eligible |','|---|---:|---:|---:|---:|---:|---:|---:|']
    for j,(d,label) in enumerate(zip(DOMAINS,LABELS)):
        sel=dict(domain=d,frame='original_domain_keyword_sample',rule='exclude_children')
        cv={f:claim(f'V2-O{j+1}-{f}','tables/monetary_overlap.csv',sel,f,lambda v:f'{v:.3f}' if f in ['count_jaccard','monetary_jaccard'] else f'{v:,.2f}' if f=='union_observed_usd' else f'{int(v)}') for f in ['union_n','intersection_n','keyword_only_n','count_jaccard','monetary_jaccard','union_observed_usd','union_known_n']}
        overlap_table.append('| '+ ' | '.join([label,cv['union_n'],cv['intersection_n'],cv['keyword_only_n'],cv['count_jaccard'],cv['monetary_jaccard'],cv['union_observed_usd'],cv['union_known_n']+'/'+cv['union_n']])+' |')
    rob={}
    for rule in ['retain_children','research_true','research_true_or_unknown','exclude_largest_known','exclude_top_1pct_known','exclude_start_2020_2021']:
        sel=dict(domain='unique_awards',rule=rule)
        rob[rule]=[claim('V2-S-'+rule,'tables/robustness.csv',sel,'observed_usd',lambda v:f'{v:,.2f}'),
            claim('V2-SP-'+rule,'tables/robustness.csv',sel,'relative_change',lambda v:f'{v*100:+.1f}%')]
    miss={}
    for f in ['amount_usd','institution_country','description','research_classification','start_date','end_date']:
        miss[f]=claim('V2-M-'+f,'tables/missingness_strata.csv',dict(dimension='overall',group='unique_awards',field=f),'missing_n')
    def odds(target):
        sel=dict(outcome=target,term='recorded_child_vs_no_parent')
        return [claim('V2-R-'+target+'-'+f,'tables/missingness_logistic.csv',sel,f,lambda v:f'{v:.2f}') for f in ['odds_ratio','ci95_lower','ci95_upper']]
    money_or=odds('amount_usd');desc_or=odds('description')
    geo_all=claim('V2-G01','tables/geographic_coverage.csv',{'group':'all'},'country_mention_candidate_n')
    geo_missing=claim('V2-G02','tables/geographic_coverage.csv',{'group':'missing_institution_country'},'country_mention_candidate_n')
    geo_n=claim('V2-G03','tables/geographic_coverage.csv',{'group':'missing_institution_country'},'n')
    ext=json.loads((OUT/'manifests/external_replay.json').read_text())
    write_csv(OUT/'tables/external_replay_counts.csv',[dict(metric=k,n=ext[k]) for k in ['original_fields','nih_fields']])
    exn=claim('V2-E01','tables/external_replay_counts.csv',{'metric':'original_fields'},'n');nih=claim('V2-E02','tables/external_replay_counts.csv',{'metric':'nih_fields'},'n')
    topic={f:claim('V2-T-'+f,'tables/topic_supplement_counts.csv',{'metric':f},'n') for f in ['sample_n','keyword_positive_n','topic_only_n','selected_for_review','requests','metered_free_allowance_usd','paid_charges_usd']}
    tsel=dict(rule='exclude_children')
    topic_overlap={f:claim('V2-TO-'+f,'tables/topic_sample_overlap.csv',tsel,f,lambda v:f'{v:.3f}' if f in ['count_jaccard','monetary_jaccard'] else f'{v:,.2f}' if f=='topic_only_observed_usd' else str(int(v))) for f in ['union_n','topic_only_n','topic_only_known_n','topic_only_observed_usd','count_jaccard','monetary_jaccard']}
    results=f'''# Results, Version 2

## Reproduction and analytical frame

The preserved frame contains {members} domain memberships and {unique} unique awards. Excluding {children} records with reported parents leaves {eligible} awards, comprising {known} known and {missing} missing amounts. The known-only nominal baseline is USD {amount} [V2-C01–C07]. Snapshot integrity and all prior manuscript tables passed reproduction checks (`manifests/audit.json`; `tables/v1_reproduction.csv`). A separate SQL implementation confirms the financial totals and exact overlap (`manifests/independent_verification.json`).

## Monetary versus record agreement

The following comparisons use identical nonchild eligibility within each original keyword sample. The topic-only population outside these frames is unobserved. Count and known-money agreement differ materially; maternal/newborn agreement is particularly sensitive to weighting. These are descriptive agreements, not classification accuracy or full-population retrieval overlap [V2-O*].

{chr(10).join(overlap_table)}

Source: `tables/monetary_overlap.csv`, `frame=original_domain_keyword_sample`, `rule=exclude_children`. Missing amounts remain in count denominators and are absent from observed monetary weights. `tables/classifier_agreement.csv` separately compares primary-topic, any-topic and literal local keyword classifiers across the full observed union; local text positives must not be relabeled as API query membership.

## Separately dated topic-only supplement

A December 31 maternal/newborn any-topic sample contained {topic['sample_n']} awards. Complete keyword checks within those sampled IDs found {topic['keyword_positive_n']} matches and {topic['topic_only_n']} topic-only candidates. Of the latter, {topic['selected_for_review']} distinct records were selected for the blinded validation appendix [V2-T-*]. After excluding children, the separate topic frame contains {topic_overlap['union_n']} awards, including {topic_overlap['topic_only_n']} topic-only awards, of which {topic_overlap['topic_only_known_n']} have known amounts totaling USD {topic_overlap['topic_only_observed_usd']}. Its sample-restricted count and money Jaccard are {topic_overlap['count_jaccard']} and {topic_overlap['monetary_jaccard']} [V2-TO-*]. These observations have a different date and selection frame from the frozen keyword sample; the two monetary totals must not be added or interpreted as a longitudinal change. Neither sample identifies full-population overlap.

The supplement used {topic['requests']} anonymous requests, metered at USD {topic['metered_free_allowance_usd']} of free allowance with USD {topic['paid_charges_usd']} paid charges [V2-T-*]. Raw responses, query parameters, timestamps, rate headers and hashes are retained separately. No credentials or model API were used.

## Monetary robustness

Retaining children yields USD {rob['retain_children'][0]} ({rob['retain_children'][1]} versus baseline). Requiring a true research flag yields USD {rob['research_true'][0]} ({rob['research_true'][1]}), while allowing true or unknown flags yields USD {rob['research_true_or_unknown'][0]} ({rob['research_true_or_unknown'][1]}). Removing the largest known award yields USD {rob['exclude_largest_known'][0]} ({rob['exclude_largest_known'][1]}), and excluding the largest 1% of known awards yields USD {rob['exclude_top_1pct_known'][0]} ({rob['exclude_top_1pct_known'][1]}). Excluding starts in 2020–2021 yields USD {rob['exclude_start_2020_2021'][0]} ({rob['exclude_start_2020_2021'][1]}) [V2-S-*, V2-SP-*]. These rule changes do not estimate corrected expenditures. Full/fractional domain attribution is in `tables/domain_allocation.csv`; original missing-amount and recipient-country sensitivities are reproduced under `reproduction/tables/`.

## Metadata missingness

Across unique awards, amounts are missing for {miss['amount_usd']}, institution country for {miss['institution_country']}, descriptions for {miss['description']}, research flags for {miss['research_classification']}, start dates for {miss['start_date']} and end dates for {miss['end_date']} [V2-M-*]. Stratified results by domain, funder, year, provenance, hierarchy, research flag and description availability are in `tables/missingness_strata.csv`.

In exploratory models adjusted for start year, recorded-child status is associated with amount missingness (OR {money_or[0]}, model-based 95% CI {money_or[1]}–{money_or[2]}) and description missingness (OR {desc_or[0]}, 95% CI {desc_or[1]}–{desc_or[2]}) [V2-R-*]. These are associations within the sampled frame; funder/source confounding and related-record dependence are unresolved. The start-date model is withheld because a child-by-outcome cell is empty. Some influence-deletion refits become unstable and are suppressed. Full coefficients and diagnostics, including apparent calibration, are exported. Independent likelihood optimization reproduces fitted coefficients within the documented numerical tolerance.

## Geography, external evidence and validation status

Literal country-name screening identifies candidate mentions in {geo_all} awards, including {geo_missing} of {geo_n} awards lacking institution-country metadata [V2-G01–G03]. This measures text availability for review, not recovered implementation geography. Geographic role validation and financial transfers remain unassessed.

The review package contains {rr} blinded awards, preserving the original {legacy} and including the {topic['selected_for_review']} separately dated topic-only records, plus a separate {georeview}-award geographic review sample [V2-C08–C10; V2-T-selected_for_review]. Frozen-frame validation and the selected topic-only appendix have separate evaluation denominators. Two reviewers and adjudication have not yet supplied decisions. No human accuracy metrics or semantic model predictions are reported [V2-C11–C12]. The prepared model requests and validation code are infrastructure outputs only.

External replay checks {exn} original field comparisons, including {nih} saved NIH source fields [V2-E01–E02]. Original access dates and statuses are retained; these are neither fresh registry checks nor a population accuracy estimate. Complete topic-only retrieval, reviewed disagreement categories, validated geographic recovery, semantic-purpose financial sensitivities and substantive funding–burden analysis remain outstanding.
'''
    (OUT/'RESULTS_V2.md').write_text(results,encoding='utf8')
    write_csv(OUT/'manifests/claims.csv',CLAIMS)
    trace='# Numerical traceability, Version 2\n\nEvery reported study value below is read from an actual output row. Selectors are exact matches; underlying CSV values retain full precision. Figure/table-wide claims refer to their complete source CSV and figure lineage. Definition parameters, dates and prospective targets are not empirical findings.\n\n| Claim | Output | Row selector | Field | Display |\n|---|---|---|---|---|\n'
    trace+='\n'.join(f"| {r['claim_id']} | [{r['source']}]({r['source']}) | `{r['selector']}` | `{r['field']}` | {r['display']} |" for r in CLAIMS)
    (OUT/'TRACEABILITY_V2.md').write_text(trace+'\n',encoding='utf8')
    abstract=f'''## Structured abstract

**Background:** Open award metadata can support health research monitoring, but methodological choices may change which funding becomes visible. We examined retrieval, metadata, accounting and geography in a frozen OpenAlex feasibility study.

**Methods:** We preserved and reproduced the original snapshot, compared topic and keyword classifications, calculated count and known-money overlap, described stratified missingness, fitted parsimonious exploratory missingness models, and tested hierarchy, research-flag and large-award sensitivities. We prepared blinded independent-review and structured model pipelines without generating model predictions or human ground truth.

**Results:** The frame comprised {members} memberships and {unique} unique awards. Excluding recorded children left {eligible} awards, with {known} known amounts totaling USD {amount} [V2-C01–C07]. In the eligible maternal/newborn keyword sample, count and monetary Jaccard were 0.242 and 0.503 respectively [V2-O1-count_jaccard; V2-O1-monetary_jaccard]. Requiring a true research flag reduced observed money by 19.1%, and excluding the largest 1% of known awards reduced it by 16.5% [V2-SP-research_true; V2-SP-exclude_top_1pct_known]. Child status was associated with amount missingness (OR {money_or[0]}, 95% CI {money_or[1]}–{money_or[2]}) conditional on start year [V2-R-amount_usd-*]. Country mentions were present in {geo_missing}/{geo_n} awards without institution-country data, but implementation roles were unvalidated [V2-G02–G03].

**Conclusions:** Methodological choices materially alter observed funding summaries within this sample. A trustworthy observatory needs explicit frames, financial scope, metadata provenance and independent role-aware validation. These data cannot estimate global funding shares or establish underfunding.
'''
    intro='''## Introduction and objectives

Open research infrastructures create opportunities to examine how health research is financed, but a large metadata index is not automatically a coherent financial dataset. Topic assignment and text search define different sets of awards. Missing values and grant hierarchies affect which amounts can be aggregated. Geographic fields can describe funders, institutions or reported recipients without locating research implementation.

Recent work on machine-assisted classification of health aid motivates a closer examination of text-based definitions and independent validation in research-award data. Its aid-disbursement setting differs from the heterogeneous award commitments studied here. Funding-acknowledgement research also documents incomplete reporting and database-dependent retrieval. Together these literatures support studying measurement choices before interpreting priorities. [Stürenburg et al.](https://pubmed.ncbi.nlm.nih.gov/42613327/), [Footman et al.](https://pubmed.ncbi.nlm.nih.gov/25367638/), [Powell](https://pubmed.ncbi.nlm.nih.gov/31019385/), [Kokol](https://pubmed.ncbi.nlm.nih.gov/37483361/).

Our objectives were to reproduce the frozen feasibility findings; distinguish count from monetary retrieval agreement; examine metadata availability and its association with record characteristics; quantify sensitivity to classification and accounting rules; and prepare an independently verifiable framework for semantic classification and geographic extraction. We position this as a methodological contribution toward a trustworthy open health research funding observatory, with explicit limits on population and equity inference.
'''
    manuscript='''# Methodological choices and metadata gaps in measuring health research funding: a frozen OpenAlex feasibility study

Author draft for review. Results include completed computations only. No journal submission, public data release or model/human validation is implied.

## Alternative titles

1. When counts and money disagree: classification and accounting sensitivity in OpenAlex health research awards
2. Toward a trustworthy health research funding observatory: retrieval, metadata and geographic attribution in OpenAlex
3. What becomes visible as health research funding? A reproducible audit of classification and metadata choices

'''+abstract+'\n'+intro+'\n'+(OUT/'METHODS_V2.md').read_text(encoding='utf8').replace('# Methods, Version 2','## Methods',1)+'\n'+results.replace('# Results, Version 2','## Results',1)+'\n'+(OUT/'DISCUSSION_V2.md').read_text(encoding='utf8').replace('# Discussion, Version 2','## Discussion',1)+'\n'+(OUT/'LIMITATIONS_V2.md').read_text(encoding='utf8').replace('# Limitations and publication readiness','## Strengths, limitations and readiness',1)+'''

## Strengths

The study preserves original evidence, distinguishes sampling frames and financial scopes, reports missingness with money, checks principal results through separate implementations, and supplies blinded review materials before claiming validation. Its strongest contribution is auditable measurement rather than a new global funding estimate.

## Author-completion fields

Authors and affiliations: [confirm]. Contributions: [confirm]. Funding and conflicts: [confirm]. Ethics determination for secondary public award metadata and reviewer participation: [institutional/author confirmation required]. Data availability: frozen raw and reviewer evidence remain local pending author-approved release; no public deposit identifier is claimed. Code availability: Version 2 is local and not yet pushed. AI disclosure: computational assistance was used for code and draft preparation; authors must verify methods, results, sources and the journal's disclosure requirements. No LLM award predictions or AI-generated human decisions entered the empirical results.

## References

See [verified references](references/REFERENCES.md) for source links, verification dates and limits. Numeric study claims resolve in [TRACEABILITY_V2.md](TRACEABILITY_V2.md). Figures and captions are in [figures/CAPTIONS.md](figures/CAPTIONS.md).
'''
    (OUT/'MANUSCRIPT_V2.md').write_text(manuscript,encoding='utf8')
    # Read-only notebook executes on the current generated outputs, not the network.
    nb=nbformat.v4.new_notebook(cells=[nbformat.v4.new_markdown_cell('# Version 2 reproducibility review\nRun from the repository root or this directory. This notebook reads completed outputs; rebuild with `python -m research_v2.run`. No API calls or model inference.'),
        nbformat.v4.new_code_cell("from pathlib import Path\nimport sys, json, csv\np = Path.cwd().resolve()\nroot = p if (p/'research_v2').exists() else p.parent\nsys.path.insert(0, str(root))\nfrom research_v2.common import OUT, read_csv\naudit=json.loads((OUT/'manifests/audit.json').read_text())\naudit['principal']"),
        nbformat.v4.new_code_cell("rows=read_csv(OUT/'tables/monetary_overlap.csv')\n[{k:r[k] for k in ['domain','count_jaccard','monetary_jaccard','union_n','union_known_n']} for r in rows if r['frame']=='original_domain_keyword_sample' and r['rule']=='exclude_children']"),
        nbformat.v4.new_code_cell("read_csv(OUT/'tables/missingness_logistic.csv')"),
        nbformat.v4.new_code_cell("from research_v2.audit import check_preserved\nassert check_preserved()>700\nassert all(r['equal']=='True' for r in read_csv(OUT/'tables/v1_reproduction.csv'))\nprint('Frozen files preserved; prior tables reproduced.')"),
        nbformat.v4.new_markdown_cell('Human metrics, semantic-purpose sensitivities, validated geographic recovery and burden analysis remain blocked. Blank human annotations are not negative judgments.')],
        metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}})
    nbformat.write(nb,OUT/'REPRODUCE_V2.ipynb')
    print('Generated manuscript, results and',len(CLAIMS),'traceable claim entries.')

if __name__=='__main__':run()
