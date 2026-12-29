# Version 2 validation and unfinished work

## Executed locally

- 30 Python unit tests passed, including new interrupted group-pagination resume, duplicate-category rejection and unique review sampling tests.
- All three notebooks executed in memory, including private frozen-pilot replication; saved notebook outputs remain cleared.
- `scripts/reproduce_brief.py` reconciles annual and funder totals, fractional income money/counts, monetary eligibility, group incompleteness and review sample size.
- The frozen input response hashes were checked before reanalysis and deposit preparation. The 90 review records are globally unique, with blank human fields.
- World Bank reference comparison: 218 of 219 local codes agree after explicit Channel Islands mapping; Taiwan, absent from that API response, agrees with the official country/lending table. No income-label discrepancy was found. Historical year-specific mapping is not validated.
- Calling the new expansion command without free-only credentials stops before network access or dataset creation. Live cursor throughput and native memory at scale are unmeasured.

The final offline reanalysis took 6.53 seconds with 16.44 MB Python-traced peak memory. The review deposit contains 27,819,248 input bytes and compressed to 4,617,024 bytes. These are offline packaging measurements, not a download benchmark. Runtime and ZIP byte size can vary with environment and file timestamps.

## Outstanding work

No free-only OpenAlex key was configured, so complete bounded acquisition, live group continuation and expanded-population funding analysis remain blocked. All 19 incomplete groups are retained. The crosswalk is provisional; no human review has been completed. Two NIH amount candidates and one date candidate need reporting-unit/chronology review. Fuzzy duplicate screening, full grant-family reconciliation, external coverage measurement and historical income sensitivity remain unfinished.

The OpenAlex record-level deposit and private review registers are prepared locally but not publicly released. Public aggregate reproducibility is distinct from independent record-level replication. No third-party corrections have been submitted and no paid API acquisition occurred.

## Public-selection checks

All three JavaScript suites and all three offline browser suites passed (pilot navigation, filters, equity, export and mobile layouts). A fresh remote clone with the proposed changes passed 30 unit tests, both public notebooks and the brief reproduction command without private inputs. Publication validation checked 152 local links, eight Markdown images and three cleared notebooks with no errors; external links were listed, not exhaustively network-tested. The original 141 raw-response hashes and 16 Parquet tables passed the existing integrity checks.

The clean local clone of candidate commit `37dbdf9` passed 30 tests, both public notebooks, principal-finding checks and exact-commit publication validation. Regenerated PNGs are unchanged; PDF/SVG metadata contains timestamps and generated IDs, so those formats are numerically/visually reproducible rather than byte-identical. The original figure files were preserved for publication.

Deposit restoration verified all 145 input-file hashes. Rebuilding the DuckDB/Parquet database and version 2 analysis from the extracted deposit reproduced all nine OpenAlex-derived CSV tables byte-for-byte; the separate World Bank validation table was carried over, not re-fetched in this check. No record-level review files are selected for publication. Publication consists of code, aggregate tables and documentation only.
