# Six-domain funding feasibility pilot

Executed against live OpenAlex; response timestamps and hashes are in [query_manifest.json](query_manifest.json). Window: award start year and work publication year 2015–2025. The frozen maternal-health study remains separate.

Retrieved **580 unique awards** and **505 unique works** across twelve 100-record seeded query samples. Ran **48 population count queries** covering primary topics, any selected topic, keywords, and their intersection. These counts describe the matching index, not all health research. The API sample response count is the sample size; the separate count query supplies the population denominator.

These are local seeded keyword samples, not a census or a global expenditure estimate. Domains overlap; do not add their totals. No expansion weights or precision claims are applied.

## Design and inclusion

Six ICD-10-informed categories are mapped to explicit OpenAlex topic IDs in [topic_crosswalk.json](topic_crosswalk.json). This is a draft research crosswalk, not an official mapping. Cancer topic discovery retrieved only the first 100 of 265 candidates, and label matching cannot establish exhaustive disease coverage. Keywords include prevention and services beyond diagnostic codes. No language exclusion is applied, but English search vocabulary can miss other languages. All research flags are retained, with a true-only sensitivity. Complete extraction takes priority when the count is at most 100; larger queries use sample=100, seed=20261227. Saved IDs and raw responses define reproducibility because a live index can change despite a fixed seed.

## Local findings

| cohort | n | known_usd | missing_usd | excluded_children | observed_nominal_usd |
|---|---|---|---|---|---|
| union_of_keyword_samples | 580 | 484 | 47 | 49 | 507639041.950000 |
| maternal_newborn | 100 | 88 | 7 | 5 | 105109237.700000 |
| hiv | 100 | 75 | 4 | 21 | 66136625.060000 |
| tuberculosis | 100 | 84 | 6 | 10 | 122470050.610000 |
| malaria | 100 | 89 | 6 | 5 | 97983896.860000 |
| cancer | 100 | 79 | 12 | 9 | 74830618.250000 |
| mental_health | 100 | 86 | 14 | 0 | 63279968.640000 |
| research_true_only | 498 | 431 | 46 | 21 | 410906124.530000 |

Award amounts are nominal recorded commitments. Year bins refer to starts, not annual spending. Results are conditional on metadata availability and selection. Observed money can span years outside the start window. See [funding analysis](FUNDING_LANDSCAPE.md), [quality audit](METADATA_QUALITY_AUDIT.md), [sensitivity](SENSITIVITY_ANALYSIS.md) and [scalability](SCALABILITY_AND_LIMITATIONS.md).

## Reproduce

Run `python -m landscape.database` then `python -m landscape.analyze` with the saved raw directory and manifest. The notebook `notebooks/03_landscape.ipynb` checks these artifacts and regenerates figures. Live acquisition commands are in `landscape/README.md`. Synthetic UI fixtures never enter these tables.
