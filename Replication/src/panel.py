# Derived analytical inputs. No fill is used for a country with missing GDP or generation.
from pathlib import Path
import numpy as np
import pandas as pd
from typing import Iterable
D=Path(__file__).resolve().parents[1]/'data'



WEBB_WEIGHTS = np.array(
    [-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)]
)


def holm_adjust(pvalues: Iterable[float]):
    p = np.asarray(list(pvalues), dtype=float)
    m = len(p)
    order = np.argsort(p)
    adjusted_sorted = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        value = (m - rank) * p[idx]
        running = max(running, value)
        adjusted_sorted[rank] = min(running, 1.0)
    out = np.empty(m)
    for rank, idx in enumerate(order):
        out[idx] = adjusted_sorted[rank]
    return out

p=pd.read_csv(D/"country_panel.csv",float_precision="round_trip")
p=p.sort_values(["iso3","year"]).reset_index(drop=True)
assert len(p)==266 and p.groupby("iso3").year.apply(lambda x:list(x)==list(range(2006,2025))).all()
assert p.unreported.eq(p.green_bond_usd_b.eq(0).astype(int)).all()
p["gbsrc"]=p.green_bond_usd_b.mask(p.unreported.eq(1))
p["den"]=p.total_generation_twh
p["incl"]=p["renewable_share_pct"]=100*p.renewable_twh/p.den
p["nh_twh"]=p.renewable_twh-p.hydro_pp*p.den/100
p["excl"]=100*p.nh_twh/p.den
p["Bioenergy"]=p.bio_pp*p.den/100
p["Other Renewables"]=p.other_pp*p.den/100
p["renewable_ex_bio_share_pct"]=p.incl-p.bio_pp
p["delta"]=-p.hydro_pp
p["green_bond_intensity_pct_gdp"]=1e11*p.green_bond_usd_b/p.gdp_current_usd
p["total_generation_growth_pct"]=100*np.log(p.den).groupby(p.iso3).diff()
p["suspect"]=p.flag.eq(1)
p["log1p_green_bond_usd_b"]=np.log1p(p.green_bond_usd_b)
p["log_renewable_generation"]=np.log(p.renewable_twh)
p["renewable_generation_log_growth"]=p.groupby('iso3').log_renewable_generation.diff()
def verify(a,b): np.testing.assert_allclose(a,b,rtol=2e-12,atol=1e-11)
susp={('TUR',2017),('RUS',2018),('RUS',2024),('IND',2018)}
p['suspect']=[(r.iso3,r.year) in susp for r in p.itertuples()]
assert p.flag.eq(1).equals(p.suspect)
assert p.loc[p.suspect,'gbsrc'].isna().sum()==4
for k in range(3):
 for c,name in [('g','green_bond_intensity_pct_gdp'),('raw','gbsrc'),('fl','suspect')]:
  p[c+str(k)]=p.groupby('iso3')[name].shift(k)
q=p[p.year.between(2014,2024)].copy()
qc=q.loc[(q[['raw0','raw1','raw2']]>0).all(axis=1)].copy()
qb=q.loc[~q[['fl0','fl1','fl2']].any(axis=1)].copy()
samples=dict(A=q,B=qb,C=qc)
assert [len(s) for s in samples.values()]==[154,144,110]
assert set(qc.index).issubset(qb.index)
hvars=['incl','excl','delta']
controls=['gdp_growth_pct','total_generation_growth_pct']
assert q[hvars+controls+['g0','g1','g2']].notna().all().all()
seeds=[42,2026,2025]
def base(s,k):
    # Ordinary least squares, same design for each outcome.
    U=pd.get_dummies(s[['iso3','year']].astype(str),drop_first=True,dtype=float)
    X=np.column_stack([np.ones(len(s)),U,s[controls],s['g'+str(k)]])
    n,l=X.shape
    assert np.linalg.matrix_rank(X)==l
    cl,ids=np.unique(s.iso3,return_inverse=True)
    g=len(cl)
    assert g==14
    D=np.eye(g)[ids]
    # Frisch-Waugh-Lovell with QR. Fit nuisance-only model under the null.
    Q=np.linalg.qr(X[:,:-1])[0]
    x=X[:,-1]-Q@(Q.T@X[:,-1])
    xsq=x@x
    c=x/xsq
    M=np.eye(n)-Q@Q.T
    F=M-np.outer(x,c)
    S=(D*c[:,None]).T
    cor=g/(g-1)*(n-1)/(n-l)
    W=np.random.default_rng(seeds[k]).choice(WEBB_WEIGHTS,size=(9999,g),replace=True).T
    out=[]
    for dep in hvars:
        y=s[dep].values
        sr=F@y
        est=c@y
        se=np.sqrt(cor*np.sum((S@sr)**2))
        t=est/se
        E=(M@y)[:,None]*D
        z=(c@E@W)/np.sqrt(cor*np.sum(((S@F@E)@W)**2,axis=0))
        lo,hi=est-se*np.quantile(z,[.975,.025])
        assert np.isfinite(z).all()
        out.append(dict(k=k,dep=dep,n=n,clusters=g,years=s.year.nunique(),b=est,se=se,lo=lo,hi=hi,p=(abs(z)>=abs(t)).mean()))
    verify(out[1]['b']-out[0]['b'],out[2]['b'])
    return out
def fit():
    rows=[]
    for lab,s in samples.items():
        for k in range(3):
            for row in base(s,k):
                rows.append(dict(sample=lab,**row))
    R=pd.DataFrame(rows).sort_values(['sample','dep','k'])
    R['holm']=R.groupby(['sample','dep']).p.transform(holm_adjust)
    # Verify each rounded cell in submitted Table 2, in the order of the manuscript.
    A=R[(R['sample']=='A')&(R.dep=='incl')][['b','se','lo','hi','p','holm']]
    ref=[[1.376,1.413,-2.343,5.023,.447,.563],[2.426,1.507,-1.010,5.879,.282,.563],[2.88,1.619,-.21,5.96,.083,.249]]
    print('Tab2 max diff',np.max(np.abs(A.round(3).values-np.array(ref))))
    np.testing.assert_array_equal(A.round(3).values,ref)
    return R
