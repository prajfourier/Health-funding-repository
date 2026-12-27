# What can OpenAlex tell us about maternal health funding?

**Preliminary descriptive study · 22–23 December 2026 · version 1.0.0**

The largest source of uncertainty appeared before any analysis of funding amounts. Three plausible ways of searching for maternal health awards returned groups in which the share flagged as research ranged from **14.4% to 62.9%**. Source coverage also affected which awards had geography and which could be linked to publications. These findings support a feasibility study of metadata and retrieval. They do not support an estimate of worldwide investment or research productivity.

## Design and sample

We kept the 1,000 unique awards retrieved on 22 December using `search=maternal health`, without filters, in the order returned by the API (13,133 reported matches). We treated the original file as a frozen convenience sample. The next day we linked works and funder records by OpenAlex ID and conducted three separate searches. The comparisons were designed after inspecting the data. No independent eligibility or funder validation has taken place.

Of the original awards, 397 carried a true research flag, 456 a false flag and 147 no flag. A true flag alone cannot establish maternal health relevance. Unless stated otherwise, the linked publication analysis follows **all 1,000 awards**.

## Selection and source coverage

| Search on 23 December | API matches | Research flag true | Unknown flag | USD present | Awardee institution country available | Recipient country available |
|---|---:|---:|---:|---:|---:|---:|
| Keyword | 13,130 | 395 | 147 | 947 | 388 | 122 |
| Five primary topics | 11,672 | 629 | 216 | 915 | 693 | 131 |
| Keyword AND topic | 4,056 | 144 | 81 | 972 | 160 | 77 |

Every column after API matches uses the first 1,000 unique records per query. These samples overlap. The refreshed keyword set shared 996 IDs with the frozen extract. Among refreshed samples, keyword and topic shared 55, keyword and combined shared 642, and topic and combined shared 90. The combined API query ran before truncation. Intersecting two truncated lists would produce a different result.

![Research flags and geography coverage by search strategy](figures/search.png)

Using the FY2027 classification, the number with one matched awardee country in a low- or middle-income economy was 21/1,000 for keyword, 74/1,000 for topic and 8/1,000 for the combined query. The corresponding single-country denominators were 384, 692 and 157. Missing countries alone accounted for 612, 307 and 840 awards. These changes may reflect coverage, ranking and source composition as well as eligibility differences. Accuracy and recall require an independently screened reference set.

## Funding metadata and concentration

| Original field | Present | Missing | Missing share |
|---|---:|---:|---:|
| Funder name | 1,000 | 0 | 0.0% |
| OpenAlex funder ID | 998 | 2 | 0.2% |
| Funder award number | 1,000 | 0 | 0.0% |
| Nominal USD amount | 947 | 53 | 5.3% |
| Geographic assignment | 453 | 547 | 54.7% |
| Research scope | 853 | 147 | 14.7% |
| Start year | 990 | 10 | 1.0% |
| Primary topic | 992 | 8 | 0.8% |

Only 313 awards had all five core fields. Of those, 292 (93.3%) were flagged as research, versus 397/1,000 (39.7%) overall. Restricting the analysis to complete cases would change the population being described. One source, `hrsa_data_warehouse`, contributed 428/547 missing geographic assignments. Outside it, 119/572 (20.8%) lacked assigned geography.

![Within-source missingness](figures/missing.png)

The 998 awards with matched funder IDs mapped to 105 funders. The Health Resources and Services Administration accounted for 432/998 (43.3%), and the five largest accounted for 612/998 (61.3%). The award-count Herfindahl index was 0.2001 on a 0–1 scale. For the 395 identified research-flagged awards it was 0.0488, with the top five accounting for 161/395 (40.8%). Excluding the HRSA feed yielded 0.0389 among 570 identified awards. Source and funder are separate variables. The feed accounts for 428 records, while that funder has 432.

