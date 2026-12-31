# Research audit, Version 2

Audit date: 2026-12-31. This checkout is a directory export without `.git`. New work is isolated in `research_v2/`; no publication or push is authorized. Existing `reports/v2` is an older extension and is treated, together with `manuscript/`, as preserved Version 1 for this request.

## Verified inputs and reproduction

The original frozen six-domain dataset is available at `output/evidence-v2/openalex-pilot-v1/data/landscape/`. No restoration over existing files was needed. Its 145 deposit entries and 141 acquisition response hashes pass. The acquisition manifest and crosswalk agree with the previous manuscript's input hashes. All 16 existing manuscript tables reproduce from frozen records (input path differences alone are ignored in the lineage comparison).

An independent reconstruction confirms 600 domain memberships, 580 unique awards, 49 recorded child awards excluded, 531 eligible awards, 484 known USD amounts, 47 missing amounts, and USD 507,639,041.95 observed nominal commitments. Evidence: `manifests/audit.json`, `tables/v1_reproduction.csv`, `manifests/input_lineage.csv`. A hash lock covers 742 original files and is checked again at completion.

## Existing strengths

`landscape/` includes cached acquisition, normalization, sample summaries, source observations, count-query sensitivity and geographic allocation. `manuscript/analysis.py` already implements primary/any-topic contrasts within keyword samples, hierarchy and research-flag sensitivities, descriptive completeness by domain/funder/year/provenance, missing-amount scenarios and full/fractional recipient-income attribution. Notebooks and tests cover earlier stages. Previous external evidence is dated and can be replayed without claiming a new registry check.

## Gaps and weaknesses

1. The six equal-size keyword samples do not support global disease funding shares, population recall, national implementation funding, or population monetary overlap. Cached count-query responses contain only a small convenience appendix, not complete topic-only membership.
2. The existing 90-review export exposes retrieval strata and proposed labels. No independent human decisions are completed. Its balanced deterministic selection lacks a probability design usable for population inference.
3. Topic crosswalks are provisional and narrow. Keyword retrieval is an observed API sampling event, whereas local text matching is a distinct classifier. Absence from a domain's 100-record sample does not imply failure of that domain's keyword query.
4. Parent exclusion is a conservative rule, not proof of duplicate financial accounting. Sources may report project totals, components or annual amounts. Nominal normalized USD is not inflation-adjusted expenditure.
5. Missingness models, monetary Jaccard, structured semantic classification, role-aware geographic extraction and blinded review infrastructure are absent.
6. Recipient fields do not identify implementation or monetary transfers. External comparisons are purposive, sometimes scope-mismatched, and cannot establish database-wide accuracy.

## Implementation decision

Complete record-based analyses on the frozen sample first. Expand review to a probability sample of the remaining frozen frame while preserving the original 90 as a separate certainty stratum for conditional finite-frame evaluation. Keep non-sample cached records separate. Implement model execution, validation and acquisition gates without paid calls. Author results only after computations and checks. Log dependencies and leave blocked analyses explicit.
