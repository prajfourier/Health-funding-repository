"""Run count-first live feasibility queries; defaults to anonymous, bounded usage."""
import argparse
import json
import math
import re
from landscape.api import BASE, ROOT, Client, Stop, save, stamp

CONFIG = json.loads((ROOT/'landscape/domains.json').read_text(encoding='utf8'))

def parameters(entity, domain, strategy, topics):
    filters = [('start_year' if entity == 'awards' else 'publication_year') + ':2015-2025']
    result = {}
    if strategy in ('primary','any','combined'):
        if not topics:
            raise ValueError('Empty topic crosswalk')
        filters.append(('primary_topic.id' if strategy == 'primary' else 'topics.id') + ':' + '|'.join(topics))
    if strategy in ('keyword','combined'):
        result['search'] = domain['search']
    result['filter'] = ','.join(filters)
    return result

def run(stage, use_key=False):
    c = Client(use_key=use_key)
    path = BASE/'manifest.json'
    manifest = json.loads(path.read_text(encoding='utf8')) if path.exists() else dict(version=1,created=stamp(),definitions=CONFIG,queries=[],groups=[],samples=[],references=[],failures=[])
    manifest.setdefault('availability',[])
    def persist():
        manifest['usage_reserved_usd'] = c.spent
        manifest['updated'] = stamp()
        save(path,manifest)
    def query(kind, name, entity, params, **extra):
        previous = next((r for r in manifest[kind] if r['name'] == name),None)
        if previous:
            return json.loads((BASE/previous['response']['raw']).read_bytes()),previous
        p,m = c.get(entity,params)
        row = dict(name=name,entity=entity,response=m,count=p.get('meta',{}).get('count'),**extra)
        manifest[kind].append(row)
        persist()
        print(name, row['count'], flush=True)
        return p,row
    if stage == 'topics':
        mapping = []
        for d in CONFIG['domains']:
            p,_ = query('references','topics_'+d['id'],'topics',dict(search=d['topic_search'],per_page=100),domain=d['id'])
            chosen = [r for r in p['results'] if re.search(d['topic_pattern'],r['display_name'],re.I)]
            mapping.append(dict(**d,topics=[dict(id=r['id'],label=r['display_name'],rationale='Topic label matches prespecified domain pattern; provisional',status='pending_expert_review') for r in chosen],candidate_count=p['meta']['count'],candidate_retrieval_complete=len(p['results'])==p['meta']['count']))
        save(BASE/'crosswalk.json',dict(version=CONFIG['version'],domains=mapping))
    else:
        crosswalk = json.loads((BASE/'crosswalk.json').read_text(encoding='utf8'))
        for d in crosswalk['domains']:
            ids = [t['id'].split('/')[-1] for t in d['topics']]
            if stage == 'counts':
                for entity in ('awards','works'):
                    for strategy in ('primary','any','keyword','combined'):
                        if not ids and strategy != 'keyword':
                            continue
                        params = parameters(entity,d,strategy,ids)
                        try:
                            query('queries',f'{entity}_{d["id"]}_{strategy}',entity,dict(params,per_page=1),domain=d['id'],strategy=strategy,population='complete query population at response time')
                        except Stop as e:
                            manifest['failures'].append(dict(stage=stage,entity=entity,domain=d['id'],strategy=strategy,reason=str(e)))
                            persist()
                            if not str(e).startswith('HTTP 400'):
                                raise
            elif stage == 'samples':
                for entity in ('awards','works'):
                    params = parameters(entity,d,'keyword',ids)
                    count = next(r['count'] for r in manifest['queries'] if r['name']==f'{entity}_{d["id"]}_keyword')
                    sampling = dict(sample=100,seed=20261227) if count>100 else {}
                    p,row = query('samples',f'{entity}_{d["id"]}_sample',entity,dict(params,per_page=100,**sampling),domain=d['id'],strategy='keyword',population_count=count,selection='seeded API sample' if sampling else 'complete small query population',seed=20261227 if sampling else None)
                    row['retrieved'] = len(p['results'])
                    row['unique'] = len({r['id'] for r in p['results']})
                    row['count_query_matches_small_census'] = row['unique']==count if not sampling else None
                    persist()
            elif stage == 'groups':
                for entity in ('awards','works'):
                    params = parameters(entity,d,'any',ids)
                    fields = ['start_year','funder.id','topics.id','recipient_countries.country_code','amount_usd_basis'] if entity=='awards' else ['publication_year','authorships.countries','type','has_awards']
                    for field in fields:
                        name = f'{entity}_{d["id"]}_{field}'
                        try:
                            p,row = query('groups',name,entity,dict(params,group_by=field+':include_unknown',per_page=100,cursor='*'),domain=d['id'],field=field,strategy='any')
                            row['buckets'] = p.get('group_by',[])
                            row['additional_pages'] = []
                            cursor = p.get('meta',{}).get('next_cursor')
                            visited = set()
                            while cursor and c.key:
                                if cursor in visited:
                                    raise Stop('Repeated aggregate cursor')
                                visited.add(cursor)
                                extra_page,extra_meta = c.get(entity,dict(params,group_by=field+':include_unknown',per_page=100,cursor=cursor))
                                if extra_page['meta']['count'] != row['count']:
                                    raise Stop('Aggregate population count drift')
                                row['additional_pages'].append(extra_meta)
                                row['buckets'].extend(extra_page.get('group_by',[]))
                                cursor = extra_page['meta'].get('next_cursor')
                            row['has_next_cursor'] = bool(cursor)
                            # Exactly-full pages are conservatively incomplete absent a terminal follow-up.
                            row['complete'] = (len(row['buckets']) < 100 or bool(row['additional_pages'])) and not row['has_next_cursor']
                            row['sum_memberships'] = sum(b['count'] for b in row['buckets'])
                            row['multi_valued'] = field in ('topics.id','recipient_countries.country_code','authorships.countries')
                            persist()
                        except Stop as e:
                            manifest['failures'].append(dict(stage=stage,name=name,reason=str(e)))
                            persist()
                            if not str(e).startswith('HTTP 400'):
                                raise
            elif stage == 'availability':
                params=parameters('works',d,'any',ids)
                for value in ('null','!null'):
                    query('availability',f'works_{d["id"]}_award_id_{value}','works',dict(filter=params['filter']+',awards.id:'+value,per_page=1),domain=d['id'],availability='no_recorded_award_id' if value=='null' else 'recorded_award_id')
        if stage == 'references':
            refs = {'funders':set(),'institutions':set()}
            for sample in manifest['samples']:
                p = json.loads((BASE/sample['response']['raw']).read_bytes())
                for r in p['results']:
                    if sample['entity']=='awards':
                        if (r.get('funder') or {}).get('id'):
                            refs['funders'].add(r['funder']['id'])
                        refs['institutions'].update(i['id'] for i in r.get('institution_awarded') or [] if i.get('id'))
                    else:
                        refs['institutions'].update(i['id'] for a in r.get('authorships') or [] for i in a.get('institutions') or [] if i.get('id'))
            for entity,ids in refs.items():
                ids = sorted(ids)
                for start in range(0,len(ids),100):
                    query('references',f'{entity}_{start}',entity,dict(filter='openalex_id:'+'|'.join(i.split('/')[-1] for i in ids[start:start+100]),per_page=100,select='id,display_name,country_code,ror'))
    persist()
    print('Reserved usage USD',round(c.spent,6),'(free allocation; not monetary charges)',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('stage',choices=['topics','counts','samples','groups','references','availability'])
    ap.add_argument('--use-free-key',action='store_true')
    args=ap.parse_args()
    run(args.stage,args.use_free_key)
