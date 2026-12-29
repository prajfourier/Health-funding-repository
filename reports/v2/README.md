# Frozen-pilot reanalysis, version 2

This extension uses the real December 27 snapshot. It acquired no new OpenAlex awards and preserves previous results. Run `python -m landscape.strengthen` with the frozen inputs to rebuild these tables and the private review artifacts. Run `python scripts/reproduce_brief.py` from a fresh clone to recalculate principal aggregate findings without credentials.

## Outputs and denominators

- [Cohorts](cohorts.csv): 100 keyword-sampled awards per domain; the union is 580 unique awards. Eligible monetary denominators exclude records with recorded parents. Zero amounts remain known; nulls remain missing.
- [Domain overlaps](domain_overlap.csv): pairwise shared IDs and pairwise unions. Pairwise intersections cannot alone reconstruct arbitrary higher-order overlap.
- [Annual amounts](annual_amounts.csv): full commitments attributed to start year, not annual disbursements. This sample cannot estimate population trends.
- [Funder amounts](funder_amounts.csv): all sampled awards, recorded child exclusions and known/missing eligible amounts. Count concentration and monetary concentration answer different questions.
- [Recipient countries](recipient_country_amounts.csv): full counts; multinational awards can occur in multiple rows.
- [Recipient income groups](recipient_income_amounts.csv): `n` is distinct awards within each group. Fractional fields allocate equally over distinct countries, then aggregate by income group; unknown geography receives its own unit. Full money may overlap, fractional money conserves the deduplicated total. Allocation is a sensitivity model, not verified beneficiary shares.
- [Retrieval strategies](retrieval_strategies.csv): union = topic + keyword − intersection, subject to nonsimultaneous-count limits. No population recall claim is made.
- [Aggregate audit](aggregate_audit.csv): all 48 queries; 19 have remaining cursors. Missing unknown buckets are distinguished from observed zero unknowns. Single-valued complete totals reconcile; multi-valued totals are category memberships, not distinct records.
- [Review sample counts](review_sampling.csv): 90 unique awards; balanced purposive selection within keyword samples, no completed human decisions.
- [Income validation](income_mapping_validation.csv) and [provenance](income_reference_provenance.json): live World Bank API comparison on December 29, with explicit territorial-code exceptions.

## Interpretation

Recorded eligible sample amounts range from USD 63.28 million in mental health to USD 122.47 million in tuberculosis. These equal-size samples and differing missingness do not establish disease funding priorities or population totals. Complete-case monetary rankings can be biased in either direction; without information about missing amounts, neither a corrected total nor a finite upper bound is supported. Report availability alongside every amount, and retain funder/country stratification.

The World Bank mapping is a fixed FY2027 analytical grouping applied retrospectively to all award years. Current API agreement is not evidence of historically correct income status. Channel Islands API code JG maps explicitly to GG/JE; Taiwan is checked against the [official country/lending table](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups). Historical sensitivity remains proposed work.

Recipient-institution countries yield 446.5 high-income, 20 upper-middle-income, 10.5 lower-middle-income, 4 low-income and 99 unknown fractional awards, summing to 580. The corresponding recorded fractional nominal amounts are USD 371.31m, 2.60m, 4.06m, 5.16m and 124.51m. Small counts and source-dependent missingness prohibit population inference. Funder, investigator, recipient and author locations remain separate in the original [geography table](../tables/equity_country.csv); implementation geography remains unknown.

Nepal illustrates the distinction: the work sample includes one Nepal-affiliated work out of 505, but the award sample has no recorded Nepal recipient-institution country. Zero observed in this sample is not zero funding, and author affiliation is not a study-site indicator. A Nepal research team could use the workflow to identify missing recipient links and design a country-specific registry comparison; that follow-up has not been completed.

## Deposit and release status

`output/evidence-v2/openalex-pilot-v1-review.zip` is a local review candidate containing frozen OpenAlex responses, manifests, crosswalk, two derived unadjudicated observation/priority tables, attribution and SHA-256 checksums. It excludes external full text, request logs and private adjudication. It has **not** been publicly deposited. Unzip both `data/` and `reports/` into a matching repository clone, then run `python -m landscape.database` and `python -m landscape.strengthen`. The original maternal pilot needs its separate frozen inputs.

The 90-record human-review file and candidate/source evidence registers remain local. Public code, aggregate tables and documentation can be published under the existing policy; record-level release needs the maintainer's review. See [validation status](VALIDATION.md) and [metadata feedback](METADATA_FEEDBACK.md).
