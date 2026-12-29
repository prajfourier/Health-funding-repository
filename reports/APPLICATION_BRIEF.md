# OpenAlex global health funding: preliminary research evidence

**Status: 29 December 2026.** Executed six-domain feasibility study and frozen-data reanalysis; complete disease-domain censuses and independent classification validation remain outstanding.

## Problem and scientific questions

Open funding metadata could support a reusable view of health research investment, but disease definitions, missing award amounts, grant hierarchies and geographic attribution affect what is visible. Publication volume is not financial investment. We ask: how much do retrieval definitions change the observed landscape; where is monetary and geographic metadata missing; and which source-verifiable improvements would make OpenAlex more useful for global health research?

## Completed work and actual findings

The preserved pilot executed 48 population queries and 48 grouped queries across maternal/newborn health, HIV/AIDS, tuberculosis, malaria, cancer and mental health for 2015–2025. Twelve seeded samples contain **580 unique awards and 505 unique works**. The six award samples have 600 memberships: overlap makes their totals non-additive. A normalized database, immutable response hashes, derived tables and executable notebooks support the analysis.

- **Definitions matter.** Tuberculosis has 5,425 awards under primary-topic retrieval, 7,698 under any selected topic and 5,988 under keywords. These are recorded query counts, not exhaustive disease coverage. The topic/keyword intersection is 4,550; inclusion–exclusion gives a cross-query union estimate of 9,136, with nonsimultaneous observations explicitly flagged.
- **Money requires denominators.** Of 580 sampled awards, 49 recorded children/components are excluded conservatively. Among 531 remaining awards, 484 have USD amounts totalling **USD 507,639,041.95 in recorded nominal commitments**; 47/531 (8.85%) lack amounts. This is neither annual disbursement nor global expenditure, and includes activities awaiting independent research-eligibility review.
- **Missingness limits comparisons.** Among eligible awards with recipient institutions in upper-middle-income countries, 14/17 lack amounts, compared with 31/410 in high-income countries. These small, overlapping sample groups cannot establish national investment rankings. Across all sampled awards, 99/580 lack recipient-institution countries; implementation sites are unknown for all 580.
- **Concentration is indicator-specific.** The five largest funders by sampled award count account for 172/580 (29.66%). This is a sample count share, not a global funding share. Award commitments, reported output links and independently sampled publications remain separate indicators.

![Retrieval definition counts](figures/population_definition_counts.png)

*Figure 1. Recorded query populations under different definitions; the crosswalk is provisional.*

![Field availability](figures/sample_field_availability.png)

*Figure 2. Metadata availability in the frozen sample; missing values are retained.*

![Geographic roles](figures/geography_roles.png)

*Figure 3. Geographic attribution depends on the role. Recipient location is not research implementation location.*

## Metadata contribution and equity example

The pilot identified 429 quality observations and a 30-record investigation queue. These are availability/candidate observations, not 429 proven errors. Fifteen historical field comparisons across three CORDIS grants agree with official sources. A new ADA source check agrees on grant identifier and dates; inaccessible sources remain unresolved. No corrections have been submitted. An exact within-funder identifier screen found no collisions in the 580-award sample; fuzzy duplicate and hierarchy adjudication remain open.

The reanalysis adds explicit domain overlaps, single-/multi-valued group reconciliation, full and fractional recipient-country/income allocation, monetary missingness by funder and country, and a **90-unique-award independent review set**. Human decision fields are blank. Income classifications are fixed FY2027, not historical 2015–2025 classifications.

For Nepal, one of 505 sampled works has a Nepal institutional affiliation, while no sampled award has a recorded Nepal recipient institution. This demonstrates why publication affiliations cannot substitute for recipient funding or study sites; it does not establish absence of funding in Nepal, and Nepal is not representative of all LMICs.

## Limitations, ongoing validation and funded research

No API key was configured for this extension: **zero new awards were acquired**, and 19 grouped queries still require continuation. Topic validity is provisional, equal-size keyword samples are not globally representative, and source coverage/selection probabilities remain unknown. Missing money is not imputed. Recorded parent exclusions cannot resolve all grant double counting. Author affiliations and funder countries do not identify implementation locations. Public aggregate arithmetic is reproducible now; exact record-level reconstruction requires the prepared deposit to be reviewed and released.

The funded project would complete bounded populations, independently adjudicate retrieval strategies including topic-only records, validate historical income mappings, resolve candidate metadata issues across funders, and evaluate output-link completeness against external registries. Permanent contributions could include versioned health-topic crosswalks, reproducible acquisition/coverage manifests, a documented grant-hierarchy and geographic-role schema, and evidence-backed metadata feedback with agreements and unresolved cases preserved.

**Reproduce and inspect:** [comparison tables and methods](v2/README.md), [classification rubric](../docs/CLASSIFICATION_REVIEW.md), [metadata feedback](v2/METADATA_FEEDBACK.md), [gap analysis](GAP_ANALYSIS_2026-12-29.md). Run `python scripts/reproduce_brief.py` for the principal aggregate checks. This brief describes completed work separately from validation and proposed research.
