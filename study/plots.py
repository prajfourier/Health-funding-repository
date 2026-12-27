"""Render figures using only the public aggregates."""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]/'research'
INK, TEAL, BLUE, ORANGE = '#132f45','#00776a','#326499','#c56a25'
plt.rcParams.update({'font.size':10,'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,
                     'ytick.color':INK,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.spines.bottom':False,'pdf.fonttype':42,
                     'xtick.major.size':0,'ytick.major.size':0})


def export(fig, name):
    target = ROOT/'figures'
    target.mkdir(exist_ok=True)
    fig.savefig(target/(name+'.png'), dpi=320, bbox_inches='tight', pad_inches=.18)
    fig.savefig(target/(name+'.pdf'), metadata={'CreationDate':None}, bbox_inches='tight', pad_inches=.18)
    plt.close(fig)


def publications(t):
    fig,ax = plt.subplots(figsize=(9,3.6))
    rows = [r for r in t['publication_year'] if r['year']>=2014]
    x = [r['year'] for r in rows]
    base = [0]*len(rows)
    for name,color,values in [('Open',TEAL,[r['open'] for r in rows]),
                              ('Closed',BLUE,[r['known']-r['open'] for r in rows]),
                              ('Unknown',ORANGE,[r['missing'] for r in rows])]:
        if sum(values):
            ax.bar(x,values,bottom=base,label=name,color=color,width=.75)
            base=[a+b for a,b in zip(base,values)]
    for y,n in zip(x,base):
        ax.text(y,n+3,str(n),ha='center')
    ax.set_xticks(x,[str(i) for i in x],fontsize=9)
    ax.set_ylabel('Distinct articles and reviews')
    ax.set_xlabel('Publication year   •   2026 observed through 23 December')
    ax.set_ylim(0,max(base)*1.17)
    ax.legend(frameon=False,ncol=2,loc='upper left')
    ax.set_title('Linked publications by access status, 2014–2026',loc='left',weight='bold',pad=10)
    export(fig,'publications')


def retrieval(t):
    fig,ax=plt.subplots(figsize=(8.9,3.6))
    for i,(key,label,color) in enumerate([('research','Research flag true',TEAL),
                                           ('institution_known','Awardee country available',BLUE),
                                           ('recipient_known','Recipient country available',ORANGE)]):
        vals=[r[key]/r['n'] for r in t['searches']]
        bars=ax.barh([2-j+(1-i)*.24 for j in range(3)], vals, height=.21,label=label,color=color)
        ax.bar_label(bars,labels=[f'{v:.1%}' for v in vals],padding=4,fontsize=9)
    ax.set_yticks([2,1,0],['Keyword','Topic','Both'])
    ax.set_xlim(0,.83)
    ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
    ax.legend(loc='upper center',bbox_to_anchor=(.45,-.09),frameon=False,ncol=3,fontsize=9)
    ax.set_title('Search composition   /   first 1,000 awards per strategy',loc='left',weight='bold',pad=12)
    export(fig,'search')


def missing(t):
    fig,ax=plt.subplots(figsize=(8.2,3.8))
    rows=sorted(t['provenance'],key=lambda r:-r['n'])[:8]
    values=[[r[k+'_missing']/r['n'] for k in ['country','scope','amount_usd','topic','year']] for r in rows]
    ax.imshow(values,aspect='auto',cmap='Blues',vmin=0,vmax=1)
    ax.set_xticks(range(5),['Geography','Scope','USD','Topic','Start year'])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)),[f"{r['feed']}  ({r['n']})" for r in rows])
    for i,row in enumerate(values):
        for j,v in enumerate(row):
            ax.text(j,i,f'{v:.1%}',ha='center',va='center',color='white' if v>.55 else INK)
    ax.set_title('Missing fields within the eight largest source feeds',weight='bold',pad=12)
    export(fig,'missing')


if __name__=='__main__':
    tables=json.loads((ROOT/'results/pilot.json').read_text(encoding='utf8'))['tables']
    for render in [publications,retrieval,missing]:
        render(tables)
