"""Free-key-only, isolated census and group continuation; no pilot mutations."""
import argparse
import json
import os
from pathlib import Path
import time
import tracemalloc
from landscape.api import ROOT, Client, Stop, digest, save
from landscape.acquire import parameters


def collect_groups(client, name, entity, params, multi_valued=False):
    path=client.base/'groups'/(name+'.json')
    identity=dict(entity=entity,params=params,multi_valued=multi_valued)
    state=json.loads(path.read_text()) if path.exists() else dict(identity=identity,pages=[],cursor='*',status='pending')
    if state['identity']!=identity: raise Stop('Changed group query identity')
    if state['status']=='complete': return state
    try:
        while state['cursor']:
            if any(p['params']['cursor']==state['cursor'] for p in state['pages']): raise Stop('Repeated group cursor')
            payload,meta=client.get(entity,dict(params,per_page=100,cursor=state['cursor']))
            if 'next_cursor' not in payload['meta']: raise Stop('Missing terminal cursor evidence')
            state['pages'].append(meta); state['cursor']=payload['meta']['next_cursor']
            save(path,state)
        buckets=[]; counts=set()
        for meta in state['pages']:
            raw=(client.base/meta['raw']).read_bytes()
            if digest(raw)!=meta['sha256']: raise Stop('Group response hash mismatch')
            payload=json.loads(raw); buckets.extend(payload['group_by']); counts.add(payload['meta']['count'])
        state['duplicate_keys']=len(buckets)-len({b['key'] for b in buckets})
        state['memberships']=sum(b['count'] for b in buckets)
        state['population_counts']=sorted(counts)
        state['buckets']=buckets
        state['status']='complete' if len(counts)==1 and not state['duplicate_keys'] and (multi_valued or counts=={state['memberships']}) else 'incomplete'
    except Stop as exc:
        state['status']='blocked'; state['reason']=str(exc)
    save(path,state)
    return state


def run(args):
    # Check before creating a dataset or touching any network endpoint.
    if not os.environ.get('OPENALEX_API_KEY') or os.environ.get('OPENALEX_FREE_ONLY_CONFIRMED')!='1':
        raise Stop('No configured free-only key. See docs/EXPANSION.md; no API requests made.')
    if not 0 < args.budget <= .085: raise Stop('Usage budget must be positive and at most USD 0.085 equivalent.')
    if args.max_records < 1: raise Stop('max-records must be positive')
    base=ROOT/'data'/'versions'/args.version
    if not args.version or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_' for c in args.version):
        raise Stop('Use a simple version label')
    client=Client(base=base,budget=args.budget,use_key=True)
    crosswalk=json.loads((ROOT/'reports/topic_crosswalk.json').read_text(encoding='utf8'))
    identity=dict(crosswalk_sha256=digest((ROOT/'reports/topic_crosswalk.json').read_bytes()),domains=args.domains,
        years='2015-2025',strategy='any selected topic',classification_status='provisional_not_human_validated')
    lock=base/'definition.json'
    if lock.exists() and json.loads(lock.read_text())!=identity: raise Stop('Version definition changed; select a new version')
    save(lock,identity)
    started=time.perf_counter(); tracemalloc.start(); outcomes=[]
    if args.groups:
        old=json.loads((ROOT/'reports/query_manifest.json').read_text(encoding='utf8'))
        for g in old['groups']:
            if g['complete']: continue
            params={k:v for k,v in g['response']['params'].items() if k not in ('cursor','per_page')}
            result=collect_groups(client,g['name'],g['entity'],params,g['multi_valued'])
            outcomes.append(dict(name=g['name'],status=result['status']))
            if result['status']=='blocked': break
    else:
        for domain in args.domains:
            d=next(d for d in crosswalk['domains'] if d['id']==domain)
            params=parameters('awards',d,'any',[t['id'].split('/')[-1] for t in d['topics']])
            state=client.collect('awards_'+domain,'awards',params,args.max_records)
            outcomes.append(dict(domain=domain,status=state['status'],unique=state.get('unique_records',0)))
            if state['status']=='blocked': break
        # On-disk deduplication and domain membership preserve nulls and all fields.
        import duckdb
        db=duckdb.connect(str(base/'awards.duckdb'))
        db.execute("SET memory_limit='512MB'")
        db.execute('CREATE OR REPLACE TABLE awards(id VARCHAR PRIMARY KEY,payload JSON)')
        db.execute('CREATE OR REPLACE TABLE membership(domain VARCHAR,id VARCHAR,PRIMARY KEY(domain,id))')
        for path in sorted((base/'queries').glob('awards_*.json')):
            state=json.loads(path.read_text()); domain=path.stem.removeprefix('awards_')
            for meta in state['pages']:
                raw=(base/meta['raw']).read_bytes()
                if digest(raw)!=meta['sha256']: raise Stop('Export hash mismatch')
                for r in json.loads(raw)['results']:
                    db.execute('INSERT OR IGNORE INTO awards VALUES (?,?)',[r['id'],json.dumps(r)])
                    db.execute('INSERT OR IGNORE INTO membership VALUES (?,?)',[domain,r['id']])
        for table in ('awards','membership'):
            target=str(base/(table+'.parquet')).replace("'","''")
            db.execute(f"COPY {table} TO '{target}' (FORMAT PARQUET, COMPRESSION ZSTD)")
        save(base/'overlap.json',[dict(domain_a=a,domain_b=b,shared=n) for a,b,n in db.execute('SELECT a.domain,b.domain,count(*) FROM membership a JOIN membership b ON a.id=b.id AND a.domain<b.domain GROUP BY a.domain,b.domain ORDER BY a.domain,b.domain').fetchall()])
        db.close()
    seconds=time.perf_counter()-started; peak=tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    logs=client.logs(); responses=[r for r in logs if r['event']=='response']
    try:
        import psutil
        memory=psutil.Process().memory_info()
        rss=memory.rss; peak_rss=getattr(memory,'peak_wset',None)
    except ImportError:
        rss=peak_rss=None
    response_seconds=sum(r['seconds'] for r in responses)
    response_bytes=sum(r['bytes'] for r in responses)
    save(base/'measurements.json',dict(outcomes=outcomes,invocation_seconds=seconds,python_peak_bytes=peak,
        process_rss_bytes=rss,process_peak_working_set_bytes=peak_rss,
        cumulative_response_bytes=response_bytes,cumulative_response_seconds=response_seconds,
        cumulative_bytes_per_second_including_pacing=response_bytes/response_seconds if response_seconds else None,
        cumulative_reserved_usage_usd=client.spent,response_headers=[r['headers'] for r in responses],
        stored_bytes=sum(p.stat().st_size for p in base.rglob('*') if p.is_file()),
        caveat='Python trace excludes native DuckDB memory; response times include pacing. No prepaid use authorized.'))
    print(json.dumps(outcomes,indent=2))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--version',required=True)
    ap.add_argument('--domains',nargs='+',default=['maternal_newborn','tuberculosis','malaria'],choices=['maternal_newborn','tuberculosis','malaria','hiv','cancer','mental_health'])
    ap.add_argument('--budget',type=float,default=.085); ap.add_argument('--max-records',type=int,default=300000)
    ap.add_argument('--groups',action='store_true')
    try: run(ap.parse_args())
    except Stop as exc: raise SystemExit(str(exc))
