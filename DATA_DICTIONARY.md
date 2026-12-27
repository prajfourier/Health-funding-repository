# Dataset schema 2.0

## Linked study release 1.0.0

The [manifest](research/results/manifest.json) distinguishes the original schema 1.0 extract and five subsequent API observations. All timestamps are UTC. The private source_hash identifies the parent pilot for the analysis, including independent search samples. The individual supplement hashes identify their own content. A counted link is an observed award–work pair.

| File or field | Unit and meaning |
|---|---|
| Private works.json | One W ID, publication year, OpenAlex type, retraction and nullable OA flags, access category, awarded G IDs, reported authorship count, authorships lacking matched institutions, distinct institution IDs and country codes. No personal names retained. |
| Private funders.json | F ID, display name and nullable registry country code |
| Private keyword, topic and intersection files | One G ID per query, primary topic and ID, start year, amount availability, research flag, recipient and institution code sets and funder ID |
| Private issues.csv and issues.json | One flag per triggered record and rule. record_id, rule, status, description, source, provenance, verification and structured evidence. IDs may recur across rules. |
| pilot.json | Summary with linkage, access, institution and audit counts, and tables corresponding to each public CSV |
| coverage, provenance, funder_names | Award groups, metadata counts, percentages missing, scope flags, evidence types and five-field coverage. Other feeds excludes hrsa_data_warehouse. |
| values, concentration | Conditional nominal USD distributions and award-count concentration among matched funder IDs. HHI uses unit shares. |
| completeness | Present and null records per original field. A fallback URL counts as present. |
| publication_year, oa_by_amount | n counts articles and reviews. known and missing refer to OA status. open is a subset of known. all_works includes all types. since_2020 includes 2020. |
| links_by_amount | Award counts and number with any matched work by amount availability and scope |
| income, search_geography | Exclusive country buckets per specified unit with a denominator repeated for each category |
| author_countries | Papers with at least one matched author institution in a country. Countries overlap. |
| searches, overlap | First-page series per strategy, reported API total, sample counts, pairwise shared and union ID counts |
| audit_counts | Nonempty rule counts. A flag never implies an independently confirmed error. |

The following sections cover the general extractor and local dashboard.

Legacy 1.0 synthetic fixtures remain supported. One row represents one unique OpenAlex award ID. Null means unavailable, not zero; absent legacy fields are also unavailable. Empty arrays mean no entries returned, not proven absence in reality.

| Fields | Type and interpretation |
|---|---|
| id, title, funder, funder_id, funder_award_id | Nullable strings except unique required id |
| year, end_year | Nullable integer start/end year |
| start_date, end_date | Nullable source ISO dates; no imputation |
| amount, currency | Nullable original numeric amount and currency code; never sum mixed currencies |
| amount_usd, amount_usd_basis | Nullable source-converted nominal amount and conversion evidence |
| amounts_by_year | Source annual entries, retained without aggregation |
| topics, primary_topic | Original ranked topic objects including scores and hierarchy; array order retained |
| topic, field, domain | Primary-topic display labels for legacy charts |
| recipient_countries | Original country evidence objects including any shares/basis; no assumed allocation |
| recipient_organizations, institution_awarded | Original organizations and matched institution objects |
| country, country_basis | Single reported country preferred; institution proxy fallback; Multiple or null otherwise |
| parent_awards, child_award | Source parent IDs/relationships; component/sub-award exclusion flag |
| research_scope, scope | Full source scope evidence and nullable is_research convenience value |
| provenance, source_url | Source provenance and landing-page/DOI/award-ID fallback; not independent verification |
| linked_outputs | Nullable source output count; zero does not prove no outputs |

Envelope: schema_version, dataset_type, generated_at, source, query, notes, raw_records_retrieved, records, manifest. Manifest records extractor version, endpoint, exact query, retrieval time, count, selection rule, classification versions (null until supplied), and SHA256 of UTF-8 JSON records serialized with Python sort_keys=True, ensure_ascii=False and default separators. This detects changes but cannot reproduce a mutable upstream snapshot without a retained local extract.

Runtime validation checks unique IDs, finite numbers and evidence array types. It is a structural contract, not semantic verification of upstream evidence. All original nested evidence is retained without interpreting unrecognized keys.

Classification reference: version, source, effective_date, health (topic ID -> label), income (country code -> group). References are user supplied, explicitly dated, and exported with audit registers. The default income mapping uses the World Bank FY2027 table. There is no default health taxonomy.

Audit export includes stable issue ID, award ID, issue, verification status, editable source evidence, provenance when available, dataset type and manifest. Review status is user asserted. Missingness checks are not proof of metadata errors.


## Equity evidence

Extractor 2.1 adds optional `researcher_affiliations` to schema 2.0. Entries pair a two-letter country_code with basis investigator_affiliation or investigator_institution_match. They are unique country and basis pairs across the investigator list. They cannot be used to count researchers. Checkpoints from previous extractor versions require a fresh run.

The separate local evidence JSON uses the [synthetic example](docs/demo-geography.json) format. Set dataset_type to openalex_api_pilot for real data, supply a version and list records with the following fields.

| Key | Meaning |
|---|---|
| id | Exact award ID in the loaded dataset |
| kind | affiliation for an investigator's work institution or site for a documented research location |
| country_code | Uppercase two-letter country code. Repeat entries for additional countries |
| source | Nonempty citation, preferably document identifier, section, date and reviewer reference |
| status | verified, asserted by the reviewer. Software validates the format only |

One invalid entry rejects the entire import. A new import replaces the previous review file. The dashboard combines reviewed affiliation countries with extracted ones. Different countries remain multiple. Research locations come only from reviewed site entries. Review files stay in memory until removed or the dataset changes. Use a version unique to the evidence file and retain that file locally for replication.

In exports, classified counts records assigned to one mapped country. Each group partitions awards into child, unknownHierarchy, known and missing. The last two count eligible amounts only. Empty sums and medians are null in JSON and blank in CSV. The paired table includes only records with one classified country on each side.
