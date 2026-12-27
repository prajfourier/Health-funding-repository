"""Check Git-published paths, Markdown/HTML links, notebooks and release hygiene.

Uses Git's case-sensitive path set, never Windows filesystem case folding. Default
checks the index (and working contents); --ref checks exactly that commit/tree.
"""
import argparse
import html
import json
import posixpath
import re
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]
PRIVATE={
    'landscape/classification_screen.json','landscape/external_evidence.json',
    *('reports/tables/'+name+'.csv' for name in ['metadata_issue_register','priority_30_issues','classification_review_sample','classification_first_pass','external_checks'])
}
SECRETS=[
    re.compile(rb'\bgh[pousr]_[A-Za-z0-9]{30,}\b'),
    re.compile(rb'\bgithub_pat_[A-Za-z0-9_]{40,}\b'),
    re.compile(rb'\bAKIA[0-9A-Z]{16}\b'),
    re.compile(rb'\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b'),
    re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
]

def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)

def without_code(text):
    return re.sub(r'(?ms)^\s*(`{3,}|~{3,})[^\n]*\n.*?^\s*\1\s*$','',text)

def slug(title):
    title=re.sub(r'<[^>]*>','',title)
    title=re.sub(r'\[([^]]+)\]\([^)]*\)',r'\1',title)
    title=html.unescape(title).replace('`','').replace('*','').lower().strip()
    title=''.join(c for c in title if c in '-_ ' or unicodedata.category(c)[0] in 'LN')
    return title.replace(' ','-')

def anchors(text,markdown=True):
    result=set(re.findall(r'\b(?:id|name)=[\"\x27]([^\"\x27]+)',text))
    if markdown:
        seen={}
        for match in re.finditer(r'(?m)^ {0,3}#{1,6}\s+(.+?)\s*#*$',without_code(text)):
            key=slug(match.group(1)); n=seen.get(key,0); seen[key]=n+1
            result.add(key if n==0 else f'{key}-{n}')
    return result

def destinations(text):
    text=without_code(text)
    refs={re.sub(r'\s+',' ',m.group(1)).casefold():m.group(2) for m in re.finditer(r'(?m)^ {0,3}\[([^]]+)\]:\s*<?([^\s>]+)>?',text)}
    for match in re.finditer(r'!?\[[^]\n]*\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+[\"\x27][^\n]*?[\"\x27])?\s*\)',text):
        yield match.group(1).strip('<>')
    for match in re.finditer(r'!?\[([^]\n]+)\]\[([^]\n]*)\]',text):
        key=re.sub(r'\s+',' ',match.group(2) or match.group(1)).casefold()
        if key not in refs: raise ValueError('Undefined reference-style link: '+key)
        yield refs[key]
    for match in re.finditer(r'(?<![!\]])\[([^]\n]+)\](?![(:\[])',text):
        key=re.sub(r'\s+',' ',match.group(1)).casefold()
        if key in refs: yield refs[key]
    for match in re.finditer(r'\b(?:href|src)=[\"\x27]([^\"\x27]+)',text):
        yield html.unescape(match.group(1))

def resolve(source,destination,paths,read):
    parts=urlsplit(destination)
    if parts.scheme or parts.netloc: return None
    raw=unquote(parts.path)
    target=posixpath.normpath(posixpath.join(posixpath.dirname(source),raw)) if raw else source
    if raw.startswith('/'): target=raw.lstrip('/')
    if target in ('','.'): target=''
    directories={posixpath.dirname(p) for p in paths}
    directories |= {p[:m.start()] for p in paths for m in re.finditer('/',p)}
    if target not in paths and target not in directories and target!='':
        case_match=next((p for p in paths|directories if p.casefold()==target.casefold()),None)
        return f'Wrong capitalization: {destination} (published: {case_match})' if case_match else 'Unpublished or missing target: '+destination
    if parts.fragment:
        fragment=unquote(parts.fragment)
        if target in directories or not target:
            target=posixpath.join(target,'README.md')
        if target in paths and target.endswith(('.md','.html')):
            if fragment not in anchors(read(target).decode('utf-8-sig'),target.endswith('.md')):
                return 'Missing or case-mismatched anchor: '+destination
    return None

def run(ref=None,working=False):
    if ref:
        paths=set(git('ls-tree','-r','--name-only','-z',ref).decode().split('\0'))-{''}
        read=lambda p:git('show',f'{ref}:{p}')
    else:
        args=['ls-files','-z','--cached']+(['--others','--exclude-standard'] if working else [])
        paths=set(git(*args).decode().split('\0'))-{''}
        read=lambda p:(ROOT/p).read_bytes()
    errors=[]; local=external=images=notebooks=0; total=0; largest=[]
    for name in sorted(paths):
        parts=Path(name).parts
        forbidden=name in PRIVATE or parts[0] in ('output','tmp','.aws','.codex','.agents','.venv','node_modules') or (name.startswith('data/') and name!='data/demo.json') or any(p.startswith('.env') for p in parts) or name.endswith(('.duckdb','.parquet','.sqlite','.db','.pem','.key','.zip','.bundle'))
        if forbidden: errors.append(dict(file=name,error='Excluded/private artifact is selected for publication'))
        try: raw=read(name)
        except FileNotFoundError:
            errors.append(dict(file=name,error='Missing selected file')); continue
        total+=len(raw); largest.append((len(raw),name))
        if len(raw)>10*1024*1024: errors.append(dict(file=name,error='File exceeds the 10 MiB project publication limit'))
        if any(pattern.search(raw) for pattern in SECRETS): errors.append(dict(file=name,error='Potential credential material detected; value withheld'))
        texts=[]
        if name.endswith(('.md','.html')): texts=[raw.decode('utf-8-sig')]
        if name.endswith('.ipynb'):
            nb=json.loads(raw); notebooks+=1
            for cell in nb.get('cells',[]):
                if cell.get('outputs') or cell.get('execution_count') is not None: errors.append(dict(file=name,error='Notebook output/execution state must be cleared'))
                if cell['cell_type']=='markdown': texts.append(''.join(cell['source']))
        for text in texts:
            images+=len(re.findall(r'!\[',without_code(text)))
            try:
                for dest in destinations(text):
                    if urlsplit(dest).scheme or urlsplit(dest).netloc: external+=1; continue
                    local+=1
                    issue=resolve(name,dest,paths,read)
                    if issue: errors.append(dict(file=name,error=issue))
            except ValueError as e: errors.append(dict(file=name,error=str(e)))
    return dict(status='passed' if not errors else 'failed',ref=ref or ('working_public_selection' if working else 'git_index'),files=len(paths),bytes=total,local_links=local,external_links_listed_not_network_checked=external,markdown_images=images,notebooks=notebooks,largest_files=[dict(path=n,bytes=s) for s,n in sorted(largest,reverse=True)[:5]],errors=errors)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--ref'); ap.add_argument('--working',action='store_true'); ap.add_argument('--json')
    args=ap.parse_args(); result=run(args.ref,args.working)
    if args.json:
        path=Path(args.json); path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result,indent=2))
    raise SystemExit(bool(result['errors']))
