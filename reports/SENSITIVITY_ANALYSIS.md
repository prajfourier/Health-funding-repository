# Definition sensitivity

[Population counts](tables/population_counts.csv) compare four exact query definitions within 2015–2025. Primary selects `primary_topic.id`; any selects `topics.id`; keyword uses the explicit domain search; combined is **any-topic AND keyword**, not a union. Primary-topic and any-topic populations are not confined to the four health-science fields. Counts are separate API observations and may drift between requests.

| domain | strategy | population_count |
|---|---|---|
| maternal_newborn | primary | 3322 |
| maternal_newborn | any | 9250 |
| maternal_newborn | keyword | 21391 |
| maternal_newborn | combined | 4962 |
| hiv | primary | 17613 |
| hiv | any | 27931 |
| hiv | keyword | 29339 |
| hiv | combined | 20327 |
| tuberculosis | primary | 5425 |
| tuberculosis | any | 7698 |
| tuberculosis | keyword | 5988 |
| tuberculosis | combined | 4550 |
| malaria | primary | 3961 |
| malaria | any | 5033 |
| malaria | keyword | 5489 |
| malaria | combined | 3836 |
| cancer | primary | 73480 |
| cancer | any | 151942 |
| cancer | keyword | 128241 |
| cancer | combined | 78846 |
| mental_health | primary | 14261 |
| mental_health | any | 36191 |
| mental_health | keyword | 43687 |
| mental_health | combined | 12895 |

[Local sensitivity](tables/local_definition_sensitivity.csv) compares primary, secondary-topic-only and keyword-only strata **within the keyword samples**, including known money and recipient geography. This does not measure the funding distribution among topic-only records outside the keyword frame. The six samples overlap and their union is not a self-weighting population sample. No significance tests or global extrapolations are reported.

[Classification review sample](../docs/DATA_ACCESS.md#private-review-artifacts) uses deterministic hash selection of up to three records per domain/entity/topic-overlap stratum. It supplies titles, source pointers, stratum sizes and blank human-review fields. Independent classification accuracy evaluation has **not** been completed. Reviewers must examine descriptions, not only titles, and retain ambiguous cases. Weighted precision would require stratum weighting and uncertainty; recall needs an independent reference frame.

An [AI-assisted first-pass screen](../docs/DATA_ACCESS.md#private-review-artifacts) examined one award per observed domain/overlap stratum: 18 records, with 11 provisional research-relevant decisions, four uncertain cases, one research-support conference and two delivery-only or incidental-mention exclusions. This post hoc single-reviewer screen is not a gold standard or a precision estimate. It identifies concrete failure modes: an HIV keyword match whose stated targets are other virus families, and a mental-health topic match funding arts outreach rather than a stated research study. Human adjudication remains pending. Several title-only decisions require source completion.

The provisional crosswalk is particularly restrictive for cancer and mental health. English keywords, broad full-text search and ambiguous terms such as AIDS/depression may overinclude records. Topic assignment itself is model-derived. These limitations are findings about feasibility and scope, not validation of a final health taxonomy.
