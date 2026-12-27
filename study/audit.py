"""Field-level review queue. Flags are observations, never confirmed errors."""
from collections import defaultdict
import re
import unicodedata


def norm(value):
    return ' '.join(re.findall(r'\w+', unicodedata.normalize('NFKC',value or '').casefold()))


def screen(rows, works=(), funders=()):
    issues = []
    def flag(r, rule, note, check, **evidence):
        issues.append(dict(record_id=r.get('id'), rule=rule, status='unverified',
                           description=note, source=r.get('source_url') or r.get('id'),
                           provenance=r.get('provenance'), verification=check,
                           evidence=evidence))
    by_id, names, labels, contracts, patterns = (defaultdict(list) for _ in range(5))
    funders = {f['id']:f for f in funders}
    for i,r in enumerate(rows):
        aid, fid, code = (r.get(k) for k in ['id','funder_id','funder_award_id'])
        name, title = norm(r.get('funder')), norm(r.get('title'))
        if not re.fullmatch(r'https://openalex.org/G\d+',aid or ''):
            flag(r,'award_id','Missing or noncanonical OpenAlex award ID',
                 'Resolve the source record and compare its canonical G identifier.',row=i+1,id=aid)
        if aid:
            by_id[aid].append(r)
        for key in ('funder','funder_id','funder_award_id','country','amount_usd','topic','year','scope'):
            if r.get(key) is None or isinstance(r.get(key),str) and not r[key].strip():
                flag(r,'missing_'+key,'No recorded '+key,
                     'Compare the award page and original funder record at the same reporting date. Record applicability and evidence.',
                     field=key,observed=r.get(key))
        if fid and not re.fullmatch(r'https://openalex.org/F\d+',fid):
            flag(r,'funder_id_format','Noncanonical funder identifier','Check the funder registry.',id=fid)
        if fid and name:
            names[fid].append(r)
            labels[name].append(r)
            current = funders.get(fid)
            if funders and not current:
                flag(r,'unresolved_funder','Funder not returned by ID lookup','Check for merged or retired identifiers.',funder_id=fid)
            elif current and norm(current.get('display_name')) != name:
                flag(r,'registry_name','Funder label differs from current registry',
                     'Check for renaming, translations and organization mergers.',old=r['funder'],new=current.get('display_name'),id=fid)
        if code and (fid or name):
            contracts[(fid or name,norm(code))].append(r)
        if title and (fid or name) and r.get('year') and r.get('amount_usd') is not None:
            patterns[(fid or name,title,r['year'],str(r['amount_usd']))].append(r)
        if r.get('amount_usd') is not None and r['amount_usd'] < 0:
            flag(r,'negative_usd','Negative amount','Check adjustments and cancellations.',usd=str(r['amount_usd']))
        if (r.get('year') or 0)>2026:
            flag(r,'future_start','Start year after original extract','Check planned starts and source dates.',year=r['year'])
        if (r.get('country') is None)!=(r.get('country_basis') is None):
            flag(r,'geography_conflict','Country and basis availability disagree',
                 'Inspect underlying recipient and institution fields.',country=r.get('country'),basis=r.get('country_basis'))
    for index, rule, desc, check_field in [
        (by_id,'repeated_id','Repeated OpenAlex identifier',None),
        (names,'many_names','Multiple labels on a funder ID','funder'),
        (labels,'many_ids','Multiple funder IDs under one normalized name','funder_id'),
        (contracts,'award_number_collision','Repeated normalized award number within funder',None),
        (patterns,'candidate_duplicate','Same funder, normalized title, start year and amount',None)]:
        for key, group in index.items():
            if len(group)<2 or check_field and len({norm(r[check_field]) for r in group})<2:
                continue
            for r in group:
                flag(r,rule,desc,'Check funder notices, aliases, separate recipients, renewals, hierarchy and grant numbers before merging.',
                     key=key, records=[x.get('id') for x in group],
                     variants=sorted({x[check_field] for x in group}) if check_field else None)
    for w in works:
        if not w['countries']:
            flag(w,'work_country','No matched institution country',
                 'Compare publication byline and organization registry.',institutions=w['institutions'])
        if w['unresolved'] or not w['authorships']:
            flag(w,'authorship_gap','Authorship missing matched institution or no authorships returned',
                 'Check the published byline, raw affiliation and ROR match.',unresolved=w['unresolved'],authorships=w['authorships'])
        if w['oa'] is None:
            flag(w,'oa_unknown','No OA flag','Check publisher and repository records at the observation date.',status=w['status'])
    return issues
