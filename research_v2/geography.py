"""Lexical screening only, plus a validated model-output comparison interface."""
import re
import pycountry
from research_v2.common import *
from research_v2.analysis import values,available

def run():
    _,_,awards,_=load();mentions=[];coverage=[]
    aliases={c.name:c.alpha_2 for c in pycountry.countries}
    aliases.update({'United States':'US','United Kingdom':'GB','Vietnam':'VN','Tanzania':'TZ',
        'South Korea':'KR','North Korea':'KP','Laos':'LA','Russia':'RU','Bolivia':'BO','Venezuela':'VE'})
    # Exclude ambiguous country/common-word aliases; no acronym or adjective matching.
    for name in ['Georgia','Turkey','Chad','Jersey']:aliases.pop(name,None)
    for i,r in sorted(awards.items()):
        text=text_of(r);found=set()
        for name,code in sorted(aliases.items()):
            for m in re.finditer(r'(?<!\w)'+re.escape(name)+r'(?!\w)',text,re.I):
                found.add(code)
                mentions.append(dict(award_id=i,country_code=code,place_text=m.group(),
                    start=m.start(),end=m.end(),context=text[max(0,m.start()-100):min(len(text),m.end()+100)],
                    role='ambiguous_unspecified',status='unvalidated_lexical_candidate'))
        coverage.append(dict(award_id=i,institution_country_available=available(values(r)['institution_country']),
            recipient_country_available=available(values(r)['recipient_country']),description_available=available(r.get('description')),
            country_mention_candidate=bool(found),candidate_codes='|'.join(sorted(found))))
    write_csv(OUT/'private/country_mentions.csv',mentions)
    write_csv(OUT/'private/geography_coverage.csv',coverage)
    out=[]
    for group,rs in [('all',coverage),('missing_institution_country',[r for r in coverage if not r['institution_country_available']]),
        ('known_institution_country',[r for r in coverage if r['institution_country_available']])]:
        out.append(dict(group=group,n=len(rs),country_mention_candidate_n=sum(r['country_mention_candidate'] for r in rs),
            institution_country_available_n=sum(r['institution_country_available'] for r in rs),
            recipient_country_available_n=sum(r['recipient_country_available'] for r in rs),
            candidate_fraction=ratio(sum(r['country_mention_candidate'] for r in rs),len(rs)),
            validated_implementation_recovery_n=None,status='Candidate screening only; implementation recovery not evaluated'))
    write_csv(OUT/'tables/geographic_coverage.csv',out)
    dump(OUT/'config/country_aliases.json',aliases)
    print('Country mentions screened; geographic roles remain unvalidated.')

def compare_model_output(outputs,awards):
    """Use only validated structured outputs, not lexical candidates; still unadjudicated."""
    from research_v2.model_pipeline import validate_output
    rows=[]
    for out in outputs:
        r=awards[out['award_id']];validate_output(out,r)
        institution=set(values(r)['institution_country'])
        implementation={x['country_code'] for x in out['locations'] if x['role']=='research_implementation' and x['status']=='explicit' and x['country_code']}
        rows.append(dict(award_id=r['id'],institution_codes='|'.join(sorted(institution)),
            model_implementation_codes='|'.join(sorted(implementation)),
            candidate_recovery=not institution and bool(implementation),
            agreement_with_institution=ratio(len(institution&implementation),len(institution|implementation)),
            status='model_extracted_not_independently_validated; roles_are_not_equivalent'))
    return rows

if __name__=='__main__':run()
