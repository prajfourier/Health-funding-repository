# Methodological choices and metadata gaps in measuring health research funding: a frozen OpenAlex feasibility study

Author draft for review. Results include completed computations only. No journal submission, public data release or model/human validation is implied.

## Alternative titles

1. When counts and money disagree: classification and accounting sensitivity in OpenAlex health research awards
2. Toward a trustworthy health research funding observatory: retrieval, metadata and geographic attribution in OpenAlex
3. What becomes visible as health research funding? A reproducible audit of classification and metadata choices

## Structured abstract

**Background:** Open award metadata can support health research monitoring, but methodological choices may change which funding becomes visible. We examined retrieval, metadata, accounting and geography in a frozen OpenAlex feasibility study.

**Methods:** We preserved and reproduced the original snapshot, compared topic and keyword classifications, calculated count and known-money overlap, described stratified missingness, fitted parsimonious exploratory missingness models, and tested hierarchy, research-flag and large-award sensitivities. We prepared blinded independent-review and structured model pipelines without generating model predictions or human ground truth.

**Results:** The frame comprised 600 memberships and 580 unique awards. Excluding recorded children left 531 awards, with 484 known amounts totaling USD 507,639,041.95 [V2-C01–C07]. In the eligible maternal/newborn keyword sample, count and monetary Jaccard were 0.242 and 0.503 respectively [V2-O1-count_jaccard; V2-O1-monetary_jaccard]. Requiring a true research flag reduced observed money by 19.1%, and excluding the largest 1% of known awards reduced it by 16.5% [V2-SP-research_true; V2-SP-exclude_top_1pct_known]. Child status was associated with amount missingness (OR 4.99, 95% CI 2.56–9.74) conditional on start year [V2-R-amount_usd-*]. Country mentions were present in 11/99 awards without institution-country data, but implementation roles were unvalidated [V2-G02–G03].

**Conclusions:** Methodological choices materially alter observed funding summaries within this sample. A trustworthy observatory needs explicit frames, financial scope, metadata provenance and independent role-aware validation. These data cannot estimate global funding shares or establish underfunding.

## Introduction and objectives

Open research infrastructures create opportunities to examine how health research is financed, but a large metadata index is not automatically a coherent financial dataset. Topic assignment and text search define different sets of awards. Missing values and grant hierarchies affect which amounts can be aggregated. Geographic fields can describe funders, institutions or reported recipients without locating research implementation.

