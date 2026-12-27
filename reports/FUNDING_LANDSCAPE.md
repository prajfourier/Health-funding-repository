# Observed funding landscape



The deduplicated union contains 580 awards. 484 non-child records have USD values, totalling **USD 507639041.950000**. This is a diagnostic sample total, never worldwide expenditure. Missing amounts stay null. Reported zeros and signed adjustments are preserved. Explicit sub-awards and components are excluded; undocumented hierarchy and duplicate transactions remain possible. Shared titles and grant numbers are investigation candidates, not automatic merges.

Tables: [cohorts](tables/local_cohorts.csv), [start-year cohorts](tables/annual_awards.csv), [funders](tables/funder_concentration.csv), [linkages](tables/linkage_summary.csv), [work types and funding links](tables/work_metadata.csv).

Publication counts cannot be converted into money. The work sample comes from separate publication-year queries; it is not the complete output of the award sample. Shared sampling seeds and overlapping domains do not establish statistical independence. Forward award links are capped at 100 and stored as ID-only work stubs. Reverse links come from sampled full work records. Stub rows are excluded from observed-record counts and monetary analysis. Link evidence is retained separately and distinct pairs must be used for counts. A zero recorded link is not proof of no funded research.

## Equity framework

[Country allocation](tables/equity_country.csv) separates funder, reported recipient, matched recipient institution, investigator affiliation, investigator institution and work-author institution. Implementation location is unknown without independent evidence; no location is inferred from other roles. Each basis retains an Unknown category. Full counting gives one membership to each distinct country; fractional counting divides one record and its known amount among its distinct countries. This is an attribution convention, not observed budget distribution. Country-full memberships can count multiple countries in the same income group; they are not distinct full-count income-group awards.

[Income-group sensitivity](tables/equity_income.csv) uses the existing repository FY2027 classification as a fixed reference. The external World Bank page was consulted, but the complete local mapping has not been independently reconciled in this run. Historical annual classifications and need denominators remain unimplemented. No inequity ranking or claim about local spending is justified by these samples.

No inflation adjustment is applied. OpenAlex's USD conversion basis is retained. A future constant-price analysis needs a declared deflator, base year and commitment-versus-disbursement convention. NIH yearly source amounts are retained separately, never added again to project totals.
