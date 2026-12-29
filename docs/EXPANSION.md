# Bounded acquisition and restart

No free-only API key was available on 29 December 2026, so no expanded census or category continuation was executed. Do not label the topic crosswalk validated: API filter validity and independent scientific validation are different.

Configure `OPENALEX_API_KEY` privately in your process environment. Check your OpenAlex account has no prepaid-credit spending enabled, then set `OPENALEX_FREE_ONLY_CONFIRMED=1`. Never paste the key into repository files, notebook cells or chat. The key is sent only in an Authorization header. Pricing assumptions should be checked against [OpenAlex pricing](https://help.openalex.org/access/example-costs/) before execution.

```sh
python -m landscape.expand --version bounded-2015-2025-v2
python -m landscape.expand --version grouped-2015-2025-v2 --groups
```

The first command targets maternal/newborn health, tuberculosis and malaria. Add the other domain names with `--domains` only when the free allocation and storage allow. Both commands preserve the pilot and write to `data/versions/`. Repeat an identical command to resume. Never change a version's definitions or delete its ledger to reset a budget. A new version starts a separate ledger, so do not run simultaneous jobs or use new names to evade account-wide limits.

The default ceiling is USD 0.085 **usage equivalent**, not authorization to spend money; retries reserve usage. Rate headers are retained and remaining-budget limits stop requests. There is no credit-purchase operation. Calls stop if free-only configuration is absent.

The collector reconciles terminal pagination, unique IDs, stable response counts and duplicates before marking a census complete. Definitions identify bounded query populations, not exhaustive disease coverage. Partial records remain explicitly incomplete. Count agreement across pages cannot prove the underlying database was unchanged; observation timestamps and raw hashes remain essential.

Zstandard Parquet stores one JSON payload per unique award and a separate domain-membership table. Payloads preserve nulls and source fields. Measurements record wall time, Python-traced memory, raw bytes, storage, usage reservations and actual response headers; Python memory excludes native-engine allocations. This new acquisition path has offline tests but has not been benchmarked live.

The [grouping documentation](https://help.openalex.org/api/grouping/) supports cursor paging for single-field groups. The continuation run starts fresh observations rather than mixing December 27 categories with later pages. Single-valued totals must reconcile with population counts; multi-valued categories are memberships. Unknown buckets and terminal cursors are retained. Unsupported or interrupted requests remain blocked, never silently complete.
