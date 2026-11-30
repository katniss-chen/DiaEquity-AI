import numpy as np
import pandas as pd
from scipy.optimize import linprog

COMPONENTS=['Disease_Burden_Score','Supply_Gap_Score','Social_Vulnerability_Score','Health_Risk_Score']
DEFAULT=[30,30,25,15]

def simulate(data,budget=1000000,minimum=2000,share=.4,cap=.15,weights=DEFAULT):
    d=data.copy(); n=len(d); w=np.asarray(weights,dtype=float)
    if w.sum()<=0 or (w<0).any() or budget<=0 or minimum<0 or not 0<=share<=1 or not 0<cap<=1: raise ValueError('Invalid policy parameters.')
    d['Care_Gap_Index']=d[COMPONENTS].to_numpy()@(w/w.sum())
    d['Priority_Rank']=d.Care_Gap_Index.rank(ascending=False,method='min').astype(int)
    high=(d.Care_Gap_Index>=d.Care_Gap_Index.quantile(.75)).to_numpy()
    cases=d.Estimated_Diabetes_Cases.to_numpy(dtype=float)
    gap=d.Care_Gap_Index.to_numpy(dtype=float)
    case_score=(cases-cases.min())/max(cases.max()-cases.min(),1)
    benefit=.4*case_score+.6*gap/100
    if minimum>budget*cap or n*minimum>budget: raise ValueError('Minimum funding exceeds available budget or county cap.')
    result=linprog(-benefit,A_ub=[-high.astype(float)],b_ub=[-budget*share],A_eq=np.ones((1,n)),b_eq=[budget],bounds=[(minimum,budget*cap)]*n,method='highs')
    if not result.success: raise ValueError('No feasible allocation: '+result.message)
    strategies={'Equal Allocation':np.full(n,budget/n),'Population-Based':budget*cases/cases.sum(),'Care Gap-Based':budget*gap/gap.sum(),'DiaEquity Optimization':result.x}
    rows=[]
    for name,f in strategies.items():
        d[name]=f; ordered=np.sort(f); g=2*np.dot(np.arange(1,n+1),ordered)/(n*f.sum())-(n+1)/n
        rows.append({'Strategy':name,'Total Budget':f.sum(),'High-Priority Funding (%)':100*f[high].sum()/budget,'Weighted Benefit Score':100*np.dot(f,benefit)/budget,'Minimum County Funding':f.min(),'Zero-MD County Funding (%)':100*f[d.Primary_Care_MD.eq(0)].sum()/budget,'Gini Coefficient':max(0,g),'Policy Constraints Met':bool(np.isclose(f.sum(),budget) and f.min()>=minimum-1e-6 and f.max()<=budget*cap+1e-6 and f[high].sum()>=budget*share-1e-6)})
    return d,pd.DataFrame(rows)
