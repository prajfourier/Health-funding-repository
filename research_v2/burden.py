"""Future-ready burden integration; refuses unbounded or incompatible inputs."""
from scipy.stats import spearmanr,rankdata
from research_v2.common import *

def check_gate(manifest):
    required=['complete_bounded_population','geographic_attribution_validated','financial_basis_aligned',
        'years_aligned','disease_crosswalk_approved','burden_population_inputs_verified','amount_coverage_adequate',
        'geographic_rows_mutually_exclusive','domain_allocation_conserves_money']
    failures=[x for x in required if manifest.get(x) is not True]
    if manifest.get('funding_frame') in [None,'equal_sized_keyword_samples']:failures.append('ineligible_funding_frame')
    if failures:raise ValueError('Burden analysis blocked: '+', '.join(failures))

def integrate(rows,manifest):
    """One row per nonoverlapping domain/country/period; burden must use counts, not rates."""
    check_gate(manifest)
    seen=set();out=[]
    for r in rows:
        key=(r['domain'],r['country_code'],r['period'])
        if key in seen:raise ValueError('Duplicate domain-country-period')
        seen.add(key)
        if r['funding_usd'] is None or r['dalys'] is None or r['population'] is None:raise ValueError('Missing required input')
        if min(r['funding_usd'],r['dalys'])<0 or r['population']<=0:raise ValueError('Invalid funding/burden/population')
        out.append(dict(**r,funding_per_daly=ratio(r['funding_usd'],r['dalys']),funding_per_capita=r['funding_usd']/r['population']))
    # Comparisons use domain totals in one declared period and geographic frame.
    periods={r['period'] for r in rows}
    if len(periods)!=1:raise ValueError('Use one matched period per analysis')
    domains={d:{'funding':0.,'dalys':0.} for d in {r['domain'] for r in rows}}
    for r in rows:domains[r['domain']]['funding']+=r['funding_usd'];domains[r['domain']]['dalys']+=r['dalys']
    ds=sorted(domains);fund=[domains[d]['funding'] for d in ds];burden=[domains[d]['dalys'] for d in ds]
    if len(ds)<3 or len(set(fund))<2 or len(set(burden))<2:raise ValueError('Insufficient variation for rank analysis')
    fr=rankdata([-v for v in fund]);br=rankdata([-v for v in burden]);rho=spearmanr(fund,burden)
    comparison=[dict(domain=d,funding_share=ratio(fund[j],sum(fund)),burden_share=ratio(burden[j],sum(burden)),
        funding_rank=float(fr[j]),burden_rank=float(br[j]),funding_minus_burden_rank=float(fr[j]-br[j])) for j,d in enumerate(ds)]
    return out,comparison,dict(spearman_r=float(rho.statistic),n_domains=len(ds),
        interpretation='descriptive alignment heuristic; not adequacy, causation or normative underfunding')

def prepare():
    mapping=[
        ('maternal_newborn','Maternal disorders + Neonatal disorders','Maternal conditions + Neonatal conditions','Exclude older-child causes unless neonatal component separable; research prevention is broader than morbidity'),
        ('hiv','HIV/AIDS','HIV/AIDS','Do not include all sexually transmitted infections'),
        ('tuberculosis','Tuberculosis','Tuberculosis','Do not include all respiratory infections'),
        ('malaria','Malaria','Malaria','Do not include all neglected tropical diseases'),
        ('cancer','Malignant neoplasms (selected causes)','Malignant neoplasms','Exclude benign neoplasms; validate edition-specific hierarchy and residual categories'),
        ('mental_health','Mental disorders + Substance use disorders','Mental and substance use disorders (edition-specific)','Boundary must match rubric; do not silently omit substance use')]
    write_csv(OUT/'config/burden_crosswalk.csv',[dict(domain=d,gbd_candidate_categories=g,who_candidate_categories=w,
        source_cause_ids='',edition='',approval_status='requires_expert_and_edition_specific_review',caveat=c) for d,g,w,c in mapping])
    dump(OUT/'config/burden_gate.json',dict(funding_frame='equal_sized_keyword_samples',complete_bounded_population=False,
        geographic_attribution_validated=False,financial_basis_aligned=False,years_aligned=False,disease_crosswalk_approved=False,
        burden_population_inputs_verified=False,amount_coverage_adequate=False,geographic_rows_mutually_exclusive=False,domain_allocation_conserves_money=False))
    write_csv(OUT/'config/burden_input_template.csv',[],['domain','country_code','period','funding_usd','dalys','population','income_group','source_url','source_edition'])

if __name__=='__main__':prepare()
