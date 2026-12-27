"""Normalize frozen raw responses into DuckDB and partition-free Parquet tables."""
from collections import defaultdict
from decimal import Decimal
import json
import re
import sqlite3
import tempfile
import duckdb
from landscape.api import BASE, ROOT, digest, save

SCHEMA = {
 'awards':'id VARCHAR PRIMARY KEY, title VARCHAR, funder_id VARCHAR, funder_award_id VARCHAR, start_year INTEGER, end_year INTEGER, start_date VARCHAR, end_date VARCHAR, amount DECIMAL(30,6), currency VARCHAR, amount_usd DECIMAL(30,6), amount_usd_basis VARCHAR, is_research BOOLEAN, primary_topic_id VARCHAR, provenance VARCHAR, source_url VARCHAR, funded_outputs_count INTEGER, hierarchy_observed BOOLEAN, excluded_child BOOLEAN, is_stub BOOLEAN, raw_sha256 VARCHAR',
 'works':'id VARCHAR PRIMARY KEY, title VARCHAR, publication_year INTEGER, type VARCHAR, doi VARCHAR, primary_topic_id VARCHAR, is_stub BOOLEAN, raw_sha256 VARCHAR',
 'funders':'id VARCHAR PRIMARY KEY, name VARCHAR, country_code VARCHAR, is_stub BOOLEAN, raw_sha256 VARCHAR',
 'institutions':'id VARCHAR PRIMARY KEY, name VARCHAR, country_code VARCHAR, is_stub BOOLEAN, raw_sha256 VARCHAR',
 'topics':'id VARCHAR PRIMARY KEY, name VARCHAR, field_id VARCHAR, subfield_id VARCHAR, raw_sha256 VARCHAR',
 'countries':'code VARCHAR PRIMARY KEY, income_group VARCHAR, classification VARCHAR, source VARCHAR',
 'award_work':'award_id VARCHAR, work_id VARCHAR, evidence VARCHAR, PRIMARY KEY(award_id,work_id,evidence)',
 'award_recipient':'award_id VARCHAR, institution_id VARCHAR, country_code VARCHAR, basis VARCHAR',
 'award_geography':'award_id VARCHAR, country_code VARCHAR, basis VARCHAR',
 'work_institution':'work_id VARCHAR, institution_id VARCHAR, country_code VARCHAR',
 'award_parent':'award_id VARCHAR, parent_id VARCHAR, relationship VARCHAR',
 'record_topic':'entity VARCHAR, record_id VARCHAR, topic_id VARCHAR, is_primary BOOLEAN',
 'membership':'entity VARCHAR, record_id VARCHAR, domain VARCHAR, query_name VARCHAR, selection VARCHAR',
 'record_source':'entity VARCHAR, record_id VARCHAR, raw_sha256 VARCHAR, query_name VARCHAR',
 'award_year_amount':'award_id VARCHAR, year INTEGER, amount DECIMAL(30,6), currency VARCHAR, funder_award_id VARCHAR',
}

class DiskRecords:
    """Disk-backed entity map: deserialize one object at a time, not the corpus."""
    def __init__(self,con,entity):
        self.con,self.entity=con,entity

    def get(self,key,default=None):
        row=self.con.execute('SELECT payload,sha FROM records WHERE entity=? AND id=?',(self.entity,key)).fetchone()
        return (json.loads(row[0]),row[1]) if row else default

    def __setitem__(self,key,value):
        obj,sha=value
        self.con.execute('INSERT OR REPLACE INTO records VALUES (?,?,?,?)',(self.entity,key,json.dumps(obj,ensure_ascii=False),sha))

    def __getitem__(self,key):
        result=self.get(key)
        if result is None: raise KeyError(key)
        return result

    def __contains__(self,key):
        return self.con.execute('SELECT 1 FROM records WHERE entity=? AND id=?',(self.entity,key)).fetchone() is not None

    def __len__(self):
        return self.con.execute('SELECT count(*) FROM records WHERE entity=?',(self.entity,)).fetchone()[0]

    def keys(self):
        return {row[0] for row in self.con.execute('SELECT id FROM records WHERE entity=?',(self.entity,))}

    def items(self):
        for rid,payload,sha in self.con.execute('SELECT id,payload,sha FROM records WHERE entity=? ORDER BY id',(self.entity,)):
            yield rid,(json.loads(payload),sha)

