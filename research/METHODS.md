# Study methods · release 1.0.0

## Design and estimands

This exploratory secondary analysis describes the composition and metadata coverage of a bounded OpenAlex Awards retrieval. The primary unit is an award G identifier. Distinct IDs can describe related projects. An edge is a unique (award ID, work ID) pair. A publication is a unique W identifier with type article or review. We count neither authors nor independent funding transactions. Research eligibility was not adjudicated.

The input file was frozen on 22 December 2026 UTC. It contains the first 1,000 records obtained for the unquoted text search `maternal health`, empty filter, API order, no date or scope restriction. All 1,000 submitted IDs were unique. The original file reports a total of 13,133. The original page logs, rank scores and ordering specification are unavailable. The file hash in [manifest.json](results/manifest.json) identifies this exact input.

## Retrieval and linkage

On 23 December, we sorted distinct short IDs, batched up to 100, joined them with OR and queried [OpenAlex Works](https://help.openalex.org/data/works/) using `awards.id` for every original award, including zero-link awards. We queried [Funders](https://help.openalex.org/data/funders/) using `openalex_id` for non-null funder IDs. Pages hold up to 100 rows. The manifest contains endpoint, selected fields, page numbers, batch sizes via counts, observation times and input hashes. Counts per batch can overlap. Full parameters and a minimal projection of the results remain in private cache files. There are 16 work pages, two funder pages and 30 search pages. This implementation limits each work batch to 10,000 results and stops if exceeded.

We reviewed repeated work IDs across batches for equality of the retained fields and kept one copy. We intersected each work's award list with the pilot frame before counting links. The saved output counts are retained independently. The reverse lookup cannot identify acknowledgement links that OpenAlex has never indexed. We did not infer that each linked work is about maternal health.

## Selection sensitivity

The [Awards schema](https://help.openalex.org/data/awards/) supplies the primary topic, recipient countries, matched awardee institutions, research scope and funding measures. The post hoc primary-topic dictionary v1 uses five maternal labels encountered in the text search. Topic IDs were resolved from the refreshed records.

| ID | Primary topic |
|---|---|
| T10209 | Global Maternal and Child Health |
| T10453 | Maternal and Perinatal Health Interventions |
| T10786 | Maternal Mental Health During Pregnancy and Postpartum |
| T11389 | Maternal and fetal healthcare |
| T12741 | Maternal and Neonatal Healthcare |

We used `search=maternal health`, `filter=primary_topic.id:T10209|T10453|T10786|T11389|T12741`, and both parameters together. Each query used default ordering, pages 1–10 at 100 records per page. The 1,000-record ceiling applies separately. We compared total match counts, sample intersection and union sizes, research status, amount availability, distinct funders and geography. Topic-only ordering can differ from search relevance. The list omits some relevant pregnancy topics and includes broader child health. The codes are a sensitivity definition with no claim of validation.

## Measures and uncertainty

- Completeness uses non-null observations over the full eligible group. False and zero are observed. Core fields are geography, research scope, amount, primary topic and start year. Schema omissions are not measured as upstream missingness.
- Funder concentration uses the share of awards for each known funder ID, conditional on a matched ID. HHI is the sum of squared shares. The largest five shares are aggregated without merging parent and subsidiary funders. Name tables use exact display strings. Sensitivities restrict to true research flags and omit the largest provenance feed separately.
- Nominal award summaries omit explicit child records, then missing USD values. Quantiles interpolate at zero-based rank (n−1)p. Zeros and negative values are retained. Monetary availability comparisons include child records because the variable is presence of a field. There is no allocation of a grant amount to publications.
- Publication year describes the work. Missing years are reportable separately. The annual figure starts in 2014 for readability. Full observed years are in the CSV. Unrepresented years were not imputed. OA is the returned is_oa flag at retrieval, with status categories recorded as given, regardless of when a copy was deposited. We retain all returned publication types for the broader sensitivity. No article or review was flagged retracted.
- For each article or review, we distinguish all known, all missing, and mixed USD availability across its linked **sample** awards. Non-sample awards do not affect classification. The OA contrast subtracts the all-known share from the all-missing share. For each paper-linked award, we removed all its associated papers, including shared papers, and recomputed the contrast on the remaining papers. The minimum and maximum of defined contrasts assess influence. No sampling variance or causal interpretation follows from this exercise.
- The API returned institutional identifiers and countries within authorships. We used unique matched institution IDs and the union of observed countries per paper. Country-specific participation counts each paper once per country. These totals overlap. A separate mutually exclusive table assigns one country, multiple countries, missing or unclassified. A paper can involve several LMIC countries without involving a high-income country.
- The [World Bank FY2027 classification](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups) is held fixed across years. LMIC includes low, lower-middle and upper-middle income. The observed any-LMIC proportion uses papers with at least one classified country. Bounds vary the six papers lacking mapped countries only. Missing institutions on partially observed bylines could also affect classification.
- Funder country is a current registry attribute joined by F ID. The frozen award country prioritizes recipient evidence, then institution proxies. The refreshed searches retain the two fields independently. Neither supplies verified research sites. Investigator affiliations, author bylines, place of performance and beneficiary location are distinct constructs.

## Reproduction and checks

Use [the root instructions](../README.md). This is a post-inspection protocol. Inputs and code are separated from review judgments. The analysis rejects input drift, compares requested and expected ID sets, checks distinct identities and work membership, and reconciles paper totals. The private register is regenerated from scratch and any adjudications should be stored separately. Public notebooks validate aggregate subtotals without the raw inputs. A fresh live retrieval is a new observation and cannot substitute for the pinned snapshot.
