# Metadata quality observatory

The new raw-record screens produced **429 observations** and a **30-record priority queue**. [Full issue register](../docs/DATA_ACCESS.md#private-review-artifacts) · [Priority records](../docs/DATA_ACCESS.md#private-review-artifacts) · [Field availability](tables/missingness.csv).

Each issue contains an OpenAlex ID, observed evidence, raw response hash, source link, category, verification status and correction procedure. Ordinary missing information, suspected inconsistencies and documented API truncation are separate. **No suspected issue is automatically a verified discrepancy.** A correction value is never invented.

Empty recipient, topic and output lists are availability observations. Empty parent lists do not prove that no parent exists; hierarchy coverage cannot be quantified against a complete ground truth. The omitted-field count distinguishes uncaptured schema from returned empty values. An API result is not an independent source check. The frozen study's 1,137 flags remain a separate historical register.

Three CORDIS control awards were checked against official project pages: [795635](https://cordis.europa.eu/project/id/795635), [731046](https://cordis.europa.eu/project/id/731046) and [642434](https://cordis.europa.eu/project/id/642434). All 15 compared grant-number, original amount, currency and start/end-date fields agree. These are source agreements, not discovered discrepancies. The small accessible control set is not representative; browser-returned source pages may be cached. USD conversions and beneficiary allocation were not independently verified. [Field comparisons](../docs/DATA_ACCESS.md#private-review-artifacts) are regenerated from `landscape/external_evidence.json` using `python -m landscape.external`.

## Investigation protocol

Prioritize date/value inconsistencies and identifier collisions, then sample missingness by provenance and include unflagged controls. Compare the same grant number, recipient, funding period and reporting unit against funder pages, Crossref grant records or Europe PMC acknowledgments. Record retrieval date, exact field values and evidence locator; distinguish funder-source omissions, index transformations, legitimate amendments and snapshot drift. Two reviewers should adjudicate proposed corrections. No issues have been submitted externally. Source-access attempts and any confirmed comparisons are recorded separately in `external_checks.csv` when available.
