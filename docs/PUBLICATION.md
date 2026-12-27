# Repository publication validation

Target: [prajfourier/Health-funding-repository](https://github.com/prajfourier/Health-funding-repository), branch `main`.

The remote initially contained 12 root files and two commits, ending at `2ffb7568e6eb36b88bb43584b2c4efa7e0171a99`. The local history began at `b0116aaeb730b2a2237e6eae7782ba4adc4f365d`. Synchronization joins these histories with a merge, retaining the manually uploaded files' ancestry and the original local research commit. It does not force-push or rewrite history. The remote's root files matched the local versions apart from publication-specific edits and line-ending differences; no unrelated remote project files were present.

## Checks before publication

- 27 Python tests passed.
- All three JavaScript suites passed: dashboard interactions, observatory aggregation and equity accounting.
- Both public reviewer notebooks executed in a clean export with no raw records or private review files.
- The offline browser smoke test passed navigation, year filters and mobile layout in that clean export.
- The publication validator checks every selected Markdown document and notebook Markdown cell, HTML asset paths, exact filename capitalization and heading anchors. It rejects excluded artifacts, notebook outputs, recognizable credential material and files above the project's 10 MiB release limit.
- All 38 existing CSV/JSON scientific table and aggregate artifacts compared with the pre-sync backup were byte-identical. No research findings were recalculated for this publication.
- The public payload is approximately 3.8 MB; the largest individual file is the approximately 606 KB query manifest. Raw responses, databases, caches, local configuration and unadjudicated item-level evidence remain excluded.

The workflow in `.github/workflows/tests.yml` installs analysis dependencies, runs Python and JavaScript tests, validates publication links, verifies the generated dashboard payload and executes the public notebooks. The validation script can also inspect an exact Git tree with `python scripts/validate_publication.py --ref HEAD`.

## Reproduction boundaries

See [data access](DATA_ACCESS.md) for public-only reproduction, exact frozen-input requirements and alternatives for excluded data. Public notebooks verify aggregate consistency; they cannot independently regenerate award-level findings without the frozen records. No private evidence was deleted, and its exclusion does not change the published summary counts.

The [original pilot validation](../reports/VALIDATION.md) records the earlier research run. This document records the later publication checks. Repository synchronization does not submit a proposal or metadata corrections to OpenAlex, and it does not authorize paid API use.
