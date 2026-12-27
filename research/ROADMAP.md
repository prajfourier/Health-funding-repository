# Critical review and research priorities

## What is supported today

The original snapshot supports award-level completeness, source concentration, conditional nominal amounts and geographic coverage. The linked supplement supports work-level OA, publication years and author institution countries. Three bounded queries support a comparison of selected records. The public release contains aggregate tables, deterministic analysis code and a reviewer notebook. A second notebook checks the exact private snapshot.

The 180 synthetic awards and example investigator/site evidence exercise the interface only. The map has incomplete geographic anchors. The dashboard's manual review controls store session decisions, whereas the reproducible pipeline constructs a separate unverified register. Neither can establish site coverage or confirm a metadata error. The original four-page report contains hand-written interpretations tied to one checksum. It remains a secondary award-only analysis.

## Priority order

| Priority | Weakness and proposed work | Evidence needed to advance |
|---|---|---|
| P0 · Eligibility | Define research, maternal health, years, languages and scope exclusions in advance. Independently sample text-only, topic-only, intersection and outside-frame candidates. | Publish the screening protocol and a versioned topic crosswalk. Measure agreement and precision with uncertainty by stratum. Estimate recall only against an independent frame. |
| P0 · Verification | Resolve the negative amount, repeated titles and inconsistent links against funder notices and papers. Include unflagged controls. | Dated, double-reviewed discrepancies with denominators and adjudication. Separate source limitations from OpenAlex transformation problems. |
| P1 · Coverage | Move from first-page rankings to a dated census or probability sample stratified by source, year and region. Compare against independent national registries. | Document selection probabilities, overlap, frame gaps, source churn and coverage diagnostics. |
| P1 · Money | Recover parent IDs, reporting periods, local currency and conversion evidence. Compare parent-only and component-based attribution. | Reconciled funder-specific totals, signed adjustment policy, inflation base and duplicate sensitivity analysis. |
| P1 · Equity | Preserve all recipient and investigator evidence. Validate study sites, local leadership and budget control with protocols and partners. | Audited location provenance, historical income groups, missingness by group and a defensible need denominator. |
| P2 · Scale | Replace the pilot's in-memory lists and page ceiling with dated snapshots, partitioned columnar tables and incremental joins keyed by G, W, F and I IDs. Preserve batch hashes and membership. | Repeatable counts across partitions, retry tests, provenance lineage, processing cost and drift reports. |
| P2 · Open science | Prepare reusable coverage diagnostics, documented test fixtures and a discrepancy submission template. | Reviewed and minimized evidence examples with approval before any external release. |

A larger study should begin with the two P0 tasks. More records alone cannot correct an unstable eligibility definition or demonstrate attribution accuracy.
