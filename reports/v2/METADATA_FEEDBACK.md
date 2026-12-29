# Metadata feedback brief — for discussion, not submitted

The frozen six-domain sample has 429 observations and a 30-record priority queue. Most observations concern absent fields rather than confirmed errors. Version 2 selects 174 category/funder and hierarchy/geography observations for further review; this selection is not a discrepancy count. An exact within-funder award-identifier collision screen found zero collisions among 580 awards. It does not rule out fuzzy duplicates, alternate identifiers or parent/component overlap.

## Source comparisons

| Evidence | Observation | Interpretation |
|---|---|---|
| Historical CORDIS checks, December 27 | 15 agreeing identifier/amount/currency/date fields across three projects | Useful positive controls; not a representative audit. The original evidence dates are retained. |
| ADA official project page, accessed December 29 | Grant identifier and start/end dates agree; award amount not displayed in the inspected page | Three new field agreements. A missing OpenAlex amount is not established as an indexing omission when the source page also lacks it. |
| NIH RePORTER API, accessed December 29 | Two component project records return fiscal-year award amounts of USD 593,055 (FY2024) and USD 265,022 (FY2021), while sampled OpenAlex amounts are null | Source amounts are available, but annual/component amounts are not directly interchangeable with a multi-year parent commitment. Candidate enrichment, not an approved replacement value. |
| NIH identifier structure | Source project numbers contain application-type/support-year notation and separate subproject IDs; OpenAlex uses normalized base-plus-component identifiers | A string difference alone is not an incorrect identifier. Matching application and component context must be retained. |
| NIH date checks | Three date fields agree; one end date differs (OpenAlex July 31, 2025; current NIH July 31, 2027) | Candidate discrepancy or subsequent extension; amendment chronology and source snapshot dates must be checked before correction. |
| FAPESP and Europe PMC browser attempts | Selected pages were inaccessible through the browser tool | No external value verified; no discrepancy asserted. |

Official sources: [NIH RePORTER API](https://api.reporter.nih.gov/), [ADA research database](https://professional.diabetes.org/research-grants), [CORDIS](https://cordis.europa.eu/). Record URLs, original values, source values, access dates, candidate correction fields and limitations are retained in the private `output/evidence-v2/source_evidence_register.csv`. Browser pages may be cached; NIH responses were retrieved directly and preserved locally. No third-party full text is included in the OpenAlex deposit candidate.

The structured register contains 29 field observations: 21 agreements (15 historical, six new), two amount-basis enrichment candidates, two identifier-normalization differences, one date discrepancy candidate, one unresolved source omission and two inaccessible-source checks. None is independently human-adjudicated.

## Proposed collaboration

Prioritize explicit amount provenance (fiscal-year versus multi-year commitment), component/parent relationships and identifier-normalization documentation. Keep reported recipient countries, resolved institution countries and implementation geography separate. Blank reported geography alongside an institutional country may reflect different source fields, not an inconsistency.

Before suggesting a correction, match the source grant, component, reporting year and amount basis; investigate amendments and snapshot dates; and obtain independent adjudication. Maintain positive controls alongside candidate discrepancies. No geography correction, duplicate deletion or monetary replacement is presently justified by these checks. Human review and additional cross-funder verification remain pending.
