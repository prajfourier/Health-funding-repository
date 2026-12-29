# Independent classification review protocol, version 2

Use the locally generated `output/evidence-v2/classification_review_90.csv`. It contains real OpenAlex award metadata and must be reviewed before public release. Recreate it with `python -m landscape.strengthen` after restoring the frozen inputs.

## Framework

The existing [ICD-10-informed definitions](../landscape/domains.json) remain frozen. The [WHO ICD-10 2019 browser](https://icd.who.int/browse10/2019/en) supplies disease boundaries, not a validated grant classifier. Maternal/newborn work spans O00–O99 and P00–P96; tuberculosis A15–A19; HIV B20–B24; malaria B50–B54; malignant neoplasms C00–C97; mental/behavioural disorders F00–F99. Prevention, mechanisms, diagnostics and health-system research can be relevant without a patient diagnosis. Cancer's current keyword `neoplasm` also captures benign disease; mental-health keywords omit many disorders. These are known review questions, not resolved mappings.

For each award adjudicate domain relevance and activity type separately:

| Decision | Inclusion rule |
|---|---|
| Research | Explicit question, systematic investigation, experimental or observational method, evaluation or evidence-generation objective relevant to the domain. Include preclinical/vector work with an explicit disease connection. |
| Service delivery | Routine delivery or procurement without an evident research/evaluation objective; exclude from the core research cohort. |
| Capacity building | Training, facilities or networks; retain as a separate funding category. Include in a broader sensitivity analysis only when research purpose is explicit. |
| Incidental mention | Disease appears in background, motivation or a list without a substantive project objective; exclude from the domain. |
| Mixed | Both research and service/capacity objectives; retain a mixed category, do not infer a monetary split. |
| Ambiguous | Insufficient title/description/source evidence or unclear activity; retain unknown pending adjudication. |

Award components are classified but excluded from conservative monetary aggregation when a parent is recorded. A parent relation is not evidence of an incorrect identifier or duplicate. Multi-domain projects receive multiple relevance decisions; monetary allocation across disease domains requires a stated fractional rule.

## Sampling and adjudication

Select 15 unique awards per domain (90 globally unique), balancing available primary-topic, secondary-topic and keyword-only strata by deterministic SHA-256 ordering and round-robin selection. Cross-domain duplicate awards are assigned once in prespecified domain order. This is a purposive balanced validation set within the frozen keyword samples, not a probability sample of all OpenAlex awards. Selection counts describe this procedure; no population precision, recall or confidence interval is justified.

Reviewers should assess source evidence before looking at the mechanical proposed classification. Record relevance (include/exclude/unclear), activity type, rationale, reviewer ID, review date and evidence URL. A second reviewer resolves disagreement; retain both initial judgments. All human fields start empty. Proposed classes only identify topic/keyword retrieval membership, never human-validated eligibility.

## Retrieval strategies

Topic-only, keyword-only and intersection counts already exist. The union is computed as topic + keyword − intersection only as a **cross-query estimate**, because observations were not simultaneous. Check intersection bounds and report observation timestamps. It is not a new exact API union census. A future validation sample must also include topic-only awards absent from keyword retrieval to evaluate the union. Recall requires an independent reference set and cannot be estimated from these samples alone.
