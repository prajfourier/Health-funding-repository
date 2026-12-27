# Validation and completion status

Final local validation: 27 December 2026. The new feasibility study is executed; the full proposed global study is not complete.

This is the initial research-run record. See [publication validation](../docs/PUBLICATION.md) for the later clean-export, JavaScript, browser and GitHub synchronization checks.

| Check | Result |
|---|---|
| Python unit tests | 25 passed, including acquisition guards, cache integrity, resume, duplicate detection, missing-value accounting, fractional conservation and disk-backed entity staging |
| Frozen reviewer notebook | Executed successfully |
| Frozen private replication notebook | Executed successfully: 1,000 awards, 1,081 works, 983 papers and 1,137 historical flags reproduced |
| New reviewer notebook | Executed successfully against released tables and figures |
| New raw-response integrity | 141 SHA-256 response checks passed |
| Population query definitions | All 48 entity/domain/strategy combinations present |
| Funding-link availability | Twelve null/non-null counts partition the corresponding six topic-defined work populations |
| Database consistency | Observed-record membership, award/work reference integrity, year bounds and all 16 Parquet row counts passed |
| Monetary and fractional allocation | Country/topic count conservation and topic monetary conservation passed |
| Investigation queue | 30 distinct actual OpenAlex IDs with evidence and status |
| External source controls | 15 field agreements across three official CORDIS project pages; not a representative accuracy study |
| Existing functionality | No changes to original dashboard, study scripts, frozen research outputs or source input files |
| JavaScript/browser tests | Not rerun: Node.js unavailable in this session; unchanged interface is not claimed visually revalidated |

Machine-readable evidence: [validation.json](validation.json), [usage.json](usage.json), [normalization_benchmark.json](normalization_benchmark.json), [repository inventory](repository_inventory.csv).

## Delivered

Repository audit and prioritized plan; six-domain query definitions and provisional classification mapping; count-first real acquisition; immutable caching, retry, budget monitoring and cursor checkpoint support; separate aggregate queries; disk-backed normalization into DuckDB and Parquet; local funding, hierarchy, geographic and topic allocation analyses; quality register; first-pass classification screen; official-source controls; five requested reports; CSV tables; vector/raster figures; notebook; data dictionary; automated tests; revised README. The original README remains in `FROZEN_PILOT.md`.

## Not completed

- A 150,000–300,000-record extraction or complete disease-specific census. No free-only API key was configured. Large-volume cursor throughput and ingestion have not been validated.
- Full category coverage for 19 aggregate pages that require continuation; failures for unsupported `has_awards` grouping remain recorded, with supported null/non-null count queries used separately.
- Complete reverse-link retrieval for every sampled award; current forward lists are capped and reverse evidence comes from the separate work sample.
- An exhaustive, expert-adjudicated health crosswalk, independent precision/recall study, or adjudication of the 30 priority issues. The 18-record AI screen is preliminary.
- Independently reconciled historical income classifications, observed implementation geography, inflation-adjusted expenditures or global funding estimates.
- Public deployment, repository publication, proposal submission or communication with OpenAlex. No monetary charges were incurred.

The next acquisition step requires a free-only API key available through `OPENALEX_API_KEY`, with confirmation that prepaid credit cannot be consumed, or supplied raw OpenAlex files with their query manifests. Larger analyses should use a separate snapshot, preserving the completed pilot.
