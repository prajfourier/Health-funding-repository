"""Parsimonious exploratory GLMs, with explicit failure and sparsity diagnostics."""
import warnings
import numpy as np
import statsmodels.api as sm
from scipy.stats import rankdata
from research_v2.common import *
from research_v2.analysis import values, available

def run():
    _,_,awards,_=load()
    rows=list(awards.values()); output=[]; diagnostics=[]; bins=[]; influences=[]
    for target in ['amount_usd','institution_country','description','research_classification','start_date','end_date']:
        selected=[r for r in rows if r.get('start_year') is not None]
        y=np.array([not available(values(r)[target]) for r in selected],dtype=float)
        X=np.array([[1,float(r['start_year'])-2020,int(bool(r.get('parent_awards')))] for r in selected])
        terms=['intercept','start_year_per_year_since_2020','recorded_child_vs_no_parent']
        diag=dict(outcome=target,frame_n=len(rows),model_n=len(y),excluded_missing_predictor_n=len(rows)-len(y),
            events=int(y.sum()),nonevents=int(len(y)-y.sum()),parameters=X.shape[1],
            minority_events_per_parameter=float(min(y.sum(),len(y)-y.sum())/X.shape[1]),
            predictor_missingness_handling='complete_predictors_only',status='not_fitted')
        separated=any(len(set(y[X[:,2]==v]))<2 for v in [0,1] if (X[:,2]==v).any())
        if min(y.sum(),len(y)-y.sum())<10*X.shape[1] or np.linalg.matrix_rank(X)<X.shape[1] or separated:
            diag['reason']='insufficient_minority_events_rank_deficiency_or_empty_child_outcome_cell'
            diagnostics.append(diag);continue
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            fit=sm.GLM(y,X,family=sm.families.Binomial()).fit(maxiter=100,tol=1e-10)
        p=fit.predict(); cov=np.asarray(fit.cov_params()); information=np.linalg.inv(cov)
        cond=float(np.linalg.cond(information))
        if not fit.converged or not np.isfinite(fit.params).all() or cond>1e8 or abs(fit.params).max()>20:
            diag.update(status='unstable_fit_suppressed',reason='convergence_separation_or_conditioning')
            diagnostics.append(diag);continue
        ci=fit.conf_int();se=fit.bse
        for j,term in enumerate(terms):
            output.append(dict(outcome=target,term=term,log_odds=float(fit.params[j]),se=float(se[j]),
                odds_ratio=float(np.exp(fit.params[j])),ci95_lower=float(np.exp(ci[j,0])),ci95_upper=float(np.exp(ci[j,1])),
                n=len(y),events=int(y.sum()),ci_method='model_based_Wald_exploratory'))
        inf=fit.get_influence(); leverage=inf.hat_matrix_diag; cook=inf.cooks_distance[0]
        auc=(rankdata(p)[y==1].sum()-y.sum()*(y.sum()+1)/2)/(y.sum()*(len(y)-y.sum()))
        diag.update(status='fitted',converged=bool(fit.converged),iterations=fit.fit_history['iteration'],
            information_condition=cond,max_abs_score=float(np.abs(X.T@(y-p)).max()),
            brier=float(np.mean((y-p)**2)),apparent_auc=float(auc),aic=float(fit.aic),
            deviance=float(fit.deviance),max_leverage=float(max(leverage)),max_cooks_distance=float(max(cook)),
            warnings=' | '.join(str(w.message) for w in caught),
            limitations='Conditional on selected frame; no funder/source adjustment; no causal or population interpretation; apparent diagnostics not cross-validation')
        diagnostics.append(diag)
        for b,idx in enumerate(np.array_split(np.argsort(p,kind='stable'),5),1):
            bins.append(dict(outcome=target,bin=b,n=len(idx),mean_predicted=float(p[idx].mean()),observed_missing=float(y[idx].mean())))
        for j in np.argsort(cook)[-10:][::-1]:
            influences.append(dict(outcome=target,award_id=selected[j]['id'],leverage=float(leverage[j]),cooks_distance=float(cook[j])))
        # Sensitivity to high influence is a diagnostic; not a selected replacement model.
        keep=cook<=4/len(y)
        if keep.sum()<len(y) and min(y[keep].sum(),keep.sum()-y[keep].sum())>=30 and np.linalg.matrix_rank(X[keep])==3:
            with warnings.catch_warnings(record=True):
                refit=sm.GLM(y[keep],X[keep],family=sm.families.Binomial()).fit(maxiter=100)
            diag['influence_removed_n']=int((~keep).sum())
            if not refit.converged or abs(refit.params).max()>20 or any(len(set(y[keep][X[keep,2]==v]))<2 for v in [0,1] if (X[keep,2]==v).any()):
                diag['influence_refit_status']='unstable_or_separated_coefficients_suppressed'
            else:
                diag['influence_refit_status']='converged'
                diag['max_abs_logodds_change_after_influence_exclusion']=float(np.max(abs(refit.params-fit.params)))
    write_csv(OUT/'tables/missingness_logistic.csv',output)
    write_csv(OUT/'tables/regression_diagnostics.csv',diagnostics)
    write_csv(OUT/'tables/regression_calibration.csv',bins)
    write_csv(OUT/'private/regression_influence.csv',influences)
    print('Missingness models:',Counter(r['status'] for r in diagnostics))

from collections import Counter
if __name__=='__main__':run()
