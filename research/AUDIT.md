# Metadata quality audit

**1,137 unverified flags on 690 of 1,000 award records and 237 of 1,081 works.** Multiple flags may refer to the same record. There has been no manual adjudication and the proportion of actual errors is unknown.

[Counts by screen](results/audit_counts.csv) · [Rule definitions](../study/audit.py) · [Cross-snapshot checks](../study/reconcile.py)

| Observation | Records | Interpretation and first check |
|---|---:|---|
| Missing assigned award geography | 547 | Check recipient fields and institution matching in the original feed. |
| Missing research flag | 147 | Check whether the source supports classification. |
| Missing USD | 53 | Check original currency, award dates, reporting basis and coverage. |
| Missing start year / primary topic | 10 / 8 | Check source dates and the available title and description. |
| Missing funder ID | 2 | Inspect bilingual names and registry aliases before proposing a match. |
| Negative value / future start | 1 / 1 | Check amendments and planned awards. |
| Candidate duplicate | 84 | Fourteen clusters match on normalized title, funder, start year and amount. Compare recipients, project numbers, subprojects and renewals. Keep each ID pending adjudication. |
| Link count changed | 5 | The saved total exceeded the reverse-link count by eight. Check ID merges, attribution and retrieval timing. |
| No authorships or incomplete institution matches | 228 | Across all works, 28 had no authorships and 200 had an unmatched authorship. Check work type and byline applicability first. |
| No matched author country | 40 | Inspect raw affiliation text and the institution registry. This includes non-publication works. |
| Publication before all known linked starts | 11 | Among 983 articles and reviews, check dates, earlier funding periods and acknowledgments. |

The ID and name screens found no missing award numbers or names, malformed or repeated OpenAlex award IDs, repeated normalized funder-number pairs, conflicting normalized funder labels, or discrepancies against the returned registry names. All 105 queried funder IDs resolved. A clean screen cannot rule out incorrect matches, aliases without identifiers or upstream duplicates. The frozen input predates this audit, so it cannot detect IDs dropped before extraction.

## Reproducible verification

Run `python study/run.py` with the private inputs to write `output/review/issues.json` and `issues.csv`. Each row carries a record ID, rule, description, evidence, provenance where available, a source pointer, verification procedure and unverified status. Records without valid IDs use their input position for the ID check. The complete query log stays under data/linkage. Source pointers may resolve to the same OpenAlex record. They are leads for verification.

1. Prioritize identifier conflicts and negative amounts, then sample other rules and unflagged records by source. Freeze selection rules and denominators before looking up external evidence.
2. Have two reviewers independently compare the same grant period, reporting unit, organization and amount against a dated funder record. For works, inspect the publication, grant acknowledgment and affiliation statements.
3. Keep decisions in a separate private ledger keyed by snapshot hash, record ID and rule. Include reviewer, date, evidence locator, observed values, agreement and resolution. Separate source omissions, legitimate exceptions, unresolved matches and verified discrepancies.
4. Resolve disagreements before estimating positive predictive value or reporting examples externally. No corrections or issue submissions were made.
