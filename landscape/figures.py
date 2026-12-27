"""Publication-exportable figures with explicit units and sample/population labels."""
import csv
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from landscape.api import ROOT

def run():
    base=ROOT/'reports'
    out=base/'figures'; out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'svg.fonttype':'none'})
    def read(name):
        with (base/'tables'/f'{name}.csv').open(encoding='utf8') as f: return list(csv.DictReader(f))
    def save(fig,name):
        fig.savefig(out/f'{name}.png',dpi=300,bbox_inches='tight')
        fig.savefig(out/f'{name}.pdf',bbox_inches='tight')
        fig.savefig(out/f'{name}.svg',bbox_inches='tight')
        plt.close(fig)
    rows=[r for r in read('population_counts') if r['entity']=='awards']
    domains=list(dict.fromkeys(r['domain'] for r in rows)); strategies=['primary','any','keyword','combined']
    fig,ax=plt.subplots(figsize=(10,5))
    colors=['#287271','#3a86a8','#db9e36','#795b91']
    for j,s in enumerate(strategies):
        vals=[int(next(r['population_count'] for r in rows if r['domain']==d and r['strategy']==s)) for d in domains]
        ax.bar(np.arange(len(domains))+(j-1.5)*.19,vals,width=.18,label=s,color=colors[j])
    ax.set_xticks(range(len(domains)),['HIV/AIDS' if d=='hiv' else d.replace('_',' ').title() for d in domains],rotation=18,ha='right')
    ax.set_ylabel('Matching awards (population query count)'); ax.set_title('2015–2025 award-start cohorts: definition sensitivity')
    ax.legend(frameon=False,ncol=4); ax.spines[['top','right']].set_visible(False)
    fig.text(.02,-.05,'Draft topic crosswalk; domains overlap. Counts do not measure total worldwide health funding.',fontsize=9)
    save(fig,'population_definition_counts')
    rows=[r for r in read('missingness') if r['field'] in ['amount','currency','amount_usd','funder_id','start_date','end_date','primary_topic','primary_topic_id','recipient_countries','institution_awarded']]
    fig,ax=plt.subplots(figsize=(8,5))
    ax.barh([r['field'] for r in rows],[100*int(r['missing'])/int(r['denominator']) for r in rows],color='#3a86a8')
    ax.set_xlabel('Missing or empty (%) of deduplicated keyword-sampled awards'); ax.set_xlim(0,100)
    ax.set_title('Observed field availability in the feasibility sample'); ax.spines[['top','right']].set_visible(False)
    save(fig,'sample_field_availability')
    rows=[r for r in read('equity_income') if r['basis'] in ['funder','reported_recipient','recipient_institution','author_institution']]
    bases=list(dict.fromkeys(r['basis'] for r in rows)); groups=['Low income','Lower middle income','Upper middle income','High income','Unclassified','Unknown']
    fig,ax=plt.subplots(figsize=(9,4.5)); left=np.zeros(len(bases))
    for group,color in zip(groups,['#b94151','#dd9367','#d9bd73','#317e99','#999999','#dddddd']):
        vals=np.array([sum(float(r['fractional_record_count'])/int(r['denominator'])*100 for r in rows if r['basis']==b and r['income_group']==group) for b in bases])
        ax.barh(bases,vals,left=left,label=group,color=color); left+=vals
    ax.set_xlim(0,100); ax.set_xlabel('Fractional record allocation (%), unknown retained')
    labels={'reported_recipient':'Reported recipient (awards)','recipient_institution':'Recipient institution (awards)','funder':'Funder (awards)','author_institution':'Author institution (works)'}
    ax.set_yticks(range(len(bases)),[labels[b] for b in bases])
    ax.set_title('Location roles describe different observations')
    ax.legend(bbox_to_anchor=(1.02,1),loc='upper left',frameon=False)
    ax.spines[['top','right']].set_visible(False)
    fig.text(.02,-.04,'Separate award/work query samples. Fixed income mapping; not historical spending allocation.',fontsize=9)
    save(fig,'geography_roles')
    rows=read('annual_awards')
    fig,ax=plt.subplots(figsize=(9,4.5))
    ax.bar([int(r['start_year']) for r in rows],[float(r['observed_nominal_usd'])/1e6 if r['observed_nominal_usd'] else float('nan') for r in rows],color='#287271')
    ax.set_xlabel('Recorded award start year'); ax.set_ylabel('Observed nominal commitments (USD millions)')
    ax.set_title('Local keyword samples: amounts by award-start cohort')
    ax.spines[['top','right']].set_visible(False)
    fig.text(.02,-.06,'Known non-child values only. Lifetime award amounts, not annual spending or population funding trends.',fontsize=9)
    save(fig,'sample_start_year_amounts')
    print('Saved 4 figures in PNG, PDF and SVG')

if __name__=='__main__': run()
