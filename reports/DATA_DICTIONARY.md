# Analytical data dictionary

The exact typed schema is in `landscape/database.py:SCHEMA`; every table is exported separately to Parquet. Monetary columns use DECIMAL(30,6); amounts remain nominal. IDs are canonical OpenAlex URLs. Null differs from zero, false and an empty list in the raw source. Raw bytes are the authoritative original evidence.

| Table | Unit / key | Meaning |
|---|---|---|
| awards | Award ID | Full sampled award or explicit `is_stub` reference; title, funder, grant number, dates, original amount/currency, USD and conversion basis, research flag, primary topic, provenance and raw hash. `excluded_child` marks recorded component/sub-award links. |
| works | Work ID | Full independent sampled work or linked ID-only stub; publication year, type, DOI and primary topic. |
| funders | Funder ID | Retrieved registry object or dehydrated stub; country is funder location only. |
| institutions | Institution ID | Retrieved registry object or dehydrated stub; country is institution location only. |
| topics | Topic ID | Retrieved topic or dehydrated topic reference; field/subfield hierarchy. |
| countries | Two-letter code | Existing repository fixed FY2027 income group; unclassified remains explicit. Not a historical annual mapping. |
| award_work | Award, work, evidence | Forward capped-list or reverse sampled-work link. Deduplicate pairs across evidence for output counts. |
| award_recipient | Award/institution/country/basis | Matched recipient institution link; distinct from reported recipient country. |
| award_geography | Award/country/basis | Separate reported recipient, institution and investigator evidence. No inferred study sites. |
| work_institution | Work/institution/country | Distinct institution affiliations; no author-level attribution weights. |
| award_parent | Child/parent/relationship | Explicit reported hierarchy; absence cannot rule out overlap. |
| award_year_amount | Award/year/entry | Source yearly entries; multiple entries per year can be valid. Never add again to award totals. |
| record_topic | Entity/ID/topic/primary flag | Full topic membership; overlapping topics do not create new awards. |
| membership | Entity/ID/domain/query | Membership in overlapping retrieval samples, with selection method. |
| record_source | Entity/ID/response hash/query | Lineage from cleaned record to every response in which it appeared. |

## Join and transformation rules

Entity IDs deduplicate records. The first observed full object is retained when repeated IDs differ; conflict hashes are written to `clean/build.json`, and every source membership remains. Query-specific `relevance_score` is ignored in content-conflict checks. Full objects are staged in a temporary SQLite table and read individually into DuckDB normalization. Dehydrated references cannot overwrite hydrated registry records. Unknown-linked awards/works are explicit stubs and never enter measured monetary totals. Award money is summarized before any many-to-many join. Countries are deduplicated within each role before fractional allocation. Full income counts in the country-aggregated table are country memberships, not unique awards per income group.

Raw descriptions and recipient organization strings are preserved in raw responses, not copied into the compact analytical schema. Non-two-letter investigator country strings are not silently converted; matched investigator-institution geography is separately available. This can lower direct investigator-country coverage and is documented rather than guessed.

## Derived outputs

`population_counts.csv` and `population_groups.csv` describe API query populations. `local_*`, monetary, quality and equity tables describe the saved samples. `priority_30_issues.csv` is a unique-ID investigation queue; ordinary missingness and suspected errors have different statuses. `classification_review_sample.csv` contains actual selected records but blank human adjudication fields. `query_manifest.json`, `summary.json`, `usage.json` and `scale_estimates.csv` provide evidence and resource accounting. Funding totals are diagnostic observed amounts, never estimates of worldwide expenditure.
