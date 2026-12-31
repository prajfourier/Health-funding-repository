"""Optional no-credential probe for a separate topic-only annotation appendix.

At most three anonymous OpenAlex requests. Never reads environment credentials,
never opens a paid account, never retries a refusal. This does not retrieve a
complete population and never changes the original snapshot or main frame.
"""
import json
import urllib.request
import urllib.parse
import urllib.error
from research_v2.common import *

def run():
    destination=OUT/'new_acquisition/topic_probe'
    if (destination/'execution.json').exists():
        print('Preserved existing acquisition attempt; no requests made.');return
    destination.mkdir(parents=True,exist_ok=True)
    m,cross,awards,_=load();d=next(d for d in cross['domains'] if d['id']=='maternal_newborn')
    log=dict(started_utc=now(),authentication='anonymous_no_credentials',paid_calls_authorized=False,
        max_requests=3,requests=[],new_frame='dated_topic_sample_not_frozen_population',status='started')
    def get(params):
        if len(log['requests'])>=3:raise ValueError('Request cap')
        url='https://api.openalex.org/awards?'+urllib.parse.urlencode(params)
        entry=dict(utc=now(),endpoint='https://api.openalex.org/awards',params=params)
        log['requests'].append(entry);dump(destination/'execution.json',log)
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'HealthFundingMethods/2.0 (anonymous research feasibility)'}),timeout=45) as r:
                raw=r.read();entry['http_status']=r.status
                entry['rate_headers']={k:v for k,v in r.headers.items() if 'ratelimit' in k.lower()}
        except urllib.error.HTTPError as e:
            entry['http_status']=e.code;entry['response_excerpt']=e.read().decode('utf8','replace')[:1200]
            raise
        entry['sha256']=sha(raw);entry['path']=entry['sha256']+'.json'
        (destination/entry['path']).write_bytes(raw);dump(destination/'execution.json',log)
        return json.loads(raw)
    try:
        params=dict(filter='start_year:2015-2025,topics.id:'+'|'.join(t['id'].split('/')[-1] for t in d['topics']),sample=200,seed=20261231,per_page=200)
        result=get(params);records={r['id']:r for r in result['results']}
        if len(records)!=len(result['results']):raise ValueError('Duplicate sampled IDs')
        positives=set();ids=sorted(records)
        for offset in range(0,len(ids),100):
            batch=ids[offset:offset+100]
            p=get(dict(filter='id:'+'|'.join(i.split('/')[-1] for i in batch),search=d['search'],per_page=100))
            found={r['id'] for r in p['results']}
            if not found<=set(batch) or len(found)!=p['meta']['count'] or p['meta'].get('next_cursor'):
                raise ValueError('Keyword membership query incomplete')
            positives|=found
        candidates=sorted(set(records)-positives-set(awards),key=lambda i:sha(('topic-appendix:'+i).encode()))
        chosen=candidates[:30]
        dump(destination/'topic_only_candidates.json',[records[i] for i in chosen])
        write_csv(destination/'membership.csv',[dict(award_id=i,any_topic=True,keyword=i in positives,selected_for_review=i in chosen,original_frozen_award=i in awards) for i in sorted(records)])
        log.update(status='completed_small_frame_membership_check',sample_n=len(records),keyword_positive_n=len(positives),new_topic_only_candidates=len(candidates),selected_for_review=len(chosen),
            limits='Dated separate sample; sequential membership queries; not a complete population or frozen-snapshot reconstruction')
    except Exception as e:
        log.update(status='blocked',error_type=type(e).__name__,limitation='No retries or credentialed fallback. Do not interpret incomplete membership as negative classification.')
    log['ended_utc']=now();log['paid_charges_usd']=0
    dump(destination/'execution.json',log)
    print(json.dumps({k:v for k,v in log.items() if k!='requests'},indent=2))

if __name__=='__main__':run()
