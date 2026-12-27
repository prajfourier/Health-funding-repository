# Local viewer and legacy award methods

For the linked research study see [the current protocol](research/METHODS.md), [findings](research/REPORT.md) and [audit](research/AUDIT.md). The notes below describe the original award viewer and its exploratory design. The synthetic fixture has no bearing on the linked results.

## Scope

The starter application is an exploratory search-based award viewer. For the proposal, use it to demonstrate feasibility, not to make population-level claims. The actual research must establish a documented health-research inclusion rule, a bounded time interval, a crosswalk to an existing topic or disease classification, and sensitivity analyses.

## Unit of analysis

One unique OpenAlex award identifier is one dashboard observation. This is not automatically a unique funding transaction or a grant-year. Different records may represent related parent awards, sub-awards or project components. Related records or duplicate identifiers can require additional adjudication.

## Monetary fields

Use the documented `amount_usd` value as recorded, nominal USD and retain `amount_usd_basis`. Do not treat missing amounts as zero. The prototype sums values only for rows without an explicit component or sub-award relationship. Incomplete hierarchy metadata means the sum is potentially biased and should not be presented as global funding or spending. Annual cash disbursements, inflation adjustment and actual expenditures require different data and validation.

Report amount availability as (known amounts)/(all selected records) beside monetary summaries.

## Geography

Prefer available `recipient_countries` codes; otherwise use the country codes of matched `institution_awarded` records as a proxy. Assign a record to one country only when there is one distinct country code in the selected basis; multiple codes are assigned to a "Multiple" bucket and missing codes remain missing. This avoids multiplying award counts. The approach is not a method for allocating funding amounts across countries and is not proof of where a research activity is conducted.

For a thesis, validate the geographic proxy, add a versioned World Bank income classification and examine sensitivity to the source evidence. Keep country coverage and unknown assignments visible.

## Research scope and topics

The starter extractor records OpenAlex's primary topic and research-scope flag when available. It does not automatically infer that every result from a text search is health research. Pilot filters and visualizations are descriptive. A mature methodology should use audited health topic mappings and a broader inclusion strategy, retain unclassified records, and test how categories affect conclusions.

## Metadata quality audit (next iteration)

Define an audit protocol before inspecting results. For example, randomly select 30–50 awards from two named funding-source strata and compare them to original funder data. Record matching criteria and unresolved matches. Track:

- Is the award identifier verifiable?
- Does the project title agree?
- Are award dates and award amounts available and comparable?
- Are recipient institution and country accurately represented?
- Are possible parent/child relationships identifiable?
- Is the assigned primary topic a reasonable description of the project?

Do not infer errors from unmatched records alone. Distinguish missing source metadata, differences in reporting units, timing mismatches, harmonization gaps and confirmed errors. Record clear evidence and reproduce queries before submitting any issue to OpenAlex.

Proposed audit columns:
`openalex_id, funder_award_id, comparison_source_url, field, openalex_value, source_value, comparison_date, resolution_status, note`

## Suggested pilot figures

1. Award count by primary topic and by funder.
2. Award country assignment and clearly identified unresolved/multiple-country records.
3. Completeness rates by field and by data provenance.
4. Award count by start year (not annual spending).

A useful application report presents the sample size, extraction query and date, coverage denominator, actual audit evidence and limitations. No empirical findings have been computed in the distributed synthetic demo.


## Observatory implementation assumptions (2.0)

- All summaries describe the selected convenience sample, including after filters. No estimates of global coverage, equity, or total spending are produced.
- Heatmaps show present and missing counts for each funder, provenance and start-year group. False and numeric zero are known values. Presence does not establish accuracy; an empty result has no estimated completeness percentage.
- Geographic markers use approximate country label anchors, with every unplotted country listed. Multiple-country records are not fractionally counted. Recipient shares are preserved for audit but not assumed to describe funding shares. Institution locations are proxies, not study settings.
- Health classification uses only the primary topic ID against a user-supplied versioned reference. All ranked topics remain available in the extracted dataset for sensitivity analyses. Income groups use the bundled or supplied reference date, not award-year classifications; unmatched and multiple-country rows remain Unclassified.
- Audit statuses start unverified. Human edits persist only during the current dataset session and must be exported before closing. Evidence text is user supplied and is not automatically authenticated.
- Resume uses the same query, limit and saved next cursor, deduplicating IDs. Pages are checkpointed atomically. API records can change between pages or resumed sessions; this is not a frozen source snapshot. No API key or full raw response is written. Checkpoints contain normalized real records and must remain local.
- Existing legacy demo fields absent from version 2.0 are reported missing, never fabricated. Dataset manifests are absent for legacy imports.
- Source schema checked against https://help.openalex.org/data/awards/ on 2026-12-23. Live extraction has not been empirically validated in this change.

## Research roadmap

1. Preregister health-topic inclusion, sensitivity thresholds and sampling frame; review versioned reference sources and terms.
2. Validate stratified awards against funder records, recording reviewer agreement and evidence dates.
3. Add complete offline country geometry after license review, historical income crosswalks and multi-country sensitivity analyses.
4. Expand semantic schema checks and browser CI, then test large extracts and upstream schema drift.
5. Report coverage and selection bias before any substantive research interpretation. Publish real-data samples only with explicit approval.


## Global health equity module

This descriptive comparison uses the [World Bank FY2027 classification](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups) as a fixed reference from July 2026 for every award year. The offline mapping in assets/income.js encodes the four published groups, with XK for Kosovo and GG and JE for the Channel Islands. An imported nonempty income mapping replaces the default in full. Unmapped countries remain unclassified. The classification describes economies, and cannot identify the income of individual researchers or beneficiaries.

The module defaults to the true research flag within the current dashboard filters. False and unknown are counted separately and can be included through the all-awards control. The existing country filter and map use the mixed recipient and institution assignment. Leave that filter clear for comparisons without geographic preselection. Surrounding charts and map cover all filtered records.

The [OpenAlex Awards dictionary](https://help.openalex.org/data/awards/) distinguishes investigators, recipients and awardee institutions. Four parallel views use different country evidence.

- Recipient uses recipient_countries. Its basis may include organizational addresses or performance locations. The legacy file retains only a coarse source label.
- Institution uses institution_awarded. Legacy rows supply only the selected basis, so an unavailable second basis cannot be reconstructed.
- Affiliation uses investigators' recorded two-letter affiliation countries, falling back per investigator to the countries of their matched institutions. Lead, co-lead and other investigators are pooled without weighting. No names or ORCIDs are needed. These affiliations do not establish research locations.
- Research location requires reviewed evidence of where research took place, such as a protocol, site register or fieldwork report. No inference is made from award titles, investigators, awardees, recipients or performance addresses alone. For a multisite study record each confirmed country. Record an affiliation only when it is attributable to an investigator on that award.

Each dimension counts an award once. Only one distinct observed country qualifies for an income group. Multiple countries stay separate even when they share an income group. Evidence can be incomplete. The paired comparison groups the intersection with one classified country for affiliation and one for site. Counts describe awards associated with each pair. They cannot establish cross-border transfers, researcher leadership, local expenditure or fairness relative to health needs.

Nominal sums and medians use known signed USD amounts for explicitly non-child records. Values are rounded to cents for aggregation. The median averages the two central values for even groups. The chart scales absolute group sums to the largest classified magnitude. No money is split, imputed or counted across dimensions in a combined total. Small groups, uneven reporting and a convenience sample limit inference.
