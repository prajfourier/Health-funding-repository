# Validation evidence

- v2: 33 tests passed.
- existing: 36 tests passed.
- 96 claim selectors and source hashes checked.
- 742 original files remain unchanged.
- Seven figures exist in SVG, PDF and 300-dpi PNG, with checked source hashes.
- Three blinded workbooks passed exact source-text round-trip, blank-decision, dropdown, frozen-pane, formula and worksheet XML-order checks. All six template views were rendered. Native Excel interaction is unverified.
- Notebook: executed_no_errors.
- Independent SQLite money/overlap checks and separate likelihood-optimizer regression checks passed; see `manifests/independent_verification.json`.
- Separate acquisition hashes and sampled keyword membership checks passed; see `manifests/topic_supplement.json`.

No human-review performance metrics or model predictions are present. No public push or release occurred. Detailed logs and limitations are in `manifests/`.
