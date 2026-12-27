# Scalability, usage and limits

Observed new data: 580 full awards, 505 full works; 141 immutable raw responses occupying 27,032,068 bytes. 21 reference queries cover topic discovery and related registries. Usage log: 156 reserved attempts, 141 successful responses; USD 0.0570 conservative usage reservation. Cost headers were present on 141 responses and totalled USD 0.0519 of API usage. **Monetary charges: USD 0**, anonymous free access only. Failed network attempts are conservatively reserved and are not evidence of billed usage.

## Measured-batch projections

| target_records | cursor_calls | filter_usage_usd | keyword_usage_usd | estimated_seconds_low | estimated_seconds_high | raw_mb_low | raw_mb_high |
|---|---|---|---|---|---|---|---|
| 150000 | 1500 | 0.15 | 1.5 | 4974 | 11865 | 1063.4 | 3820.0 |
| 300000 | 3000 | 0.3 | 3.0 | 9947 | 23730 | 2126.8 | 7640.0 |

Ranges use minimum/maximum observed bytes and seconds per record across 100-record samples, including pacing and network time. Random-sample latency is not a validated cursor-throughput benchmark. Storage estimates cover raw entity responses only; allow additional space for caches, database, Parquet, joins and temporary spill. DuckDB is configured with a 512 MB engine memory limit; this does not bound Python memory. The normalizer stages full entity objects in a temporary SQLite database and deserializes them individually. Membership and linkage sets still grow with the corpus, and the pipeline **has not been stress-tested at 150,000–300,000 records**. The cursor collector stores page references and IDs rather than full objects in checkpoints, but its seen-ID set also grows.

Measured pilot normalization: 25.3 seconds; Python-traced peak 16.3 MB; process peak working set 104.1 MB. Linear same-mix Python-memory projections are 2258 MB for 150,000 and 4516 MB for 300,000 award/work records, plus native-engine and other memory. These projections are not stress-test results. Full measurements: [normalization_benchmark.json](normalization_benchmark.json).

Official [API pricing](https://help.openalex.org/access/example-costs/) at review: list/filter USD 0.0001/call; search USD 0.001/call; group_by follows the underlying query rate. A free account has a USD 1/day usage allocation; anonymous access has USD 0.10/day shared by network. These are usage-equivalent prices, not automatic monetary charges. No prepaid usage was enabled. Counts, retries, overlapping domains, registry hydration and linkage requests add overhead to projections.

## Aggregate coverage

48 grouped queries completed; 19 are marked incomplete/conservatively truncated. [Population groups](tables/population_groups.csv) use the any-topic definition, independently of local keyword samples. Unknown buckets are requested explicitly. `groups_count` describes a page, not all categories. Multi-valued memberships may sum above the population. Group counts do not provide total award money. Unsupported fields and failures remain in the manifest. No truncated top-category page is presented as a complete distribution.

The API rejected `group_by=has_awards`. Separate [award-ID availability counts](tables/population_funding_availability.csv) instead use `awards.id:null` and `awards.id:!null`, where successfully validated. These measure recorded grant links, not all forms of funding acknowledgment. A work with no matched award may still identify a funder.

## Access and outstanding work

No API key was available. Cursor continuation past the first page needs a free key, so a full census and 150,000–300,000-record extraction were not performed. Supply a free-only key through `OPENALEX_API_KEY` and confirm no prepaid spending, or provide raw files and manifests. The generic resumable collector supports complete bounded populations; run benchmark and count checks before raising its limits. Prefer complete year/domain partitions where affordable; do not union convenience samples and claim a census.

Remaining scientific work: complete and independently adjudicate the topic crosswalk; review classification samples; verify candidate metadata issues externally; reconcile historical income groups and study sites; reverse-query every sampled award for complete output links; test large-scale ingestion; estimate external registry coverage. This is application evidence of executed feasibility and identified limitations, not a completed global landscape.
