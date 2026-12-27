# Repository audit and execution plan

Audit date: 27 December 2026. Scope: tracked source, local input datasets, cached query pages, analytical outputs, notebooks, tests and dashboard code. Existing frozen-study files are preserved.

## Existing evidence

- `scripts/fetch_awards.py`: cursor retrieval, retry, checkpoint, ID deduplication and a compact award schema. Raw responses are not retained; records and checkpoints grow in memory. The CLI caps retrieval at 10,000.
- `study/`: checksum-locked 1,000-award maternal-health study, 1,081 linked works, funder lookup, three bounded search comparisons, geographic and monetary sensitivity, issue screening, notebooks and figures. These are real observations, not simulated findings.
- `study/link.py`: cached compact responses, basic pagination and a 10,000-result ceiling. The cache retains selected fields rather than immutable full API objects.
- `index.html`, `assets/`: separate synthetic demonstration and local viewer; `pilot.html`: frozen real aggregate study. The 180-row demo and example study-site geography are interface fixtures, not research evidence.
- Initial validation: 17 Python tests passed. Node was absent from PATH; browser checks are not implied by Python validation.

## Scientific limitations

The frozen maternal-health query is a first-1,000 convenience extract from a reported 13,133 matches, without a 2015–2025 restriction. It is not a probability sample or census. Three overlapping bounded searches do not establish classification accuracy or recall. Missing funding metadata is source-dependent. The existing frozen schema lacks original amounts/currency, full recipient lists, topic IDs and explicit parent IDs; unavailable fields must not be counted as observed missingness. A title collision is not proof of a duplicate grant. A missing publication link is not evidence of no outputs. Geographic proxies do not identify implementation sites or budget control. Current income groups applied retrospectively are a fixed-classification sensitivity, not historical country status.

## Metadata assumptions to correct or preserve

Use awards for money, works for output counts, and distinct IDs for both. Use documented nominal `amount_usd`, preserving conversion basis; do not interpret it as expenditure, disbursements or constant-price money. Exclude recorded sub-awards and components in the conservative main total, while reporting exclusions and sensitivity. Incomplete hierarchy links still permit unresolved double-counting. Amounts assigned to start-year cohorts are lifetime commitments, not annual spending. NIH `amounts_by_year` uses fiscal years and can include multiple entries per year. Never sum award amounts across joined publication rows.

## Prioritized execution

1. **Protect and establish baseline:** preserve frozen inputs and outputs; run existing tests; record inventory hashes.
2. **Validate live API and cost:** official schema/pricing, endpoint probes, anonymous budget cap, count-first query manifest and small-batch benchmark. No prepaid spending.
3. **Define the six-domain pilot:** 2015–2025 start-year awards and publication-year works; explicit draft ICD-10-to-topic crosswalk, four retrieval definitions, separate manual validation strata.
4. **Acquire within resources:** complete small populations; otherwise seeded API samples with documented selection and no extrapolation. Cursor checkpoints prepare larger censuses when a free-only key is available. Preserve raw bytes and query membership.
5. **Build analytical storage:** DuckDB and Parquet with separate awards, works, funders, institutions, topics, countries and linkage tables. Retain record and field provenance; avoid fabricated joins.
6. **Execute analyses:** nominal monetary totals and missingness, funder concentration, start-year trends, full/fractional geography, aggregate coverage and definition sensitivity. Keep sampled estimates distinct from population counts.
7. **Quality collaboration:** prioritized 30-record investigation queue with evidence, source links and status. Cross-check accessible official records; do not label missingness or unadjudicated flags as confirmed errors.
8. **Deliver and validate:** five research reports, tables, vector/raster figures, executable notebook, dictionary and tests. Explicitly record unavailable access and uncompleted manual review; do not claim 150,000–300,000 records were obtained unless measured.

## Call alignment

The [official call](https://blog.openalex.org/call-for-proposals-health-research-funding-landscape/) requests a reusable global funding framework and sustained metadata-quality collaboration, with an equity lens and established health categories. Applications close January 8, 2027. This repository can demonstrate feasibility; graduate enrollment and eligibility must be established by the applicant.
