"""Human-only, weighted multi-label evaluation; blank/AI reference files are rejected.

Example after independent review: python -m research_v2.evaluate --predictions PATH
Predictions CSV: review_id and six disease columns, each yes/no. Review CSVs use
the exported template. Never run a metric on an unreviewed reference.
"""
import argparse
from collections import defaultdict
import numpy as np
from research_v2.common import *

def confusion(y,p,w):
    y=np.asarray(y,bool);p=np.asarray(p,bool);w=np.asarray(w,float)
    return np.array([w[y&p].sum(),w[~y&p].sum(),w[y&~p].sum(),w[~y&~p].sum()])

def scores(c):
    tp,fp,fn,tn=c
    return dict(precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn))

def kappa(y,p,w):
    tp,fp,fn,tn=confusion(y,p,w);n=tp+fp+fn+tn
    if not n:return None
    po=(tp+tn)/n;pe=((tp+fp)*(tp+fn)+(fn+tn)*(fp+tn))/(n*n)
    return ratio(po-pe,1-pe)

def metric_vector(Y,P,w):
    cs=[confusion(Y[:,j],P[:,j],w) for j in range(Y.shape[1])]
    fs=[scores(c)['f1'] for c in cs]
    micro=scores(np.sum(cs,axis=0))
    return {'micro_precision':micro['precision'],'micro_recall':micro['recall'],'micro_f1':micro['f1'],
        'macro_f1':None if any(f is None for f in fs) else float(np.mean(fs)),
        **{d+'_f1':fs[j] for j,d in enumerate(DOMAINS)}}

def design_intervals(Y,P,w,keys,frame='conditional_580_award_frame'):
    """Delete-one stratified jackknife with finite population correction.

    Variance sum_h (1-n_h/N_h)*(n_h-1)/n_h*sum_i(theta_hi-bar(theta_h))^2.
    Certainty strata contribute zero. Noncertainty singleton strata are refused.
    Approximate normal intervals are clipped to [0,1]; no invented zero for
    undefined ratios. Boundary intervals can be degenerate and are flagged.
    """
    point=metric_vector(Y,P,w);var={k:0. for k in point};bad=set()
    strata=defaultdict(list)
    for j,r in enumerate(keys):strata[r['stratum']].append(j)
    for s,idx in strata.items():
        n=int(keys[idx[0]]['n']);N=int(keys[idx[0]]['N'])
        if len(idx)!=n:raise ValueError('Incomplete reference stratum: do not silently reweight nonresponse')
        if n==N:continue
        if n<2:raise ValueError('Singleton noncertainty stratum has no variance estimate')
        reps=[]
        for i in idx:
            wr=w.copy();wr[idx]*=n/(n-1);wr[i]=0
            reps.append(metric_vector(Y,P,wr))
        for k in point:
            x=[r[k] for r in reps]
            if any(v is None for v in x):bad.add(k);continue
            x=np.asarray(x)
            var[k]+=(1-n/N)*(n-1)/n*float(((x-x.mean())**2).sum())
    return [dict(metric=k,estimate=v,ci95_lower=max(0,v-1.96*np.sqrt(var[k])) if v is not None and k not in bad else None,
        ci95_upper=min(1,v+1.96*np.sqrt(var[k])) if v is not None and k not in bad else None,
        status='undefined' if v is None or k in bad else 'boundary_or_zero_variance_use_caution' if var[k]==0 or v in [0,1] else 'approximate_design_interval',
        frame=frame) for k,v in point.items()]

def validated_reference(r1,r2,adj):
    if not r1 or set(r1)!=set(r2) or set(r1)!=set(adj):raise ValueError('Review sets do not match')
    for rid in r1:
        for r in [r1[rid],r2[rid],adj[rid]]:
            if r.get('human_independent')!='yes' or not r.get('reviewer_id') or not r.get('review_date'):
                raise ValueError('Actual independent human review identity and date required')
            if any(r.get(d) not in ['yes','no'] for d in DOMAINS):
                raise ValueError('Uncertain/incomplete labels remain; metrics withheld. Resolve or define a separate assessable frame.')
        if r1[rid]['reviewer_id']==r2[rid]['reviewer_id']:raise ValueError('Two different reviewers required')
        if adj[rid].get('adjudication_status')!='complete':raise ValueError('Adjudication incomplete')

