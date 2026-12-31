# Numerical traceability, Version 2

Every reported study value below is read from an actual output row. Selectors are exact matches; underlying CSV values retain full precision. Figure/table-wide claims refer to their complete source CSV and figure lineage. Definition parameters, dates and prospective targets are not empirical findings.

| Claim | Output | Row selector | Field | Display |
|---|---|---|---|---|
| V2-C01 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "unique_awards"}` | `value` | 580 |
| V2-C02 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "memberships"}` | `value` | 600 |
| V2-C03 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "n"}` | `value` | 531 |
| V2-C04 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "known_n"}` | `value` | 484 |
| V2-C05 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "missing_n"}` | `value` | 47 |
| V2-C06 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "observed_usd"}` | `value` | 507,639,041.95 |
| V2-C07 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "excluded_children"}` | `value` | 49 |
| V2-C08 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "review_prepared"}` | `value` | 270 |
| V2-C09 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "review_legacy"}` | `value` | 90 |
| V2-C10 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "geography_review_prepared"}` | `value` | 100 |
| V2-C11 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "model_predictions"}` | `value` | 0 |
| V2-C12 | [tables/cohort_flow.csv](tables/cohort_flow.csv) | `{"metric": "human_reviews_completed"}` | `value` | 0 |
| V2-O1-union_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "maternal_newborn", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_n` | 95 |
| V2-O1-intersection_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "maternal_newborn", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `intersection_n` | 23 |
| V2-O1-keyword_only_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "maternal_newborn", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `keyword_only_n` | 72 |
| V2-O1-count_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "maternal_newborn", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `count_jaccard` | 0.242 |
| V2-O1-monetary_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "maternal_newborn", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `monetary_jaccard` | 0.503 |
| V2-O1-union_observed_usd | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "maternal_newborn", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_observed_usd` | 105,109,237.70 |
| V2-O1-union_known_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "maternal_newborn", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_known_n` | 88 |
| V2-O2-union_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "hiv", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_n` | 79 |
| V2-O2-intersection_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "hiv", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `intersection_n` | 50 |
| V2-O2-keyword_only_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "hiv", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `keyword_only_n` | 29 |
| V2-O2-count_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "hiv", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `count_jaccard` | 0.633 |
| V2-O2-monetary_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "hiv", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `monetary_jaccard` | 0.605 |
| V2-O2-union_observed_usd | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "hiv", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_observed_usd` | 66,136,625.06 |
| V2-O2-union_known_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "hiv", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_known_n` | 75 |
| V2-O3-union_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "tuberculosis", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_n` | 90 |
| V2-O3-intersection_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "tuberculosis", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `intersection_n` | 71 |
| V2-O3-keyword_only_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "tuberculosis", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `keyword_only_n` | 19 |
| V2-O3-count_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "tuberculosis", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `count_jaccard` | 0.789 |
| V2-O3-monetary_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "tuberculosis", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `monetary_jaccard` | 0.890 |
| V2-O3-union_observed_usd | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "tuberculosis", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_observed_usd` | 122,470,050.61 |
| V2-O3-union_known_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "tuberculosis", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_known_n` | 84 |
| V2-O4-union_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "malaria", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_n` | 95 |
| V2-O4-intersection_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "malaria", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `intersection_n` | 67 |
| V2-O4-keyword_only_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "malaria", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `keyword_only_n` | 28 |
| V2-O4-count_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "malaria", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `count_jaccard` | 0.705 |
| V2-O4-monetary_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "malaria", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `monetary_jaccard` | 0.796 |
| V2-O4-union_observed_usd | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "malaria", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_observed_usd` | 97,983,896.86 |
| V2-O4-union_known_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "malaria", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_known_n` | 89 |
| V2-O5-union_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "cancer", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_n` | 91 |
| V2-O5-intersection_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "cancer", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `intersection_n` | 55 |
| V2-O5-keyword_only_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "cancer", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `keyword_only_n` | 36 |
| V2-O5-count_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "cancer", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `count_jaccard` | 0.604 |
| V2-O5-monetary_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "cancer", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `monetary_jaccard` | 0.578 |
| V2-O5-union_observed_usd | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "cancer", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_observed_usd` | 74,830,618.25 |
| V2-O5-union_known_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "cancer", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_known_n` | 79 |
| V2-O6-union_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "mental_health", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_n` | 100 |
| V2-O6-intersection_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "mental_health", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `intersection_n` | 26 |
| V2-O6-keyword_only_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "mental_health", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `keyword_only_n` | 74 |
| V2-O6-count_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "mental_health", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `count_jaccard` | 0.260 |
| V2-O6-monetary_jaccard | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "mental_health", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `monetary_jaccard` | 0.150 |
| V2-O6-union_observed_usd | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "mental_health", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_observed_usd` | 63,279,968.64 |
| V2-O6-union_known_n | [tables/monetary_overlap.csv](tables/monetary_overlap.csv) | `{"domain": "mental_health", "frame": "original_domain_keyword_sample", "rule": "exclude_children"}` | `union_known_n` | 86 |
| V2-S-retain_children | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "retain_children"}` | `observed_usd` | 521,040,733.80 |
| V2-SP-retain_children | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "retain_children"}` | `relative_change` | +2.6% |
| V2-S-research_true | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "research_true"}` | `observed_usd` | 410,906,124.53 |
| V2-SP-research_true | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "research_true"}` | `relative_change` | -19.1% |
| V2-S-research_true_or_unknown | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "research_true_or_unknown"}` | `observed_usd` | 441,561,861.49 |
| V2-SP-research_true_or_unknown | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "research_true_or_unknown"}` | `relative_change` | -13.0% |
| V2-S-exclude_largest_known | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "exclude_largest_known"}` | `observed_usd` | 470,732,706.95 |
| V2-SP-exclude_largest_known | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "exclude_largest_known"}` | `relative_change` | -7.3% |
| V2-S-exclude_top_1pct_known | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "exclude_top_1pct_known"}` | `observed_usd` | 424,129,137.95 |
| V2-SP-exclude_top_1pct_known | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "exclude_top_1pct_known"}` | `relative_change` | -16.5% |
| V2-S-exclude_start_2020_2021 | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "exclude_start_2020_2021"}` | `observed_usd` | 432,201,491.33 |
| V2-SP-exclude_start_2020_2021 | [tables/robustness.csv](tables/robustness.csv) | `{"domain": "unique_awards", "rule": "exclude_start_2020_2021"}` | `relative_change` | -14.9% |
| V2-M-amount_usd | [tables/missingness_strata.csv](tables/missingness_strata.csv) | `{"dimension": "overall", "field": "amount_usd", "group": "unique_awards"}` | `missing_n` | 63 |
| V2-M-institution_country | [tables/missingness_strata.csv](tables/missingness_strata.csv) | `{"dimension": "overall", "field": "institution_country", "group": "unique_awards"}` | `missing_n` | 99 |
| V2-M-description | [tables/missingness_strata.csv](tables/missingness_strata.csv) | `{"dimension": "overall", "field": "description", "group": "unique_awards"}` | `missing_n` | 74 |
| V2-M-research_classification | [tables/missingness_strata.csv](tables/missingness_strata.csv) | `{"dimension": "overall", "field": "research_classification", "group": "unique_awards"}` | `missing_n` | 53 |
| V2-M-start_date | [tables/missingness_strata.csv](tables/missingness_strata.csv) | `{"dimension": "overall", "field": "start_date", "group": "unique_awards"}` | `missing_n` | 33 |
| V2-M-end_date | [tables/missingness_strata.csv](tables/missingness_strata.csv) | `{"dimension": "overall", "field": "end_date", "group": "unique_awards"}` | `missing_n` | 91 |
| V2-R-amount_usd-odds_ratio | [tables/missingness_logistic.csv](tables/missingness_logistic.csv) | `{"outcome": "amount_usd", "term": "recorded_child_vs_no_parent"}` | `odds_ratio` | 4.99 |
| V2-R-amount_usd-ci95_lower | [tables/missingness_logistic.csv](tables/missingness_logistic.csv) | `{"outcome": "amount_usd", "term": "recorded_child_vs_no_parent"}` | `ci95_lower` | 2.56 |
| V2-R-amount_usd-ci95_upper | [tables/missingness_logistic.csv](tables/missingness_logistic.csv) | `{"outcome": "amount_usd", "term": "recorded_child_vs_no_parent"}` | `ci95_upper` | 9.74 |
| V2-R-description-odds_ratio | [tables/missingness_logistic.csv](tables/missingness_logistic.csv) | `{"outcome": "description", "term": "recorded_child_vs_no_parent"}` | `odds_ratio` | 31.54 |
| V2-R-description-ci95_lower | [tables/missingness_logistic.csv](tables/missingness_logistic.csv) | `{"outcome": "description", "term": "recorded_child_vs_no_parent"}` | `ci95_lower` | 15.66 |
| V2-R-description-ci95_upper | [tables/missingness_logistic.csv](tables/missingness_logistic.csv) | `{"outcome": "description", "term": "recorded_child_vs_no_parent"}` | `ci95_upper` | 63.54 |
| V2-G01 | [tables/geographic_coverage.csv](tables/geographic_coverage.csv) | `{"group": "all"}` | `country_mention_candidate_n` | 112 |
| V2-G02 | [tables/geographic_coverage.csv](tables/geographic_coverage.csv) | `{"group": "missing_institution_country"}` | `country_mention_candidate_n` | 11 |
| V2-G03 | [tables/geographic_coverage.csv](tables/geographic_coverage.csv) | `{"group": "missing_institution_country"}` | `n` | 99 |
| V2-E01 | [tables/external_replay_counts.csv](tables/external_replay_counts.csv) | `{"metric": "original_fields"}` | `n` | 29 |
| V2-E02 | [tables/external_replay_counts.csv](tables/external_replay_counts.csv) | `{"metric": "nih_fields"}` | `n` | 8 |
| V2-T-sample_n | [tables/topic_supplement_counts.csv](tables/topic_supplement_counts.csv) | `{"metric": "sample_n"}` | `n` | 200 |
| V2-T-keyword_positive_n | [tables/topic_supplement_counts.csv](tables/topic_supplement_counts.csv) | `{"metric": "keyword_positive_n"}` | `n` | 97 |
| V2-T-topic_only_n | [tables/topic_supplement_counts.csv](tables/topic_supplement_counts.csv) | `{"metric": "topic_only_n"}` | `n` | 103 |
| V2-T-selected_for_review | [tables/topic_supplement_counts.csv](tables/topic_supplement_counts.csv) | `{"metric": "selected_for_review"}` | `n` | 30 |
| V2-T-requests | [tables/topic_supplement_counts.csv](tables/topic_supplement_counts.csv) | `{"metric": "requests"}` | `n` | 3 |
| V2-T-metered_free_allowance_usd | [tables/topic_supplement_counts.csv](tables/topic_supplement_counts.csv) | `{"metric": "metered_free_allowance_usd"}` | `n` | 0.0021 |
| V2-T-paid_charges_usd | [tables/topic_supplement_counts.csv](tables/topic_supplement_counts.csv) | `{"metric": "paid_charges_usd"}` | `n` | 0 |
| V2-TO-union_n | [tables/topic_sample_overlap.csv](tables/topic_sample_overlap.csv) | `{"rule": "exclude_children"}` | `union_n` | 181 |
| V2-TO-topic_only_n | [tables/topic_sample_overlap.csv](tables/topic_sample_overlap.csv) | `{"rule": "exclude_children"}` | `topic_only_n` | 88 |
| V2-TO-topic_only_known_n | [tables/topic_sample_overlap.csv](tables/topic_sample_overlap.csv) | `{"rule": "exclude_children"}` | `topic_only_known_n` | 79 |
| V2-TO-topic_only_observed_usd | [tables/topic_sample_overlap.csv](tables/topic_sample_overlap.csv) | `{"rule": "exclude_children"}` | `topic_only_observed_usd` | 50,114,631.37 |
| V2-TO-count_jaccard | [tables/topic_sample_overlap.csv](tables/topic_sample_overlap.csv) | `{"rule": "exclude_children"}` | `count_jaccard` | 0.514 |
| V2-TO-monetary_jaccard | [tables/topic_sample_overlap.csv](tables/topic_sample_overlap.csv) | `{"rule": "exclude_children"}` | `monetary_jaccard` | 0.854 |
