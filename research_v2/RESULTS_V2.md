# Results, Version 2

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