**Award amounts.** Removing 51 explicitly flagged child awards and 43 remaining records with missing amounts left 906 signed nominal values. The median was $1,383,398 (middle 50% $311,133–$4,622,727). Among 345 eligible research-flagged records the median was $369,255 (middle 50% $68,545–$1,191,332). Seven reported zeros and one negative amount were retained in the full analysis. Unresolved hierarchy and repeat-record questions limit interpretation of sums. No award value was assigned to individual papers.

## Linked publications and open access

The saved award counts summed to 1,118 links. The next day's reverse lookup yielded 1,110 distinct award–work pairs across 141 awards and 1,081 works. Five award counts changed. Twenty-seven works linked to more than one sample award. For 859 awards the lookup yielded no works. Incomplete linkage can produce this pattern even if outputs exist.

We retained **903 articles and 80 reviews** for the publication analysis. All 983 had a publication year and an open-access flag. Of these, 848 (86.3%) were open at lookup, comprising 400 gold, 193 green, 170 hybrid, 57 bronze and 28 diamond. The remaining 135 were closed. Including all work types gave 938/1,081 open (86.8%).

![Publication years and access status for 847 papers since 2014](figures/publications.png)

The annual series spans 1992–2026. The figure displays 847 papers since 2014. Counts fell from 59 in 2020 to 39 in 2022, then rose to 70 in 2023, 96 in 2024 and 144 in 2025. The incomplete 2026 observation contains 129. These counts depend on award age, reporting lags, sample selection and linkage. They cannot establish a trend in global funding. Eleven publications predated all their linked sample start years and warrant attribution checks.

## Do papers differ when award amounts are missing?

| Availability across linked sample awards | Papers | Open | Article type | Published from 2020 onward |
|---|---:|---:|---:|---:|
| Every USD amount recorded | 917 | 788 (85.9%) | 849 | 550 |
| Every USD amount missing | 66 | 60 (90.9%) | 54 | 42 |
| Mixed availability | 0 | — | — | — |

The difference in observed OA shares was **+5.0 percentage points** for missing versus recorded amounts. Removing each of the 139 paper-linked awards and all papers attached to it in turn yielded differences from +1.0 to +12.3 points. This range measures sensitivity to individual awards. It is not a confidence interval. The smaller group, shared grants, publication year, OA policies and source mix limit interpretation.

Selection into the linked subset also matters. In the full sample, 133/947 awards with recorded amounts and 8/53 without amounts had a linked work. Within the research-flagged subset these counts were 125/349 and 8/48. Analyses conditional on having publications therefore describe a selected subset. No causal effect is estimated.

## Whose geography is visible?

- **Funder location.** OpenAlex returned 105/105 requested funders. Of 1,000 awards, 984 linked to a high-income funder country, four to a low- or middle-income country and 12 had no resolvable funder country.
- **Author affiliations.** The 983 papers contained 1,009 distinct matched institution IDs and 79 observed country codes. At least one matched US affiliation appeared on 598 papers, a UK affiliation on 122 and a Canadian one on 101. These counts overlap.
- **LMIC participation.** Of 977 papers with mapped affiliation countries, 210 (21.5%) included at least one LMIC affiliation. Of those 210, 188 also had a high-income affiliation. Only six papers had no mapped country. Assigning none or all of those six to LMIC participation gives 210–216 of 983 (21.4–22.0%), conditional on all other affiliations being complete and correct. That assumption is restrictive. A further 178 papers with a country had at least one authorship without a matched institution.
- **Award geography.** In the original extract, 122 assignments used recipient evidence and 331 used institution proxies. The legacy format preserved only the chosen basis. Investigator identity, author leadership, beneficiary country and actual research sites cannot be inferred from those assignments. No verified site file was available.

An author affiliation on a linked publication does not establish investigator status or who controlled the budget. These measures cannot determine whether funding matches population need.

See [methods](METHODS.md), [audit](AUDIT.md), [limitations](LIMITATIONS.md), [full tables](results/) and [roadmap](ROADMAP.md).
