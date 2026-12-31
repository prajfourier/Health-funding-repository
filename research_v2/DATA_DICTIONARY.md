# Data dictionary and analytical units

All CSVs use UTF-8 and a single header row. Empty numeric cells mean undefined, unavailable or no known amounts as specified below, never an implicit zero. JSON retains `null`; true/false fields retain their meaning. Original raw JSON and award descriptions are unchanged. `data_dictionary.csv` enumerates output-table columns, their units and meanings.

## Frames and units

| Frame | Unit and interpretation |
|---|---|
| `original_domain_keyword_sample` | One award ID in a particular domain's original keyword sample. Domain memberships overlap. Any-topic labels are evaluated inside this restricted frame. Topic-only retrieval outside it is unobserved. |
| `580_award_union_local_classifiers` | One unique frozen award. Primary/any-topic and local regex labels are evaluated on a common observed union. Local text keywords are not API search membership. |
| `separate_20261231_any_topic_sample` | One award in the separately acquired maternal/newborn any-topic sample, with API keyword membership checked within all returned IDs. Does not observe keyword-only records outside this frame. |
| `frozen_union_580` review | Conditional fixed original review stratum plus stratified probability sample of the remaining frozen frame. Weight is N/n. |
| `topic_only_appendix_30` review | Selected newly acquired topic-only records. Unit weights and descriptive results only. Never pooled with frozen-frame estimates. |

## Core analytical tables

`monetary_overlap.csv` and `topic_sample_overlap.csv`: exact ID intersection, topic-only, keyword-only and union categories after the named eligibility rule. Each category has `n`, `known_n`, `missing_n`, `known_fraction` and `observed_usd`. `observed_usd` is the sum of known nominal recorded USD commitments; an empty/all-missing group has no observed sum (blank). `count_jaccard` uses all category records. `monetary_jaccard` uses only known weights and is undefined if the union's known sum is absent or zero. A group with no known intersection money has zero observed numerator when a positive union sum exists. Negative money weights are refused. `topic_only_observability` and `frame` must accompany interpretation; a structural empty cell is not evidence of zero population retrieval.

`classifier_agreement.csv`: four contingency cells for each method pair/domain across the frozen union. `raw_agreement` includes joint negatives; Jaccard excludes them. Neither is human accuracy.

`missingness_strata.csv`: `n` is the group denominator; `missing_n + available_n = n`. `missing_fraction` is missing/n. Groups by disease domain overlap. Other dimensions identify source/funder/year/flag/hierarchy/text availability. Recipient-country and institution-country fields remain separate. `research_classification=False` is present. Missing descriptions remain missing, not generated summaries.

`missingness_logistic.csv`: outcome is a missingness indicator; `log_odds`, `se`, `odds_ratio` and `ci95_lower/upper` are model-based GLM estimates. Year is centered at 2020 and its odds ratio is per year. Child-status reference is no recorded parent. Intercept represents the reference status in 2020. `regression_diagnostics.csv` records every attempted outcome, including withheld fits; `regression_calibration.csv` records five ordered, equal-sized apparent-risk bins. Influence record IDs remain private.

`robustness.csv`: each row changes one eligibility or exclusion rule within its domain/unique frame. `n`, `known_n`, `missing_n`, `known_fraction`, `observed_usd`; `difference_usd` and `relative_change` compare to that domain's nonchild baseline. Removing the top 1% uses the ceiling of 1% of known-amount awards, sorted descending by amount then ID.

`domain_allocation.csv`: full money counts each observed domain membership. Fractional money divides by observed sample-membership multiplicity. The fractional sum conserves the unique baseline, but neither field establishes disease-specific spending shares.

`geographic_coverage.csv`: candidate country mentions are literal lexical matches, with no geographic-role assignment. `validated_implementation_recovery_n` is blank because it has not been assessed; it must not be converted to zero. Country identifiers use pycountry's ISO alpha-2 reference and explicit aliases. Lexical exceptions and aliases are in `config/country_aliases.json`.

`review_design.csv`: `N`, `n`, inclusion probability and weight for each coordinator stratum. Main-frame weights sum to the frozen frame size when applied to selected records. The topic-only appendix's unit weights describe only its selected records. `topic_supplement_counts.csv` distinguishes actual anonymous request count, metered free-allowance usage and paid charges.

`cohort_flow.csv`, `external_replay_counts.csv`, `external_replay_status.csv`, `v1_reproduction.csv`: scalar denominator/status controls. External observations are dated replay evidence, not new verification. `reproduction/tables/` retains prior table semantics, described in the original `manuscript/supplement/DATA_DICTIONARY.md`.

## Private machine-readable datasets

`awards_frozen.json`: unchanged source award payloads for unique frozen IDs. `classification_memberships.csv`: one award-domain pair, original sample membership, primary/any-topic/local-regex decisions and eligibility. `review_key.csv`: blinded ID to actual award ID, frame, stratum, N/n, selection weight and original-review indicator. Never distribute it to independent reviewers. `blinded_awards.csv/json` contain only pseudonymous ID, supplied title and description.

Reviewer CSVs hold independent disease decisions, purpose, evidence, uncertainty, taxonomy, reviewer identity/date, human-independence declaration and adjudication status. Blank means not reviewed. `uncertain` means reviewed but unresolved. `Geographic decisions` worksheet allows multiple rows per ID for role/place/code/evidence/status and reviewer identity. `no_location` is an explicit completed manual outcome; an empty row is unreviewed. Repeated locations across roles require separate evidence.

`model_requests_*.json`: input content, hashes, prompt/schema versions and preparation status; no predictions are contained in prepared requests. Execution, if later authorized, writes private immutable per-run records with requested/returned models, dates, raw provider output and validated structured content. Schemas and operational decisions are documented in `CLASSIFICATION_RUBRIC.md`.

## Prospective data

`burden_input_template.csv` requires matched domain/country/period funding, DALY counts and population counts with source edition/URL and income group. Burden cause IDs, editions and approval remain blank in the draft crosswalk. Gates block substantive use with present samples. `populations.py` requires separately acquired complete pages, hashes, bounded queries and stable counts; it rejects duplicate/drifting/incomplete membership.