def run(predictions):
    sets=[{r['review_id']:r for r in read_csv(OUT/'private'/f'{s}.csv')} for s in ['reviewer1','reviewer2','adjudication']]
    validated_reference(*sets)
    r1,r2,adj=sets;keys=read_csv(OUT/'private/review_key.csv');ids=[r['review_id'] for r in keys]
    pred={r['review_id']:r for r in read_csv(predictions)}
    if set(pred)!=set(ids) or set(adj)!=set(ids):raise ValueError('Prediction/reference/key sets must match exactly')
    if any(pred[i].get(d) not in ['yes','no'] for i in ids for d in DOMAINS):raise ValueError('Predictions must be explicit binary labels')
    Y=np.array([[adj[i][d]=='yes' for d in DOMAINS] for i in ids]);P=np.array([[pred[i][d]=='yes' for d in DOMAINS] for i in ids])
    A=np.array([[r1[i][d]=='yes' for d in DOMAINS] for i in ids]);B=np.array([[r2[i][d]=='yes' for d in DOMAINS] for i in ids]);w=np.array([float(k['weight']) for k in keys])
    metrics=[];matrix=[];agreements=[];summaries=[]
    for frame in sorted({k['evaluation_frame'] for k in keys}):
        idx=[j for j,k in enumerate(keys) if k['evaluation_frame']==frame]
        yf,pf,af,bf,wf=Y[idx],P[idx],A[idx],B[idx],w[idx]
        frame_metrics=design_intervals(yf,pf,wf,[keys[j] for j in idx],frame)
        if frame.startswith('topic_only_appendix'):
            for metric in frame_metrics:
                metric.update(ci95_lower=None,ci95_upper=None,status='descriptive_selected_appendix_only_no_population_interval')
        metrics.extend(frame_metrics)
        for j,d in enumerate(DOMAINS):
            c=confusion(yf[:,j],pf[:,j],wf)
            matrix.append(dict(frame=frame,domain=d,weighted_tp=c[0],weighted_fp=c[1],weighted_fn=c[2],weighted_tn=c[3],**scores(c)))
            agreements.append(dict(frame=frame,domain=d,weighted_agreement=float(np.average(af[:,j]==bf[:,j],weights=wf)),
                cohen_kappa_weighted=kappa(af[:,j],bf[:,j],wf),cohen_kappa_unweighted=kappa(af[:,j],bf[:,j],np.ones(len(wf)))))
        sets_union=(af|bf).sum(axis=1);sets_intersection=(af&bf).sum(axis=1)
        summaries.append(dict(frame=frame,n=len(idx),weighted_frame_n=float(wf.sum()),
            exact_multilabel_agreement=float(np.average(np.all(af==bf,axis=1),weights=wf)),
            mean_sample_jaccard=float(np.average(np.divide(sets_intersection,sets_union,out=np.ones(len(wf)),where=sets_union!=0),weights=wf))))
    write_csv(OUT/'tables/human_validation_metrics.csv',metrics)
    write_csv(OUT/'tables/human_confusion_matrices.csv',matrix)
    write_csv(OUT/'tables/human_reviewer_agreement.csv',agreements)
    dump(OUT/'manifests/human_evaluation.json',dict(utc=now(),n=len(ids),frames=summaries,
        prediction_sha256=sha(Path(predictions).read_bytes()),reference_hashes={s:sha((OUT/'private'/f'{s}.csv').read_bytes()) for s in ['reviewer1','reviewer2','adjudication']},
        inference='Frozen-frame and selected topic-only appendix evaluated separately; no pooled population recall; agreement before adjudication'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--predictions',required=True)
    run(parser.parse_args().predictions)
