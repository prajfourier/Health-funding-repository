# Award classification and geographic annotation rubric, v2.0

Use only the supplied title and description for the primary text-based comparison. Record source follow-up separately; never fill a textual gap from personal knowledge without marking that evidence source. All disease decisions are independent yes/no/uncertain decisions. An award can address several domains. Classify substantive objectives, not merely words in background sections. A negative or incidental mention is not positive disease relevance. No label implies that the entire recorded amount supports that disease.

| Label | Include | Exclude or mark uncertain |
|---|---|---|
| maternal_newborn | Pregnancy, childbirth, puerperium, maternal health and neonatal health through the first 28 days; relevant prevention, mechanisms and care research | General child health without explicit neonatal relevance; maternal species terminology unrelated to human health; unspecified reproductive health |
| hiv | HIV infection/AIDS, prevention, treatment, mechanisms, diagnosis and explicit HIV-related systems research | Other sexually transmitted infections alone; assistive aids; incidental HIV background |
| tuberculosis | Human tuberculosis, relevant Mycobacterium tuberculosis mechanisms, diagnostics, prevention, treatment and systems research | Nontuberculous mycobacteria alone; other respiratory infections; unspecified TB acronym |
| malaria | Human malaria, Plasmodium, and malaria-directed vector research, prevention and treatment | General mosquito research without explicit malaria relevance; other vector-borne diseases alone |
| cancer | Malignant neoplasms, oncology, prevention, diagnosis, treatment and directly relevant mechanisms or survivorship research | Benign neoplasms alone; generic cell growth; unqualified tumor terminology without evidence of malignancy |
| mental_health | Mental and behavioural disorders, including substance-use disorders, psychiatric symptoms and explicitly mental-health-focused interventions | Neurological disorders alone; nonpsychiatric depression; general wellbeing without mental-health intent |
| other_health | Substantive health objective outside the six domains, including broad health systems research | Do not infer health relevance solely from the funder's identity. May coexist with a specific domain if separate objectives justify it |
| non_health | Sufficient information affirmatively establishes no substantive health objective | Mutually exclusive with any positive health label; lack of information is not non-health |
| insufficient_information | Supplied text cannot support a reliable overall scope decision | Mutually exclusive with positive health/non-health labels in the main evaluation; use per-domain uncertainty for partially informative cases |

These are proposed operational definitions requiring author/domain-expert approval. Research prevention and capacity objectives need not correspond to a burden cause. Mental health deliberately includes substance-use disorders, making a burden mapping to mental disorders alone incomplete. Maternal mental health can legitimately receive two labels. An explicit human-disease mechanism can justify basic/animal research relevance; the organism alone cannot.

## Purpose is a separate judgment

`research`: systematic investigation designed to generate generalizable knowledge, including trials, basic research and implementation research with an explicit evaluative design. `infrastructure_capacity`: research facilities, data resources, training or networks without a clear primary investigative objective. `implementation_service`: delivery, procurement or rollout without an explicit knowledge-generating design. `mixed`: substantive research and other purposes coexist; do not invent financial fractions. `nonresearch`: a clearly described activity outside these research-support purposes. `uncertain`: insufficient evidence. Do not equate an OpenAlex research flag with the reference judgment.

## Evidence and uncertainty

For each positive or uncertain disease decision, provide an exact quote in the evidence field, prefixed with the domain code. Record the purpose quote separately in that field. Quotes must occur in the supplied text. Explain uncertainty briefly; confidence is an annotation judgment, not a calibrated probability. Leave unreviewed cells blank. Use `uncertain` for reviewed but unresolved cells. Date and identify the reviewer. Set `human_independent=yes` only for an actual human review completed without viewing predictions or another reviewer's judgments. AI-generated labels never satisfy this declaration.

## Independent review and adjudication

Distribute only `reviewer1.xlsx` to reviewer 1 and `reviewer2.xlsx` to reviewer 2. Their records contain no retrieval classifications, topic predictions, monetary amounts, sample strata or coordinator key. Identical source text is unavoidable and not a prediction leak. Reviewers must not exchange judgments until both copies are returned. Use a separate adjudication workbook to retain consensus and rationale. Do not send the coordinator key or prior 90-record export to blinded reviewers. The original 90 records are preserved byte-for-byte separately. Reviewer copies are never overwritten on rerun.

The probability design is conditional on the fixed original review set: those records form a certainty stratum, with stratified random sampling of the remaining frozen frame. The weights do not make the original keyword sample representative of OpenAlex. Complete both independent reviews and adjudication before calculating validation metrics. The supplied evaluator refuses missing/uncertain reference labels instead of treating them as negatives. Report unresolved cases; if an assessable subset is required, amend the analysis plan and define its narrower frame explicitly.

The coordinator also retains a separately dated topic-only appendix. Its selected records are mixed into the blinded order but evaluated separately, descriptively, with unit weights. It must not be pooled with the frozen-frame probability sample to estimate a single population accuracy or recall.

## Geographic roles

Annotate `lead_recipient_institution`, `collaborating_institution`, `research_implementation`, `beneficiary_population`, `financial_recipient`, or `ambiguous_unspecified` separately. A place may occupy several roles only with separate evidence. Use ISO 3166-1 alpha-2 country codes where a country is established. Retain region/subnational text with a null country code when unresolved. Do not force disputed or historical locations into current codes.

For each role give the exact quote, original place string, country code if supported, and status `explicit`, `inferred` or `uncertain`. Distinguish an explicit country name from an explicitly established role: a country's appearance in background text proves neither implementation nor a transfer. A financial-recipient role requires explicit financial language connecting the entity/location to the award. Institutional headquarters, funder country and author affiliation are not proxies for implementation.

## Disagreement taxonomy

Use one or more of `incidental_mention`, `multidisciplinary`, `broad_ambiguous_terminology`, `negation`, `insufficient_description`, `restrictive_crosswalk`, `potential_topic_assignment`, `infrastructure_capacity`, `implementation_service`, `none_identified`, `uncertain`. Initial reviewers can annotate textual features. Only after independent review may a coordinator relate these features to method disagreements. Use “disagreement” or “candidate issue” before adjudication. Do not publish raw quotes or personal details until provenance/licensing and disclosure have been reviewed.
