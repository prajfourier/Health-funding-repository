# API contract and source review

Reviewed 27 December 2026 against official documentation and the executed query manifest. Endpoint success, parameter acceptance, raw schema and cost headers are empirical evidence; unsupported operations are retained as failures. API behavior can change.

| Source | Use |
|---|---|
| [Awards](https://help.openalex.org/data/awards/) | Amount/currency, nominal USD conversion, research flag, recipients, hierarchy, NIH fiscal-year entries and capped forward links |
| [Works](https://help.openalex.org/data/works/) | Independent output unit, award references, publication year and affiliations |
| [Funders](https://help.openalex.org/data/funders/) | Funding organization identity and location |
| [Institutions](https://help.openalex.org/data/institutions/) | Matched organization identity and country |
| [Topics](https://help.openalex.org/data/topics/) | Model-derived topic assignments and hierarchy |
| [Filtering](https://help.openalex.org/api/filtering/) | Year intervals, topic IDs and OR lists |
| [Grouping](https://help.openalex.org/api/grouping/) | Include unknowns, multi-valued memberships, at most 200 groups per page; groups_count is page-local |
| [Paging](https://help.openalex.org/api/paging/) | Supported page size 100; cursor continuation requires a free key; stable sort and drift caveats |
| [Authentication](https://help.openalex.org/api/authentication/) | Bearer key, free allocation, remaining-budget and request-cost headers |
| [Example costs](https://help.openalex.org/access/example-costs/) | List/filter 0.0001 USD/call, search 0.001 USD/call; grouping inherits query rate |
| [WHO ICD-10 2019](https://icd.who.int/browse10/2019/en) | Recognized disease-category anchor; research topics need an independently reviewed crosswalk |
| [World Bank income groups](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups) | Current and historical classification references; existing local mapping retained as fixed sensitivity |

The live count stage tests primary-topic, any-topic, keyword and combined filters for awards and works. The sample stage tests `sample=100,seed=20261227` against separately counted populations. Registry hydration tests funders and institutions. Topic discovery tests the topics endpoint. Grouping tests year, funder, topic, recipient country, affiliation country, output type and funding metadata availability where accepted. `amount_usd_basis` is a conversion-availability grouping, not an award monetary sum. Schema and grouping failure status must be inspected in the manifest before reuse.

No constant-price conversion, expenditure accounting or external grant reconciliation is implied by successful API requests. Complete reverse award-output linkage and high-volume cursor performance remain to be tested with appropriate free access.
