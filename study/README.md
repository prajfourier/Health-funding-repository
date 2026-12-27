# Reproducing the maternal health pilot

Open output/maternal_health/report.html offline or read output/pdf/maternal_health.pdf. All figures and CSVs describe one bounded OpenAlex Awards search. There are no award-level files in the results package.

## Run from the repository or extracted package root

The local input must be the original data/maternal_health_1000.json retrieved on 22 December 2026 UTC. Keep the original bytes, including line endings. The exact SHA-256 is in study/analyze.py and the results manifest. The program refuses other snapshots because several narrative interpretations are specific to this extract. A new search can change ordering and content. No network access or API key is used in the analysis.

Tested with Python 3.12.10, NumPy 1.26.4 and Matplotlib 3.11.0. In an isolated Python environment, install the plotting dependencies if necessary, then run the study and its synthetic unit tests.

```sh
python -m pip install numpy==1.26.4 matplotlib==3.11.0
python -m unittest discover -s tests -p test_pilot.py
python study/analyze.py
```

The script writes tables, PNGs, a standalone HTML report and a manifest to output/maternal_health. It overwrites the named outputs. For the optional PDF, print the HTML on A4 with background graphics, or run the following with Node.js and Chromium.

```sh
npm install --no-save playwright
npx playwright install chromium
node study/print.cjs
```

The print step accepts optional PLAYWRIGHT_MODULE and CHROMIUM_PATH overrides. PDF timestamps and font rendering can vary. Use the CSVs for numerical comparisons. The manifest includes the original query and snapshot timestamp from the file. Its hashes were calculated for this analysis, independently of the original extraction.

## Analysis decisions

- This exploratory analysis was designed after inspecting the data. The query used the search text “maternal health”, an empty filter and a 1,000-record limit. The saved retrieval count equals the number of rows and unique IDs. The source reported 13,133 matches. No sampling weights, tests of significance, intervals or population projections were used.
- Each ID contributes once. Only 524 distinct title strings occur. One title appears 254 times. We retained repeated titles because identical text does not establish a duplicate transaction. No parent-level linkage or external eligibility review was possible from this file alone.
- “Research” refers to a true scope flag. “Flag false” and “Unknown” are distinct. The three categories partition the sample. “Outside HRSA feed” removes the largest provenance label, hrsa_data_warehouse, for a post hoc sensitivity analysis. It overlaps the other groups. A funder and a source feed are different units.
- Completeness uses all rows in each group. Null means missing. Numeric zero and false are observed. A known source_url may point back to the OpenAlex ID, so availability alone cannot verify an award. Legacy fields omitted from this schema were excluded from all missingness denominators. Completeness describes this extract and does not establish accuracy or a mechanism of missingness.
- The five-field check uses country, scope, amount_usd, year and topic. Multiple countries and institution proxies count as assigned. The recipient-only comparison drops proxies from the numerator while retaining all records in the denominator. Neither assignment locates the research activity.
- Monetary analyses exclude explicit child awards first and missing USD values second. A false child flag means no recorded qualifying link. Signed amounts are primary. Positive-only summaries remove zeros and negative amounts. Monetary quantiles interpolate at (n−1)p in sorted zero-based order. Values use decimal arithmetic and round to cents in CSV. The top-ten share divides the ten largest retained amounts by their group's signed sum. USD basis is recorded as supplied. No currencies were reconstructed.
- Counts by start year reflect recorded awards, including future dates. Counts of linked outputs measure recorded links. No output deduplication or attribution of impact was attempted.

## Table guide

- cohorts.csv compares the full set, each research status and the source sensitivity analysis. The direct and proxy columns are mutually exclusive. The multiple column overlaps these categories. The zero_links column counts recorded zeroes.
- completeness.csv gives captured-field counts and percentages. patterns.csv gives mutually exclusive combinations of missing core fields within each group. Missing percentages are rounded to two decimal places.
- by_*.csv gives all strata for the named grouping field, including a Missing group where applicable. The group column uses the stored value, including the original funder name or primary topic. Each table sums to the full sample. Small groups should be interpreted cautiously.
- amounts.csv gives monetary summaries. Zero and negative columns describe known non-child amounts before the positivity restriction. Blank statistics are undefined. All sums are conditional on availability.
- Figures show start years, missingness by provenance, geography by evidence and recorded amount distributions. The source heatmap pools feeds outside the largest eight using record counts. The geography figure pools single-country codes outside the top six.

The study provides descriptive evidence about retrieval and metadata quality. A wider analysis would require a prespecified inclusion protocol, independent award checks and an explicit sampling frame.
