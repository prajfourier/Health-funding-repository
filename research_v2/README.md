# Version 2 research package

Start with [the manuscript draft](MANUSCRIPT_V2.md), [completed results](RESULTS_V2.md), [research audit](RESEARCH_AUDIT.md) and [publication-readiness assessment](LIMITATIONS_V2.md). [The analysis plan](ANALYSIS_PLAN.md) records the amendment for a separately dated topic-only supplement. The original snapshot and earlier outputs are preserved.

## Check the public release

Run `python -m research_v2.verify_public` from the repository root. This uses only Python standard-library modules and released aggregate files. It checks 96 claims, figure source hashes, and accounting identities without private data or API access.

The recorded 69-test result is from the original local workspace, not a GitHub CI result. The full test suite and analysis runner require the private inputs listed below. Workbook rendering used an environment-specific authoring tool; its helper scripts and populated workbooks are not included in this public release.

## Reproduce the offline analyses with private inputs

From the repository root, with Python 3.12 and the package's pinned dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r research_v2\requirements-v2.txt
.\.venv\Scripts\python.exe -m research_v2.run
.\.venv\Scripts\python.exe -m unittest discover -s research_v2/tests -v
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The default runner makes no network requests and no model calls. It reads the original local snapshot plus the separate, already downloaded supplement. It reproduces prior tables in a new directory and checks preservation hashes. The [notebook](REPRODUCE_V2.ipynb) reads completed outputs and checks their denominators. `requirements-v2.txt` records the environment used for this expansion; original dependency files were not edited.

Required original inputs: `output/evidence-v2/openalex-pilot-v1/` including its manifest, crosswalk, raw responses and checksum list; `output/manuscript-review/classification_review_90.csv`; saved source-evidence files under `output/evidence-v2/`; original `manuscript/tables/`. The new topic supplement is under `research_v2/new_acquisition/topic_probe/`. Missing private inputs cannot be replaced with live or demo data. This public release excludes those inputs. A public clone alone will not reproduce record-level findings. The original local manuscript tables and preservation manifest are also required for full audit replay.

## Independent annotation

The three current workbooks are held privately, outside this public release, in `private/workbooks/`: `reviewer1.xlsx`, `reviewer2.xlsx` and `adjudication.xlsx`. Each contains the same blinded 270-award review set and 100-award geographic review set, instructions, domain/purpose definitions, source text and blank decision fields. Send only the relevant reviewer copy to each reviewer. Keep the coordinator key and original unblinded export private. Reviewer 2 must work independently. Use the separate adjudication workbook only after both reviews are returned.

The original 90 records are preserved byte-for-byte. An additional 150 are sampled from the remaining frozen frame. Thirty verified topic-only records come from a separately dated sample. These frames are evaluated separately; the topic appendix is descriptive. All review decisions are currently blank. Do not treat them as negative labels.

Import returned workbooks without overwriting templates:

```powershell
.\.venv\Scripts\python.exe -m research_v2.import_reviews PATH_TO_RETURNED_WORKBOOK --role reviewer1
```

The import writes a content-hashed CSV under `private/returned_reviews/`. Repeat for reviewer 2 and adjudication. After checking the exports, the coordinator can explicitly place completed CSVs at `private/reviewer1.csv`, `private/reviewer2.csv` and `private/adjudication.csv`, preserving returned originals. Evaluation requires a predictions CSV with `review_id` and six disease columns (`yes`/`no`), matching all review IDs:

```powershell
.\.venv\Scripts\python.exe -m research_v2.evaluate --predictions PATH_TO_PREDICTIONS_CSV
.\.venv\Scripts\python.exe -m research_v2.reviewed_errors
```

The evaluator refuses missing/uncertain reference labels, incomplete adjudication and absent independent human declarations. Unresolved decisions require an explicitly revised assessable-frame analysis. It never substitutes model decisions for human truth. Geography decisions are collected separately; role-level validation must preserve explicit/inferred/uncertain distinctions.

## Prepared model pipeline

`model_pipeline.py` prepares requests for the frozen awards plus selected topic-only supplement, two prompt variants and strict JSON schemas. Nothing is sent by default. `config/model.json` intentionally has no endpoint or model. To use a free/local model later, fill those fields, set request caps, retain raw outputs, and supply a separate authorization JSON containing `approved`, `no_cost_confirmed`, `billing_disabled`, `endpoint`, `model`, `approved_by`, `date` and `max_requests`. An API key, if needed, belongs only in the named environment variable.

```powershell
.\.venv\Scripts\python.exe -m research_v2.model_pipeline
# Only after explicit configuration and no-cost authorization:
.\.venv\Scripts\python.exe -m research_v2.model_pipeline --execute --authorization PATH_TO_AUTHORIZATION_JSON --limit 1
```

No paid calls are authorized. Provider support for the strict JSON-schema interface must be confirmed with the bounded initial test. The runner refuses truncated/invalid outputs and exact-evidence mismatches. Structure and quote validation are not semantic or human validation. Record-level requests are private.

## Outputs and release boundary

- [Methods](METHODS_V2.md), [results](RESULTS_V2.md), [discussion](DISCUSSION_V2.md), [limitations](LIMITATIONS_V2.md), [rubric](CLASSIFICATION_RUBRIC.md), [traceability](TRACEABILITY_V2.md), [references](references/REFERENCES.md).
- `tables/`: manuscript-ready CSVs; `figures/`: SVG, PDF and 300-dpi PNG figures with captions/lineage.
- `reproduction/`: separately regenerated Version 1 tables; `manifests/`: input hashes, claims, execution, tests and blocker records.
- `private/`: record-level datasets, blinded annotations, coordinator keys, model requests and saved evidence. `new_acquisition/`: separately dated raw API evidence.
- [Data dictionary](DATA_DICTIONARY.md), `data_dictionary.csv`, [file index](FILE_INDEX.md), [validation report](VALIDATION.md).

No main-branch push or public dataset release was performed. `.gitignore` excludes private and new-acquisition files. Publication requires author review of record-level evidence and unresolved scientific prerequisites. The local review ZIP is excluded from this public release. See [version history](VERSION_HISTORY.md) and the record-free [annotation templates](templates/README.md).
