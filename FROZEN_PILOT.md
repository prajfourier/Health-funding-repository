# Health Funding Explorer

An independent OpenAlex research prototype for studying how search strategy, source coverage and metadata quality shape the apparent distribution of health research funding.

**[Preliminary report](research/REPORT.md) · [Audit](research/AUDIT.md) · [Methods](research/METHODS.md) · [Limitations](research/LIMITATIONS.md) · [Roadmap and repository review](research/ROADMAP.md)**

Open [pilot.html](pilot.html) locally for the real aggregate analysis. [index.html](index.html) opens a separate synthetic demonstration and local dataset viewer. Both run offline from the extracted repository. There is no public upload service.

## Research questions

1. How often can an award be identified, valued, linked to publications and assigned to a country?
2. How sensitive are funder concentration and geographic representation to the research flag, source feed and retrieval strategy?
3. What publication years, access statuses and author affiliations are visible for linked works? Does observed access vary with funding metadata availability?
4. Which discrepancies deserve verification with funders, institutions and publications before any wider analysis?

## What the pilot found

The frozen extract contains **1,000 unique awards** returned by an OpenAlex search for “maternal health” on 22 December 2026. The API reported 13,133 matches. Only 397 awards were flagged as research. Restricting the analysis to 313 awards with five recorded core fields would raise that share from 39.7% to 93.3%.

- Of 998 awards with identified funders, the largest five funders accounted for 612 (61.3%). One source feed contributed 428 of 547 missing geographic assignments.
- On 23 December, 141 awards linked to 1,081 distinct works. Among 983 articles and reviews, 848 (86.3%) were marked open access. A missing link cannot establish an absence of funded publications.
- Of 977 papers with a classified author institution country, 210 involved a low- or middle-income country. The study cannot establish the location of research activities or the distribution of local expenditure.
- Across three new bounded queries, the share flagged as research ranged from 14.4% to 62.9%. The samples overlap and follow API order. These differences cannot measure search accuracy or global prevalence.

![Scope and geography across three bounded searches](research/figures/search.png)

The prototype treats an award, a linked work and an authorship as different units. It preserves missing values, excludes explicit child records from monetary summaries and measures sensitivity to removing individual awards. All results are preliminary. The convenience sample does not support global funding estimates, causal claims or an assessment of equity relative to population needs.

## Reproduce the analysis

Use Python 3.12 and Node.js 22 or later. The offline CSV/JSON analysis uses the Python standard library. Plotting and notebooks use the versions in [requirements.txt](requirements.txt).

```sh
python -m venv .venv
# Activate with .venv\Scripts\Activate.ps1 on PowerShell or source .venv/bin/activate on Unix
python -m pip install -r requirements.txt
python -m unittest discover -s tests
node tests/test_dashboard_node.js
node tests/test_observatory.js
node tests/test_equity.js
```

**Public aggregate review.** The [reviewer notebook](notebooks/01_review.ipynb) checks released results without an API key or award files. Run the following from the repository root to execute the notebook in memory, regenerate the PNG and vector PDF figures and rebuild the offline dashboard payload.

```sh
python study/check_notebooks.py
python study/plots.py
python study/dashboard.py
```

**Exact local replication.** This requires the original `data/maternal_health_1000.json` and five private files in `data/linkage/` named works.json, funders.json, keyword.json, topic.json and intersection.json. The [manifest](research/results/manifest.json) records query settings, execution dates and hashes. The pipeline rejects altered inputs. Run the [private notebook](notebooks/02_private_replication.ipynb) against an intact checkout before replacing any aggregate files.

```sh
python study/check_notebooks.py --private
python study/run.py
python study/plots.py
python study/dashboard.py
node study/equity.cjs
```

The private notebook also invokes run.py and compares the JSON checksum before and after execution. The register is regenerated in `output/review/issues.json` and `issues.csv`. Keep human review decisions separately. The [secondary award-only report](study/README.md) and equity comparison use the original snapshot independently.

**New observations.** Use a separate local checkout for new collection. The live index changes. Repeating a query cannot recreate the historical records exactly. Set OPENALEX_API_KEY in a private process environment for larger award extractions. Never put a key in code, notebooks or URLs.

```sh
python scripts/fetch_awards.py --search "maternal health" --limit 1000 --output data/new_awards.json --checkpoint data/new.checkpoint.json
```

Repeat with `--resume` after interruption. The general extractor retains richer schema 2.0 evidence. The following optional network step uses the original locked award file for the ID lookups and runs new search comparisons. It reuses local pages, so use an empty linkage directory for a fresh observation. Preserve the original inputs and output hashes. Treat results with different hashes as a new study version.

```sh
python study/link.py works funders strategies
```

[OpenAlex Awards](https://help.openalex.org/data/awards/) supplies the award fields. [Works](https://help.openalex.org/data/works/) and [Funders](https://help.openalex.org/data/funders/) supply the linkage evidence. The [World Bank FY2027 classification](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups) is held fixed across years. See the [data dictionary](DATA_DICTIONARY.md) and [dashboard methodology](METHODOLOGY.md).

## Review and development

The [results directory](research/results/) contains CSVs, machine-readable analysis and the query manifest. The [figures](research/figures/) can be regenerated directly from those aggregates. CI runs synthetic tests and aggregate checks. With Playwright and Chromium installed locally, run `node tests/study_browser.cjs` for the offline results test. [The synthetic geography fixture](docs/demo-geography.json) demonstrates the separate affiliation and site workflow in the local viewer.

Future contributions to OpenAlex could include source-specific completeness checks, reproducible linkage discrepancies and validated affiliation corrections. The [verification protocol](research/AUDIT.md) requires independent review before any correction proposal. No funder records have been manually adjudicated or submitted to OpenAlex.

Code and documentation were developed with AI assistance. This repository is independent of OpenAlex. Original software is available under the [MIT license](LICENSE). Data, third-party material and external reference tables are excluded from the software license. No real record-level sample is distributed. See [CITATION.cff](CITATION.cff) and [contribution guidelines](CONTRIBUTING.md).