Recent work on machine-assisted classification of health aid motivates a closer examination of text-based definitions and independent validation in research-award data. Its aid-disbursement setting differs from the heterogeneous award commitments studied here. Funding-acknowledgement research also documents incomplete reporting and database-dependent retrieval. Together these literatures support studying measurement choices before interpreting priorities. [Stürenburg et al.](https://pubmed.ncbi.nlm.nih.gov/42613327/), [Footman et al.](https://pubmed.ncbi.nlm.nih.gov/25367638/), [Powell](https://pubmed.ncbi.nlm.nih.gov/31019385/), [Kokol](https://pubmed.ncbi.nlm.nih.gov/37483361/).

Our objectives were to reproduce the frozen feasibility findings; distinguish count from monetary retrieval agreement; examine metadata availability and its association with record characteristics; quantify sensitivity to classification and accounting rules; and prepare an independently verifiable framework for semantic classification and geographic extraction. We position this as a methodological contribution toward a trustworthy open health research funding observatory, with explicit limits on population and equity inference.

## Methods

## Design, objectives and scope

This retrospective methodological study asks how retrieval definitions, incomplete metadata, financial eligibility rules and geographic roles affect the visibility of health research funding in OpenAlex. The primary estimand is sensitivity within the frozen feasibility frame, not the global allocation of research funding. The analysis plan was written after examining existing results and before the new analyses; it is not a preregistered confirmatory study. We distinguish completed computation from prepared model/annotation workflows throughout.

The six domains are maternal/newborn health, HIV/AIDS, tuberculosis, malaria, cancer and mental health. Their operational definitions are in `CLASSIFICATION_RUBRIC.md`; the original ICD-informed topic crosswalk is provisional. Research relevance and award purpose are separate dimensions. Prevention, mechanisms, capacity support and implementation research may not map one-to-one to disease burden causes. Domain-expert approval is still required, especially for neonatal age boundaries, benign versus malignant neoplasms and substance-use inclusion.

## Snapshot, integrity and preservation

We use the original December 27, 2026 acquisition, restricted in its queries to award start years 2015–2025. The frame consists of separate seeded keyword samples for each domain, deduplicated by OpenAlex award identifier. The preserved input deposit resides at `output/evidence-v2/openalex-pilot-v1/`. Its acquisition manifest, raw responses and topic crosswalk are read without modification. Every deposit file is checked against the deposit checksum list; every manifest response is independently hashed. The earlier manuscript analysis is rerun with all output directories redirected to `research_v2/reproduction/`, and parsed CSV values are compared against the preserved tables. Lineage path changes are ignored, but all scientific fields must agree. A preservation manifest checks prior files after analysis. The original maternal-health pilot is a separate historical dataset, not merged with this frame.

Version 1 includes the earlier `reports/v2/` extension and `manuscript/` package. The present request's Version 2 is isolated under `research_v2/`, avoiding ambiguous overwrites of those directories. The principal analyses use only frozen records. A separately dated anonymous topic-sample supplement is retained under `research_v2/new_acquisition/`; it is never substituted for frozen inputs or pooled with their monetary totals. Cached single-result count responses from the original acquisition remain a separate convenience appendix.

## Classification definitions and agreement

Primary-topic classification uses the original crosswalk's topic IDs against `primary_topic.id`. Any-topic classification uses a nonempty intersection between crosswalk IDs and the award's `topics`. Historical keyword retrieval membership means the ID was returned in that domain's original sample. Failure to appear in a sample does not mean failure to match its population query.

We additionally apply documented case-insensitive, word-boundary regular expressions to the concatenated title and description across the deduplicated union. These deliberately literal local keyword classifiers are distinct from the OpenAlex search engine: they do not emulate stemming, indexing or semantic retrieval. They preserve ambiguous matches such as AIDS and depression for later review rather than silently claiming semantic accuracy. Regex definitions are stored in `config/keywords.json`. Topic and local keyword comparisons across the union use a common observed frame and report binary contingency cells, raw agreement and Jaccard. They do not estimate accuracy against human truth.

For the original keyword frame, let A be awards assigned any eligible topic and K be all IDs in that sampled frame. Count Jaccard is |A intersection K| / |A union K|. Since A is restricted to the sampled K, topic-only retrieval outside K is unobserved. The corresponding table explicitly records this restriction. We separately report local-classifier-only categories across the broader union; those are not population topic-only retrieval. Nonsimultaneous aggregate count-query proxies are preserved in the V1 reproduction but never converted into monetary overlap.

## Financial accounting and sensitivity

Amounts are OpenAlex's recorded nominal `amount_usd`, not verified expenditures, annual flows or inflation-adjusted resources. The conservative baseline excludes every award with a recorded parent, even when the parent is absent from the frame. Retaining children is a sensitivity analysis. The difference is not assumed to be double counting because component-level and parent-level financial relationships have not been adjudicated. Distinct award IDs can still refer to related grants, renewals, annual awards or shared funder identifiers.

Monetary Jaccard sums known recorded USD for the intersection and divides by the known USD sum for the union after the same hierarchy and eligibility rule. Unknown amounts contribute no observed weight but are counted and reported separately. A recorded zero remains known. The ratio is undefined when the union's known sum is zero or no amount is known; negative weights are refused. A lack of known intersection amounts gives zero observed intersection weight only when the union has positive known money. This is a known-money agreement statistic, not a correction for missing amounts.

Sensitivities retain children; require a true research flag; retain true or unknown research flags; exclude the single largest known award; exclude the largest ceiling(0.01 × number known) awards; and exclude awards starting in 2020–2021. Largest-award ties are resolved by ID for determinism. Each contrast starts from the same nonchild baseline. Date exclusions use award start year and do not imply the timing of expenditure. Missing amounts remain missing. Prior hypothetical zero, half-median, median and twice-median missing-amount scenarios are reproduced and labeled assumptions, never imputation-based estimates or finite upper bounds.

Full domain attribution counts an eligible award in each observed sample membership. Fractional attribution splits its observed amount equally across those memberships; this conserves total observed money but does not establish the true disease allocation of multidisciplinary awards. Prior full/fractional recipient-country and income results are reproduced using their fixed FY2027 mapping. Equal geographic splits are allocation assumptions, not documented transfers or historical income classifications. Semantic research-support eligibility and uncertainty-label sensitivities remain pending model/human decisions.

## Metadata availability and exploratory regression

Missingness is reported for amount, reported recipient-country field, recipient-institution country, recipient institution, description, research flag, primary topic, start date and end date. Nulls, empty strings and empty containers are missing. False research flags and zero amounts are observed. Descriptive comparisons cover domain, funder, start year, provenance, research flag, recorded parent status and description availability. Domain groups overlap; inferential tests treating domain samples as independent populations are inappropriate.

Exploratory binomial-logit models use one record per unique award, with each missingness indicator as outcome, centered start year and recorded-child status as predictors. No outcome is imputed. Records lacking predictors are excluded and counted. We require both outcome classes, full column rank, no empty child-by-outcome cell, and a minimum of ten minority outcomes per fitted parameter as a conservative operational screening rule, not a guarantee of reliable estimation. Fits with nonconvergence, extreme coefficients or poor information-matrix conditioning are withheld. Logistic regression is implemented with statsmodels GLM; Wald odds-ratio intervals are model-based and conditional on the observed frame. They are not design-based confidence intervals for global metadata completeness.

Diagnostics include iterations, score residual, condition number, deviance, AIC, Brier score, apparent AUC, five equal-sized predicted-risk calibration bins, leverage and Cook's distance. High-influence deletion is diagnostic only; refits that become separated are explicitly suppressed. Apparent discrimination is not out-of-sample validation. These parsimonious models do not control funder/source heterogeneity, and parent/component clusters can violate independence. Associations must not be interpreted causally. No multiple-comparison claims are made. Coefficients are independently checked using a separate SciPy likelihood optimizer. Model extensions with funder/source effects need a larger, less sparse frame and prespecified covariate handling.

## Human validation design and evaluation

The original review IDs are preserved exactly. Conditional on that fixed set, they form a certainty stratum. The remaining unique awards are partitioned by the first matching domain in the fixed domain order and primary-topic/keyword, secondary-topic/keyword or keyword-only status. A balanced capped allocation is determined before seeded simple random sampling within strata. The coordinator key records stratum population N, sample n, inclusion probability n/N and inverse-probability weight N/n. The certainty-stratum weight is one. This design supports conditional inference to the frozen union only; it does not repair the original convenience sampling into a global probability sample.

Reviewers receive different copies of the same blinded text and blank decisions, with no model labels, retrieval strata or funding amounts. They make separate multilabel relevance, purpose, uncertainty and evidence decisions. An independent second review precedes adjudication; original judgments are retained. A separate geographic sample stratifies on institution-country availability, with its own sampling key. Long text is split into consecutive worksheet parts without truncating content. Exact source text can be reconstructed by concatenation.

On December 31, an additional seeded any-topic maternal/newborn sample was acquired anonymously. Keyword membership was checked against every returned ID using two complete ID-bounded keyword queries. This identifies topic-only records within that sampled frame, not a complete population. Thirty distinct topic-only candidates outside the frozen frame were selected by deterministic hash ordering and mixed into the blinded review order. Their validation is descriptive for the selected appendix only, with unit weights; it is not extrapolated to all topic-only records. The main stratified evaluation and this appendix have separate denominators and are never pooled. Sequential query timestamps and hashes are retained to expose possible temporal drift. Topic-sample count and monetary overlap are reported separately with identical eligibility rules.

The evaluation module requires actual human identity, date, independence declaration and completed adjudication. It refuses empty, AI-derived or uncertain reference labels. Unresolved/nonresponse records must be resolved or require an explicitly revised assessable-frame estimand; they are not silently scored as negative. Weighted confusion counts generate domain precision, recall, F1, micro metrics and macro F1. Undefined metrics remain undefined. Approximate intervals use a delete-one stratified jackknife with finite-population correction; certainty strata contribute no sampling variance conditional on this design. Boundary/zero-variance intervals are flagged. Agreement is computed from independent pre-adjudication labels, including raw agreement, domain Cohen's kappa, exact multilabel agreement and sample Jaccard. Empty-empty label sets have Jaccard one by documented convention. No human-validation metrics have been produced in this package.

## Model-assisted annotation and geographic extraction

The prepared pipeline requires a specified model name/version, prompt variant, schema, parameters and endpoint. It records input/prompt/schema hashes, raw responses, model identifiers, timestamps and execution durations. Two prompts apply the same rubric with different instruction order. Outputs include all disease decisions, exact evidence, uncertainty, purpose and geographic roles. JSON schema checks, exact-substring evidence validation, exclusive-label consistency and ISO-country checks reject malformed output. A structurally valid output is still unvalidated model evidence; exact quotes do not prove entailment.

Geographic roles separate lead recipient, collaborators, implementation, beneficiaries, explicit financial recipients and ambiguous locations. Unresolved regions retain null country codes. Financial-recipient claims cannot be inferred from country mentions. A separate literal country-name screen identifies candidates for future manual assessment; it deliberately omits ambiguous aliases and is incomplete. Its candidate coverage cannot be described as recovered implementation geography. Model-to-metadata comparisons are implemented but not executed without real model outputs. The user authorized preparation with no paid calls, so execution is disabled. No model predictions or model-performance claims are reported.

## External validation, burden integration and reproducibility

Existing dated source observations are replayed against frozen records and saved NIH response fields. Source URLs, access dates, original values, external values and unresolved status remain intact. Replay verifies consistency with saved evidence; it is not a fresh registry audit. Purposive comparisons cannot estimate overall accuracy. Normalization, project/component scope, currency and temporal basis must be reconciled before diagnosing a discrepancy. A prospective ledger permits additional NIH RePORTER, UKRI and CORDIS cases after source review.

The future burden module provides candidate six-domain crosswalks to GBD and WHO categories but leaves edition-specific cause IDs and expert approval blank. World Bank population/income versions must be matched to the geographic and temporal frame. Execution is blocked until bounded-population completeness, geographic validity, aligned financial periods, adequate amount coverage and nonoverlapping allocation are documented. Funding per DALY/per capita and rank comparisons are descriptive alignment indicators, not normative adequacy measures. No substantive burden analysis is run on either the equal-size keyword samples or the additional topic sample.

All numerical study claims link to CSV outputs, selectors and hashes in `TRACEABILITY_V2.md` and `manifests/claims.csv`. Figures derive from those CSVs. Independent SQL reconstruction checks financial totals and overlap; separate likelihood optimization checks fitted coefficients. Automated tests distinguish fixture-only synthetic examples from actual frozen-data analysis. Private record-level data and reviewer files remain locally ignored, and no repository publication occurs.

## Results

## Reproduction and analytical frame

The preserved frame contains 600 domain memberships and 580 unique awards. Excluding 49 records with reported parents leaves 531 awards, comprising 484 known and 47 missing amounts. The known-only nominal baseline is USD 507,639,041.95 [V2-C01–C07]. Snapshot integrity and all prior manuscript tables passed reproduction checks (`manifests/audit.json`; `tables/v1_reproduction.csv`). A separate SQL implementation confirms the financial totals and exact overlap (`manifests/independent_verification.json`).

## Monetary versus record agreement

The following comparisons use identical nonchild eligibility within each original keyword sample. The topic-only population outside these frames is unobserved. Count and known-money agreement differ materially; maternal/newborn agreement is particularly sensitive to weighting. These are descriptive agreements, not classification accuracy or full-population retrieval overlap [V2-O*].

| Domain | Eligible K | Intersection | Keyword only | Count J | Known-money J | Known union amount (USD) | Known amounts / eligible |
|---|---:|---:|---:|---:|---:|---:|---:|
| Maternal/newborn | 95 | 23 | 72 | 0.242 | 0.503 | 105,109,237.70 | 88/95 |
| HIV/AIDS | 79 | 50 | 29 | 0.633 | 0.605 | 66,136,625.06 | 75/79 |
| Tuberculosis | 90 | 71 | 19 | 0.789 | 0.890 | 122,470,050.61 | 84/90 |
| Malaria | 95 | 67 | 28 | 0.705 | 0.796 | 97,983,896.86 | 89/95 |
| Cancer | 91 | 55 | 36 | 0.604 | 0.578 | 74,830,618.25 | 79/91 |
| Mental health | 100 | 26 | 74 | 0.260 | 0.150 | 63,279,968.64 | 86/100 |

Source: `tables/monetary_overlap.csv`, `frame=original_domain_keyword_sample`, `rule=exclude_children`. Missing amounts remain in count denominators and are absent from observed monetary weights. `tables/classifier_agreement.csv` separately compares primary-topic, any-topic and literal local keyword classifiers across the full observed union; local text positives must not be relabeled as API query membership.

## Separately dated topic-only supplement

A December 31 maternal/newborn any-topic sample contained 200 awards. Complete keyword checks within those sampled IDs found 97 matches and 103 topic-only candidates. Of the latter, 30 distinct records were selected for the blinded validation appendix [V2-T-*]. After excluding children, the separate topic frame contains 181 awards, including 88 topic-only awards, of which 79 have known amounts totaling USD 50,114,631.37. Its sample-restricted count and money Jaccard are 0.514 and 0.854 [V2-TO-*]. These observations have a different date and selection frame from the frozen keyword sample; the two monetary totals must not be added or interpreted as a longitudinal change. Neither sample identifies full-population overlap.

The supplement used 3 anonymous requests, metered at USD 0.0021 of free allowance with USD 0 paid charges [V2-T-*]. Raw responses, query parameters, timestamps, rate headers and hashes are retained separately. No credentials or model API were used.

## Monetary robustness

Retaining children yields USD 521,040,733.80 (+2.6% versus baseline). Requiring a true research flag yields USD 410,906,124.53 (-19.1%), while allowing true or unknown flags yields USD 441,561,861.49 (-13.0%). Removing the largest known award yields USD 470,732,706.95 (-7.3%), and excluding the largest 1% of known awards yields USD 424,129,137.95 (-16.5%). Excluding starts in 2020–2021 yields USD 432,201,491.33 (-14.9%) [V2-S-*, V2-SP-*]. These rule changes do not estimate corrected expenditures. Full/fractional domain attribution is in `tables/domain_allocation.csv`; original missing-amount and recipient-country sensitivities are reproduced under `reproduction/tables/`.

## Metadata missingness

Across unique awards, amounts are missing for 63, institution country for 99, descriptions for 74, research flags for 53, start dates for 33 and end dates for 91 [V2-M-*]. Stratified results by domain, funder, year, provenance, hierarchy, research flag and description availability are in `tables/missingness_strata.csv`.

In exploratory models adjusted for start year, recorded-child status is associated with amount missingness (OR 4.99, model-based 95% CI 2.56–9.74) and description missingness (OR 31.54, 95% CI 15.66–63.54) [V2-R-*]. These are associations within the sampled frame; funder/source confounding and related-record dependence are unresolved. The start-date model is withheld because a child-by-outcome cell is empty. Some influence-deletion refits become unstable and are suppressed. Full coefficients and diagnostics, including apparent calibration, are exported. Independent likelihood optimization reproduces fitted coefficients within the documented numerical tolerance.

## Geography, external evidence and validation status

Literal country-name screening identifies candidate mentions in 112 awards, including 11 of 99 awards lacking institution-country metadata [V2-G01–G03]. This measures text availability for review, not recovered implementation geography. Geographic role validation and financial transfers remain unassessed.

The review package contains 270 blinded awards, preserving the original 90 and including the 30 separately dated topic-only records, plus a separate 100-award geographic review sample [V2-C08–C10; V2-T-selected_for_review]. Frozen-frame validation and the selected topic-only appendix have separate evaluation denominators. Two reviewers and adjudication have not yet supplied decisions. No human accuracy metrics or semantic model predictions are reported [V2-C11–C12]. The prepared model requests and validation code are infrastructure outputs only.

External replay checks 29 original field comparisons, including 8 saved NIH source fields [V2-E01–E02]. Original access dates and statuses are retained; these are neither fresh registry checks nor a population accuracy estimate. Complete topic-only retrieval, reviewed disagreement categories, validated geographic recovery, semantic-purpose financial sensitivities and substantive funding–burden analysis remain outstanding.

## Discussion

The completed analysis supports a methodological contribution: health research funding becomes visible through a chain of retrieval, classification, metadata recording and accounting decisions. Differences at any link can alter the apparent landscape before a substantive funding comparison is attempted. The contribution is therefore an auditable separation of these decisions and their empirical consequences within a frozen feasibility frame.

Count agreement and monetary agreement answer different questions. An overlap dominated by fewer large awards can retain substantially more observed money than its record count suggests. Conversely, broad agreement on many small awards can conceal disagreement over a small set of financially influential records. Monetary Jaccard provides a useful complement to count Jaccard when accompanied by known/missing denominators and identical eligibility rules. It does not solve incomplete retrieval or informative missing amounts. The present keyword-restricted comparisons should motivate complete bounded retrieval, especially for maternal/newborn health and tuberculosis, rather than be extrapolated into global similarity estimates.

The study was inspired by Stürenburg and colleagues' use of text classification to examine development assistance and disease burden. Their work concerns aid disbursements, whereas the present data record research awards with heterogeneous financial scopes. The transferable ideas are explicit disease definitions, multilabel text assessment, independent reference annotation and sensitivity to classification choices. A funding–burden analysis requires its own defensible financial and geographic frame; the availability of a reusable classifier does not supply that frame. [Stürenburg et al., 2026](https://pubmed.ncbi.nlm.nih.gov/42613327/).

Earlier maternal-health mapping demonstrates the value of examining funding acknowledgements while also identifying incomplete reporting. Grant-number comparisons show that formatting and indexing differences can make different databases return different publication sets. A later comparison of funding information in medical-journal records likewise finds discrepancies between databases. These studies concern publication-linked information rather than direct award commitments, but they reinforce the need to audit the measurement system before interpreting apparent research priorities. [Footman et al., 2014](https://pubmed.ncbi.nlm.nih.gov/25367638/); [Powell, 2019](https://pubmed.ncbi.nlm.nih.gov/31019385/); [Kokol, 2023](https://pubmed.ncbi.nlm.nih.gov/37483361/).

Missingness is not merely a cosmetic obstacle. If hierarchical records, sources or funders differ in amount or text availability, complete-case summaries selectively represent the records easiest to describe. The exploratory child-status associations do not identify a mechanism and may reflect source practices. They nevertheless justify publishing stratified completeness beside every financial summary and keeping missingness diagnostics separate from substantive funding conclusions. More complex adjustment is not automatically better: small or nearly deterministic categories can make a conventional logistic model misleading. The withheld start-date model and unstable influence-deletion refits illustrate why failure reporting is part of reproducibility.

Geographic attribution is an especially consequential source of potential overinterpretation. A funder's country, a recipient institution's headquarters, a collaborator's address, a study implementation site and a beneficiary population describe different relationships. A country mentioned in an award description may reflect background burden rather than an activity or transfer. The lexical screen demonstrates only that some missing geographic fields have text worth reviewing. The prepared role-aware extraction and independent annotation workflow could establish recoverability later, but no such validation is claimed here. OpenAlex's documentation itself distinguishes evidence bases in recipient-country fields, which should be retained rather than collapsed into a single interpretation. [OpenAlex award documentation](https://help.openalex.org/data/awards/).

For research funders, the practical priorities are persistent grant identifiers, explicit parent/component relationships, clear financial basis and period, useful descriptions, and structured geographic roles. For OpenAlex, retaining provenance and uncertainty at field level could make comparisons more transparent. For metascience, the study offers a reproducible way to distinguish retrieval disagreement from adjudicated error, and observed financial sensitivity from inferential uncertainty. These distinctions should be preserved in any future observatory interface.

For LMIC research equity, methodological caution is substantively necessary. Institution-based attribution can conceal implementation partnerships or in-country research, while undifferentiated text mentions can overstate local activity or transfers. Neither a missing recipient link nor zero observed awards in a small sample establishes absence of funding. Equity analyses should incorporate validated implementation roles, grant partnerships and local expertise, with explicit denominators and missingness. Disease burden can guide exploratory comparison but cannot alone define an ethically sufficient allocation; research costs, tractability, prevention and cross-disease benefits also matter.

The strongest next empirical contribution would combine a complete, narrowly bounded award population with independent human annotation and field-level registry verification. This would permit exact monetary overlap outside the keyword samples, meaningful within-frame recall, reviewed disagreement categories and a defensible test of geographic recovery. The current package supplies the computational and annotation infrastructure for that extension without presenting those future results as completed evidence.

## Strengths, limitations and readiness

- **Sampling:** equal-size domain keyword samples overlap and are not representative of global funding. Their union does not define complete any-topic or keyword populations. Exact local overlap and historical count-query proxies concern different frames.
- **Taxonomy:** narrow provisional topic crosswalks and literal local keywords can omit relevant awards or retain incidental terms. Expert rubric approval and independently adjudicated truth are absent. Multidomain allocation is a model, not a verified spending breakdown.
- **Validation:** reviewer exports are prepared, not reviewed. No LLM labels, human precision/recall/F1, adjudicated error rates or validated geographic recovery have been produced. The expanded probability design estimates conditional finite-frame performance only.
- **Money:** recorded nominal commitments differ from actual or annual expenditure. Amounts and currency conversions are not globally reconciled against registries. Missing money is not zero and can bias known-only ratios in either direction. Largest-award exclusions are sensitivities, not corrections.
- **Hierarchy:** recorded-parent exclusion can remove legitimate components whose parent is not sampled, and may miss unrecorded hierarchy. Sensitivity differences are not proven double counting. Parent/component/funder clusters can also limit model independence assumptions.
- **Regression:** explanatory models are exploratory, use a deliberately small covariate set and do not control source/funder heterogeneity. Wald intervals are conditional model-based intervals, not population sampling uncertainty. Sparse/separated models or influence refits are withheld. Apparent calibration/discrimination can be optimistic; there is no external model validation.
- **Geography:** institutional location and explicit recipient-country metadata differ from implementation and beneficiaries. Lexical candidate mentions are incomplete and unvalidated, with ambiguous names deliberately omitted. Neither a mention nor equal fractional allocation establishes a financial transfer.
- **Time and external evidence:** the frozen snapshot is a dated observation. Current API documentation does not change its values. Replayed external observations retain their original dates and are not fresh checks. Purposive registry comparisons do not establish population accuracy. Fixed income-group attribution is not historical classification.
- **Burden:** no adequate complete funding/geographic frame exists for substantive funding–burden analysis. Candidate crosswalks need edition-specific cause IDs and expert review; broad maternal and mental-health research concepts can cross burden categories.
- **Execution:** no paid API calls were made. A separately dated topic supplement used three anonymous research-data requests; exact free-allowance metering is recorded in its manifest. Bibliographic/documentation browsing was performed separately. Model endpoint execution and complete-population ingestion are tested at their validation boundaries but not end-to-end against an authorized live provider. Worksheet exports were structurally checked and rendered; native Excel interaction is not verified.

## Prioritized readiness assessment

1. **Ready for substantive author review:** the frozen-frame methods/results draft, reproducible money and missingness analyses, claim-level traceability, figures and blinded review design.
2. **Required before presenting a validated classifier or geographic extractor:** two independent reviewers, completed adjudication, and an authorized free/local model if desired. The topic-only supplement is available for review, but broader population validation needs complete retrieval. The current package must not be titled or described as an empirically validated LLM study.
3. **Strongly recommended before submission:** expert taxonomy approval, blinded review completion, a focused registry comparison of high-value/hierarchical awards, and statistical review of conditional sample inference and source confounding. Confirm authorship, affiliations, funding, conflicts, ethics determination and journal AI-disclosure requirements.
4. **Required before global equity or burden claims:** complete bounded populations, defensible financial scope and geographic attribution, adequate amount coverage, approved burden crosswalks and matched external data. These are not minor editorial gaps.

The package supports a strengthened descriptive methods/metadata paper. It is not submission-ready as a global funding census or a validated machine-learning performance study.


## Strengths

The study preserves original evidence, distinguishes sampling frames and financial scopes, reports missingness with money, checks principal results through separate implementations, and supplies blinded review materials before claiming validation. Its strongest contribution is auditable measurement rather than a new global funding estimate.

## Author-completion fields

Authors and affiliations: [confirm]. Contributions: [confirm]. Funding and conflicts: [confirm]. Ethics determination for secondary public award metadata and reviewer participation: [institutional/author confirmation required]. Data availability: frozen raw and reviewer evidence remain local pending author-approved release; no public deposit identifier is claimed. Code availability: Version 2 is local and not yet pushed. AI disclosure: computational assistance was used for code and draft preparation; authors must verify methods, results, sources and the journal's disclosure requirements. No LLM award predictions or AI-generated human decisions entered the empirical results.

## References

See [verified references](references/REFERENCES.md) for source links, verification dates and limits. Numeric study claims resolve in [TRACEABILITY_V2.md](TRACEABILITY_V2.md). Figures and captions are in [figures/CAPTIONS.md](figures/CAPTIONS.md).
