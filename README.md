# Health Funding Explorer

**An executed OpenAlex feasibility study of health research funding, coverage and metadata quality.** It asks how disease definitions, missing amounts, grant hierarchies and geographic attribution change the funding landscape visible in open metadata.

[Pilot study](reports/PILOT_STUDY.md) · [Funding landscape](reports/FUNDING_LANDSCAPE.md) · [Metadata audit](reports/METADATA_QUALITY_AUDIT.md) · [Sensitivity](reports/SENSITIVITY_ANALYSIS.md) · [Scale and limits](reports/SCALABILITY_AND_LIMITATIONS.md)

## Methodological expansion — December 31, 2026

Read the [expanded manuscript](research_v2/MANUSCRIPT_V2.md), [results](research_v2/RESULTS_V2.md), [file index](research_v2/FILE_INDEX.md) and [readiness assessment](research_v2/LIMITATIONS_V2.md).

- Maternal/newborn sample agreement is **0.242 by count**, versus **0.503 weighted by known funding**. Research-only eligibility reduces observed commitments by **19.1%**; excluding the largest 1% of known awards reduces them by **16.5%**.
- **270 blinded awards**, including 30 separately dated topic-only records, and a **100-award geographic review set** are prepared. Independent human decisions remain outstanding.
- Missingness models, seven figure sets, 96 traceable claims and a disabled semantic/geographic model pipeline are available. **No model inference or paid calls occurred.** Three anonymous requests used USD 0.0021 of free allowance.
- Local verification passed **69 tests** and notebook execution, preserving 742 original files. This is local evidence, not a GitHub CI result. Run `python -m research_v2.verify_public` for aggregate checks requiring neither private data nor external packages.

See [version history](research_v2/VERSION_HISTORY.md) to distinguish this expansion from the preserved December 29 `reports/v2/` package. Raw responses, populated review workbooks, coordinator keys and record-level model requests remain private. This is a descriptive methods-study draft; validated classifiers, complete funding populations and defensible implementation geography remain outstanding.

## Application evidence — December 29, 2026

Read the five-minute [application brief](reports/APPLICATION_BRIEF.md) and [version 2 methods and tables](reports/v2/README.md). Reanalysis of the frozen real sample confirms **USD 507.64 million in recorded nominal commitments across 484 awards with amounts**, after excluding 49 recorded components; **47/531 eligible awards lack amounts**. This is a sample total, not global expenditure or annual disbursement.

New evidence includes domain overlap accounting, recipient-country/income monetary missingness, a **90-unique-award human-review set with blank decisions**, World Bank mapping checks, group reconciliation and [source comparisons](reports/v2/METADATA_FEEDBACK.md). The local checksummed OpenAlex deposit is prepared for review, not publicly released. **No new awards were acquired:** no free-only key was configured, and 19 group queries remain incomplete. See the [gap analysis](reports/GAP_ANALYSIS_2026-12-29.md), [acquisition instructions](docs/EXPANSION.md) and [validation status](reports/v2/VALIDATION.md).

From a fresh clone, `python scripts/reproduce_brief.py` recalculates the principal findings from released aggregate tables without API access. Exact record-level replication still requires the reviewed frozen deposit.

## Executed evidence — December 27, 2026

- **48 population queries** compare primary topics, any selected topic, keywords and topic–keyword intersections across six domains in 2015–2025.
- Twelve seeded 100-record samples yield **580 unique awards and 505 unique works**. Related lookups resolve **139 funders and 1,254 institutions**. Full records and linked-ID stubs remain distinct.
- **48 aggregate queries** describe year, funder, topic, geography, work type and conversion metadata. Nineteen category pages are incomplete and explicitly flagged. Twelve additional counts measure work–award link availability.
- **429 quality observations**, a **30-record investigation queue**, an exploratory **18-award classification screen**, and **15 agreeing field comparisons across three official CORDIS records**. Suspected issues are not presented as verified errors.
- Immutable response hashes, query manifests, a normalized DuckDB database, 16 Parquet tables, CSV results, four figures in PNG/PDF/SVG and an executable reviewer notebook.

![Award population counts under four definitions](reports/figures/population_definition_counts.png)

## What the findings mean

For tuberculosis, the selected primary topics return **5,425 awards**, any selected topic **7,698**, and keywords **5,988**. Research definition changes the observed population before any monetary calculation. These are exact query counts at their recorded observation times, not complete disease coverage.

Among the 580 sampled awards, 49 recorded children/components are excluded from the conservative monetary summary; 47 remaining awards lack USD amounts. Counts of publications cannot substitute for funding amounts. The first-pass classification review found examples of incidental disease mentions and service grants without an evident research component.

**This is not a global expenditure estimate.** The topic crosswalk is provisional, samples overlap, missingness is source-dependent, and nominal award commitments are not annual disbursements. Funder, recipient, investigator and author-affiliation locations are analyzed separately; implementation locations remain unknown. Human classification and correction adjudication are still required. No 150,000–300,000-record census has been completed.

## Reproduce

Use Python 3.12 and install [requirements.txt](requirements.txt). New raw responses and databases remain local under `data/landscape/`; the released tables and notebooks can be reviewed without API access. See [data access and excluded-file alternatives](docs/DATA_ACCESS.md) for exact-input replication and private review evidence.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python study/check_notebooks.py
# With the saved new raw responses:
python -m landscape.database
python -m landscape.analyze
# Optional: also requires private review evidence, not just raw responses
# python -m landscape.external
python -m landscape.figures
python -m landscape.validate
```

[Acquisition and restart instructions](landscape/README.md) · [Query manifest](reports/query_manifest.json) · [Topic crosswalk](reports/topic_crosswalk.json) · [Data dictionary](reports/DATA_DICTIONARY.md) · [Repository audit and plan](reports/REPOSITORY_AUDIT.md)

Collection uses anonymous free access with a conservative usage cap. Larger cursor downloads require a free-only API key or supplied raw files. No monetary charges were incurred. API usage and measured scale projections are recorded in the scalability report; large-volume ingestion remains untested.

## Existing study and proposal relevance

The original **1,000-award maternal-health study and 1,081 linked works** remain preserved and separately reproducible: [frozen study guide](FROZEN_PILOT.md), [report](research/REPORT.md), [offline dashboard](pilot.html). [index.html](index.html) remains a clearly labeled synthetic demonstration and local file viewer. Synthetic fixtures never enter research results.

The [OpenAlex call](https://blog.openalex.org/call-for-proposals-health-research-funding-landscape/) seeks a reusable global funding framework and ongoing metadata-quality collaboration; applications close January 8, 2027. This repository supplies executed feasibility evidence, explicit limitations and a concrete investigation workflow. Applicant eligibility must be established separately.

Independent project, developed with AI assistance. No corrections have been submitted. Original software: [MIT](LICENSE). OpenAlex metadata: CC0; external source material retains its own terms. See [CITATION.cff](CITATION.cff) and [CONTRIBUTING.md](CONTRIBUTING.md).