def numeric(v):
    if isinstance(v,bool) or v is None:
        return None
    try:
        d=Decimal(str(v))
        return d if d.is_finite() else None
    except Exception:
        return None

def build():
    manifest=json.loads((BASE/'manifest.json').read_text(encoding='utf8'))
    target=BASE/'clean'
    target.mkdir(parents=True,exist_ok=True)
    con=duckdb.connect(str(target/'landscape.duckdb'))
    con.execute("SET memory_limit='512MB'")
    con.execute('BEGIN')
    for table,schema in SCHEMA.items():
        con.execute(f'DROP TABLE IF EXISTS {table}')
        con.execute(f'CREATE TABLE {table} ({schema})')
    staging_file=tempfile.NamedTemporaryFile(prefix='normalization-',suffix='.sqlite',dir=target,delete=False)
    staging_path=staging_file.name
    staging_file.close()
    stage=sqlite3.connect(staging_path)
    stage.execute('CREATE TABLE records(entity TEXT,id TEXT,payload TEXT,sha TEXT,PRIMARY KEY(entity,id))')
    records={e:DiskRecords(stage,e) for e in ['awards','works','funders','institutions','topics']}
    sources=[]
    memberships=[]
    conflicts=[]
    for q in manifest['references']+manifest['samples']:
        m=q['response']
        raw=(BASE/m['raw']).read_bytes()
        if digest(raw)!=m['sha256']:
            raise ValueError('Raw hash mismatch')
        for r in json.loads(raw)['results']:
            entity=q['entity']
            old=records[entity].get(r['id'])
            if old and {k:v for k,v in old[0].items() if k!='relevance_score'}!={k:v for k,v in r.items() if k!='relevance_score'}:
                conflicts.append(dict(entity=entity,id=r['id'],first=old[1],later=m['sha256']))
            else:
                records[entity][r['id']] = (r,m['sha256'])
            sources.append((entity,r['id'],m['sha256'],q['name']))
            if q in manifest['samples']:
                memberships.append((entity,r['id'],q['domain'],q['name'],q['selection']))
    def insert(table,rows):
        rows=list(rows)
        if rows:
            con.executemany(f'INSERT INTO {table} VALUES ('+','.join('?' for _ in rows[0])+')',rows)
    insert('record_source',sources)
    insert('membership',memberships)
    income={code:group for group,codes in re.findall(r"'([^'\n]+ income)': '([A-Z ]+)'",(ROOT/'assets/income.js').read_text()) for code in codes.split()}
    countries=set(income)
    edges=set(); recipients=set(); geo=set(); affiliations=set(); parents=set(); topiclinks=set(); years=[]
    referenced_awards=set(); referenced_works=set(); referenced_funders={}; referenced_institutions={}; referenced_topics={}
    for aid,(a,sha) in records['awards'].items():
        f=a.get('funder') or {}; p=a.get('primary_topic') or {}
        par=a.get('parent_awards') or []
        insert('awards',[(aid,a.get('display_name'),f.get('id'),a.get('funder_award_id'),a.get('start_year'),a.get('end_year'),a.get('start_date'),a.get('end_date'),numeric(a.get('amount')),a.get('currency'),numeric(a.get('amount_usd')),a.get('amount_usd_basis'),(a.get('research_scope') or {}).get('is_research'),p.get('id'),a.get('provenance'),a.get('landing_page_url') or a.get('doi'),a.get('funded_outputs_count'),'parent_awards' in a,any(x.get('relationship') in ('sub_award','component') for x in par),False,sha)])
        if f.get('id'): referenced_funders[f['id']]=f
        for t in a.get('topics') or []:
            if t.get('id'):
                referenced_topics[t['id']]=t
                topiclinks.add(('awards',aid,t['id'],t['id']==p.get('id')))
        if p.get('id'):
            referenced_topics[p['id']]=p
            topiclinks.add(('awards',aid,p['id'],True))
        for parent in par:
            parents.add((aid,parent.get('id'),parent.get('relationship')))
            if parent.get('id'): referenced_awards.add(parent['id'])
        for w in a.get('funded_outputs') or []:
            wid=w.get('id') if isinstance(w,dict) else w
            if wid: edges.add((aid,wid,'award_forward_capped_100')); referenced_works.add(wid)
        for i in a.get('institution_awarded') or []:
            recipients.add((aid,i.get('id'),i.get('country_code'),'matched_recipient_institution'))
            if i.get('id'): referenced_institutions[i['id']]=i
            if i.get('country_code'): geo.add((aid,i['country_code'],'recipient_institution')); countries.add(i['country_code'])
        for r in a.get('recipient_countries') or []:
            if r.get('country_code'): geo.add((aid,r['country_code'],'reported_recipient')); countries.add(r['country_code'])
        for person in [a.get('lead_investigator'),a.get('co_lead_investigator'),*(a.get('investigators') or [])]:
            if not isinstance(person,dict): continue
            cc=(person.get('affiliation') or {}).get('country')
            if isinstance(cc,str) and re.fullmatch('[A-Z]{2}',cc): geo.add((aid,cc,'investigator_affiliation')); countries.add(cc)
            for i in person.get('institutions') or []:
                if i.get('country_code'): geo.add((aid,i['country_code'],'investigator_institution')); countries.add(i['country_code'])
        for y in a.get('amounts_by_year') or []:
            years.append((aid,y.get('year'),numeric(y.get('amount')),y.get('currency'),y.get('funder_award_id')))
    for wid,(w,sha) in records['works'].items():
        p=w.get('primary_topic') or {}
        insert('works',[(wid,w.get('display_name'),w.get('publication_year'),w.get('type'),w.get('doi'),p.get('id'),False,sha)])
        for a in w.get('awards') or []:
            if a.get('id'): edges.add((a['id'],wid,'work_reverse')); referenced_awards.add(a['id'])
        for t in w.get('topics') or []:
            if t.get('id'): referenced_topics[t['id']]=t; topiclinks.add(('works',wid,t['id'],t['id']==p.get('id')))
        if p.get('id'): referenced_topics[p['id']]=p; topiclinks.add(('works',wid,p['id'],True))
        for a in w.get('authorships') or []:
            for i in a.get('institutions') or []:
                if i.get('id'): referenced_institutions[i['id']]=i; affiliations.add((wid,i['id'],i.get('country_code')))
                if i.get('country_code'): countries.add(i['country_code'])
    for aid in referenced_awards-records['awards'].keys():
        con.execute('INSERT INTO awards(id,is_stub) VALUES (?,true)',[aid])
    for wid in referenced_works-records['works'].keys():
        con.execute('INSERT INTO works(id,is_stub) VALUES (?,true)',[wid])
    for entity,refs in [('funders',referenced_funders),('institutions',referenced_institutions)]:
        for rid in set(refs)|records[entity].keys():
            obj,sha=records[entity].get(rid,(refs.get(rid,{}),None))
            insert(entity,[(rid,obj.get('display_name'),obj.get('country_code'),rid not in records[entity],sha)])
            if obj.get('country_code'): countries.add(obj['country_code'])
    for tid in set(referenced_topics)|records['topics'].keys():
        t,sha=records['topics'].get(tid,(referenced_topics[tid],None)) if tid in referenced_topics else records['topics'][tid]
        insert('topics',[(tid,t.get('display_name'),(t.get('field') or {}).get('id'),(t.get('subfield') or {}).get('id'),sha)])
    insert('countries',[(c,income.get(c,'Unclassified'),'Existing repository FY2027 fixed snapshot; not historical','assets/income.js') for c in sorted(countries)])
    for table,rows in [('award_work',edges),('award_recipient',recipients),('award_geography',geo),('work_institution',affiliations),('award_parent',parents),('record_topic',topiclinks),('award_year_amount',years)]:
        insert(table,sorted(rows,key=str))
    con.execute('COMMIT')
    stats={}
    for table in SCHEMA:
        stats[table]=con.execute(f'SELECT count(*) FROM {table}').fetchone()[0]
        destination=(target/(table+'.parquet')).as_posix().replace("'","''")
        con.execute(f"COPY {table} TO '{destination}' (FORMAT PARQUET, COMPRESSION ZSTD)")
    stats['observed_awards']=len(records['awards']); stats['observed_works']=len(records['works'])
    save(target/'build.json',dict(tables=stats,conflicts=conflicts,conflict_policy='First observed object retained; all source memberships preserved',duckdb_version=duckdb.__version__))
    con.close()
    stage.close()
    from pathlib import Path
    Path(staging_path).unlink()
    print(json.dumps(stats))

if __name__=='__main__': build()
