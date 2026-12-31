"""Publication figures from output CSVs only; vector PDF/SVG and 300-dpi PNG."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from research_v2.common import *

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
    'svg.hashsalt':'hfr-research-v2','pdf.fonttype':42,'savefig.facecolor':'white'})
COLORS=['#286A83','#D58B38','#759C79','#714D85']
LINEAGE=[]

def save(fig,name,sources,caption):
    directory=OUT/'figures';directory.mkdir(exist_ok=True)
    for ext in ['svg','pdf','png']:
        meta={'Date':None} if ext=='svg' else {'CreationDate':None,'ModDate':None} if ext=='pdf' else {}
        fig.savefig(directory/f'{name}.{ext}',dpi=300,bbox_inches='tight',metadata=meta)
    plt.close(fig)
    LINEAGE.append(dict(figure=name,sources=sources,caption=caption,source_hashes={s:sha((OUT/s).read_bytes()) for s in sources}))

def run():
    overlap=read_csv(OUT/'tables/monetary_overlap.csv')
    selected=[next(r for r in overlap if r['domain']==d and r['frame']=='original_domain_keyword_sample' and r['rule']=='exclude_children') for d in DOMAINS]
    fig,ax=plt.subplots(figsize=(9,4.8));x=np.arange(6)
    ax.barh(x,[float(r['keyword_only_n']) for r in selected],color=COLORS[1],label='Keyword only within sampled frame')
    left=np.array([float(r['keyword_only_n']) for r in selected])
    ax.barh(x,[float(r['intersection_n']) for r in selected],left=left,color=COLORS[0],label='Any-topic and keyword')
    for j,r in enumerate(selected):
        ax.text(left[j]/2,j,r['keyword_only_n'],ha='center',va='center')
        ax.text(left[j]+float(r['intersection_n'])/2,j,r['intersection_n'],ha='center',va='center',color='white')
    ax.set_yticks(x,LABELS);ax.invert_yaxis();ax.set_xlabel('Eligible awards in original keyword sample');ax.legend(loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2,frameon=False)
    ax.set_title('Observed retrieval overlap within the keyword samples',loc='left',fontweight='bold');fig.tight_layout()
    save(fig,'01_retrieval_overlap',['tables/monetary_overlap.csv'],'Exact IDs after excluding recorded children. Topic-only retrieval outside the keyword frames is unobserved, not established to be zero. This stacked set partition avoids a misleading full-population Venn diagram.')
    fig,ax=plt.subplots(figsize=(8.5,4.8));x=np.arange(6)
    ax.scatter([float(r['count_jaccard']) for r in selected],x,c=COLORS[0],s=65,label='Count Jaccard',zorder=3)
    ax.scatter([float(r['monetary_jaccard']) for r in selected],x,c=COLORS[1],s=65,label='Known-money Jaccard',zorder=3)
    for j,r in enumerate(selected):ax.plot([float(r['count_jaccard']),float(r['monetary_jaccard'])],[j,j],color='#B8BDC5')
    ax.set_yticks(x,LABELS);ax.invert_yaxis();ax.set_xlim(0,1.02);ax.set_xlabel('Intersection / union within eligible keyword frame');ax.legend(frameon=False);ax.set_title('Award overlap and monetary overlap can diverge',loc='left',fontweight='bold');fig.tight_layout()
    save(fig,'02_monetary_jaccard',['tables/monetary_overlap.csv'],'Money weights use only known recorded nominal USD, with consistent nonchild eligibility. Missing amounts are not imputed. No population overlap is estimated.')
    agreement=read_csv(OUT/'tables/classifier_agreement.csv');pairs=[('primary','any_topic'),('primary','local_keyword'),('any_topic','local_keyword')]
    mat=np.array([[float(next(r['jaccard'] for r in agreement if r['domain']==d and r['method_a']==a and r['method_b']==b)) for a,b in pairs] for d in DOMAINS])
    fig,ax=plt.subplots(figsize=(8,4.8));im=ax.imshow(mat,cmap='Blues',vmin=0,vmax=1,aspect='auto')
    ax.set_yticks(range(6),LABELS);ax.set_xticks(range(3),['Primary vs\nany topic','Primary vs\nlocal keywords','Any topic vs\nlocal keywords'])
    for (i,j),v in np.ndenumerate(mat):ax.text(j,i,f'{v:.2f}',ha='center',va='center',color='white' if v>.55 else '#243444')
    fig.colorbar(im,ax=ax,label='Jaccard');ax.set_title('Classifier agreement across the 580-award local union',loc='left',fontweight='bold');fig.tight_layout()
    save(fig,'03_classifier_agreement',['tables/classifier_agreement.csv'],'Local regex labels and provisional topic labels are observed on the same frozen union. Agreement is not accuracy. LLM and human rows are absent because predictions and reference decisions are unavailable.')
    missing=read_csv(OUT/'tables/missingness_strata.csv');fields=['amount_usd','institution_country','recipient_institution','description','research_classification','start_date','end_date']
    mat=np.array([[float(next(r['missing_fraction'] for r in missing if r['dimension']=='domain' and r['group']==d and r['field']==f)) for f in fields] for d in DOMAINS])
    fig,ax=plt.subplots(figsize=(10,5));im=ax.imshow(mat*100,cmap='YlOrBr',vmin=0,vmax=max(50,100*mat.max()),aspect='auto')
    ax.set_yticks(range(6),LABELS);ax.set_xticks(range(len(fields)),['USD amount','Institution\ncountry','Institution','Description','Research\nflag','Start date','End date'])
    for (i,j),v in np.ndenumerate(mat):ax.text(j,i,f'{v:.0%}',ha='center',va='center',color='#243444')
    fig.colorbar(im,ax=ax,label='Missing (%)');ax.set_title('Metadata missingness differs across domain samples',loc='left',fontweight='bold');fig.tight_layout()
    save(fig,'04_missingness',['tables/missingness_strata.csv'],'Each domain has its original 100 memberships, including children. Domains overlap, so rows are not independent populations. Blank is missing; zero amount and false research flag are observed values.')
    sensitivity=[r for r in read_csv(OUT/'tables/robustness.csv') if r['domain']=='unique_awards'];names=['Baseline: exclude children','Retain children','Research flag true','Research true or unknown','Exclude largest award','Exclude largest 1% of known awards','Exclude starts in 2020–2021']
    fig,ax=plt.subplots(figsize=(9,5));x=np.arange(len(sensitivity));ax.barh(x,[float(r['observed_usd'])/1e6 for r in sensitivity],color=[COLORS[0]]+[COLORS[2]]*6)
    for i,r in enumerate(sensitivity):ax.text(float(r['observed_usd'])/1e6+3,i,f"{float(r['observed_usd'])/1e6:.2f}",va='center',fontsize=9)
    ax.set_yticks(x,names);ax.invert_yaxis();ax.set_xlim(0,580);ax.set_xlabel('Observed nominal commitments (USD million)');ax.set_title('Financial summaries depend on eligibility and large awards',loc='left',fontweight='bold');fig.tight_layout()
    save(fig,'05_monetary_sensitivity',['tables/robustness.csv'],'Unique-award frame; each sensitivity varies one rule from the nonchild baseline. Unknown research flags are retained only in the named sensitivity. Excluding pandemic-era starts is exploratory, not a temporal funding trend.')
    geo=read_csv(OUT/'tables/geographic_coverage.csv');allrow=geo[0];missingrow=geo[1]
    fig,ax=plt.subplots(figsize=(9,4.8));names=['Recipient institution country','Reported recipient-country field','Country mention in title/description'];counts=[int(allrow['institution_country_available_n']),int(allrow['recipient_country_available_n']),int(allrow['country_mention_candidate_n'])]
    ax.barh(range(3),counts,color=[COLORS[0],COLORS[2],COLORS[1]])
    for j,n in enumerate(counts):ax.text(n+6,j,f'{n}/580',va='center')
    ax.set_yticks(range(3),names);ax.invert_yaxis();ax.set_xlim(0,580);ax.set_xlabel('Unique awards');ax.set_title('Geographic metadata and lexical candidates are different evidence',loc='left',fontweight='bold')
    fig.text(.32,-.03,f"Country mentions occur in {missingrow['country_mention_candidate_n']}/{missingrow['n']} awards missing institution country.\nImplementation recovery and financial transfers remain unvalidated.",fontsize=9);fig.tight_layout()
    save(fig,'06_geographic_coverage',['tables/geographic_coverage.csv'],'Exact country-name screening is a separate, unvalidated lexical baseline. It is not AI extraction, role validation or proof of funding transfer. Confirmed implementation coverage is not plotted as zero.')
    fig,ax=plt.subplots(figsize=(11,6));ax.axis('off');ax.set_xlim(0,11);ax.set_ylim(0,6)
    boxes=[(.2,4.4,'Frozen snapshot\nHashes + V1 replay',True),(4,4.4,'Deduplicated awards\nFrame + hierarchy rules',True),(7.8,4.4,'Observed analyses\nOverlap / missingness / sensitivity',True),
        (.2,1.7,'Blinded reviewer files\nIndependent review pending',False),(4,1.7,'Structured model requests\nNo paid calls; execution pending',False),(7.8,1.7,'Validated observatory\nRequires complete bounded data',False)]
    for x,y,label,done in boxes:
        ax.add_patch(FancyBboxPatch((x,y),3,1,boxstyle='round,pad=.12',facecolor='#E6F0F5' if done else '#F7F1E6',edgecolor=COLORS[0] if done else COLORS[1]));ax.text(x+1.5,y+.5,label,ha='center',va='center',fontsize=10)
    for x1,y1,x2,y2 in [(3.3,4.9,3.8,4.9),(7.1,4.9,7.6,4.9),(5.5,4.2,5.5,2.9),(3.3,2.2,3.8,2.2),(7.1,2.2,7.6,2.2)]:ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='->',color='#64748B',lw=1.5))
    ax.text(.2,5.8,'From auditable feasibility evidence to a validated funding observatory',fontweight='bold',fontsize=13)
    ax.text(.2,.5,'Blue: completed computation. Amber: prepared infrastructure or future dependency.\nOriginal snapshot and prior results remain unchanged.',fontsize=10)
    save(fig,'07_workflow',['manifests/audit.json','manifests/review.json','manifests/model_preparation.json'],'Workflow separates completed empirical analyses from prepared validation and model execution. Burden analysis is gated until its sampling, financial and geographic prerequisites are met.')
    dump(OUT/'figures/lineage.json',LINEAGE)
    (OUT/'figures/CAPTIONS.md').write_text('# Figure captions\n\n'+'\n\n'.join(f"## {r['figure']}\n\n{r['caption']}\n\nSource: "+', '.join(r['sources']) for r in LINEAGE)+'\n',encoding='utf8')
    print('Exported',len(LINEAGE),'figures in SVG, PDF and 300-dpi PNG.')

if __name__=='__main__':run()
