# Figure captions

## 01_retrieval_overlap

Exact IDs after excluding recorded children. Topic-only retrieval outside the keyword frames is unobserved, not established to be zero. This stacked set partition avoids a misleading full-population Venn diagram.

Source: tables/monetary_overlap.csv

## 02_monetary_jaccard

Money weights use only known recorded nominal USD, with consistent nonchild eligibility. Missing amounts are not imputed. No population overlap is estimated.

Source: tables/monetary_overlap.csv

## 03_classifier_agreement

Local regex labels and provisional topic labels are observed on the same frozen union. Agreement is not accuracy. LLM and human rows are absent because predictions and reference decisions are unavailable.

Source: tables/classifier_agreement.csv

## 04_missingness

Each domain has its original 100 memberships, including children. Domains overlap, so rows are not independent populations. Blank is missing; zero amount and false research flag are observed values.

Source: tables/missingness_strata.csv

## 05_monetary_sensitivity

Unique-award frame; each sensitivity varies one rule from the nonchild baseline. Unknown research flags are retained only in the named sensitivity. Excluding pandemic-era starts is exploratory, not a temporal funding trend.

Source: tables/robustness.csv

## 06_geographic_coverage

Exact country-name screening is a separate, unvalidated lexical baseline. It is not AI extraction, role validation or proof of funding transfer. Confirmed implementation coverage is not plotted as zero.

Source: tables/geographic_coverage.csv

## 07_workflow

Workflow separates completed empirical analyses from prepared validation and model execution. Burden analysis is gated until its sampling, financial and geographic prerequisites are met.

Source: manifests/audit.json, manifests/review.json, manifests/model_preparation.json
