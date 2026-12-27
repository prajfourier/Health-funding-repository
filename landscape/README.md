# Live funding feasibility pipeline

This module extends the frozen `study/` pilot without modifying its records or outputs. It has been executed on live OpenAlex data; see `reports/` for actual counts and limits. [Data access](../docs/DATA_ACCESS.md) distinguishes the public review workflow from exact-input replication and private evidence.

## Run

Install the root requirements in a local environment. From the repository root:

```sh
python -m landscape.acquire topics
python -m landscape.acquire counts
python -m landscape.acquire samples
python -m landscape.acquire references
python -m landscape.acquire groups
python -m landscape.acquire availability
python -m landscape.database
python -m landscape.analyze
python -m landscape.external
python -m landscape.figures
python -m landscape.validate
python -m unittest discover -s tests
```

Run acquisition stages sequentially: they share one manifest and budget ledger. Defaults use anonymous access, a conservative USD 0.085 usage-equivalent ceiling across runs, and a one-second minimum request interval. This consumes free API allocation, not prepaid funds. Cache hits do not make requests. Network attempts reserve usage conservatively; reservations do not establish charges. No code purchases credit, creates accounts or sends messages.

API keys are ignored unless `--use-free-key` is explicitly supplied. That option requires `OPENALEX_API_KEY` and `OPENALEX_FREE_ONLY_CONFIRMED=1`. Confirm that the key cannot consume prepaid credit before enabling it. Keys go only in an Authorization header and are excluded from cache identity, URLs and logs. The existing local budget ceiling remains in force. Do not put keys into notebooks or version control.

## Census extraction after access is available

`Client.collect(name, entity, params, max_records)` is the resumable cursor collector. Use exact validated count-query parameters and a unique query name. It preserves full pages, checkpoints cursor state after every page, rejects changed query identity, checks raw hashes, removes repeated IDs from counts, and withholds census status for count drift or duplicates. Do not run a 300,000-record job until benchmark estimates and available free allocation support it. A corpus is complete only when pagination terminates, unique count agrees with a stable reported population and duplicate checks pass. An interrupted query remains blocked/incomplete and can resume.

Grouped queries use explicit unknown categories and record incomplete category pages. With a free-only key, they follow group cursors. Without one, they preserve the first page and its limitation. Multi-valued groups are memberships and cannot be summed as unique populations. Unsupported group fields remain recorded as HTTP failures; no fallback labels invent results.

## Storage and lineage

- `data/landscape/raw/`: immutable, SHA-256-addressed original response bytes.
- `data/landscape/cache/`: exact endpoint, parameters, observation timestamp, response hash, timing and rate headers.
- `data/landscape/queries/`: census checkpoints; raw objects are not copied into checkpoints.
- `data/landscape/manifest.json`: query populations, seeded samples, reference lookups, aggregate groups and failures.
- `data/landscape/clean/`: rebuildable DuckDB database and Zstandard Parquet tables.
- `reports/`: derived tables, query manifest, crosswalk, figures and research interpretation.

Raw data, databases and item-level issue queues remain ignored by Git. Aggregate reports and figures are included in the public repository; no metadata corrections have been submitted. Fresh observations require a separate run directory or checkout. Reusing the same directory intentionally reuses frozen cache responses. Never delete raw files to force refresh inside a reproducibility run.

## Methodological boundaries

The six domain definitions are provisional ICD-10-informed research mappings, not diagnostic coding or an official WHO crosswalk. Combined means topic AND keyword. Sampled statistics and population counts have separate tables. Missing money is null, recorded children are conservatively excluded, and no money is inferred from output counts. The independent work sample does not measure all outputs of sampled awards. Stub entities identify linked objects not fully retrieved; all observed-record counts exclude them. The pilot normalizer has not been benchmarked at the requested large scale.
