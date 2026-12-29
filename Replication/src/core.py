# QR estimation, cluster scores and null-imposed wild bootstrap
from pathlib import Path
import panel as a2
from panel import np,pd,verify,controls,holm_adjust,WEBB_WEIGHTS
from functools import lru_cache
import scipy.stats as ss
p=a2.p.copy()
verify(p.log1p_green_bond_usd_b,np.log1p(p.green_bond_usd_b))
verify(p.log_renewable_generation,np.log(p.renewable_twh))
verify(p.renewable_generation_log_growth,np.log(p.renewable_twh).groupby(p.iso3).diff())
p['E7']=p.group.eq('E7').astype(float)
p['fl3']=p.groupby('iso3').suspect.shift(3)
p['raw3']=p.groupby('iso3').gbsrc.shift(3)
for k in range(3):
    p[f'x{k}']=p[f'g{k}']*p['E7']
    p[f'l{k}']=p.groupby('iso3').log1p_green_bond_usd_b.shift(k)
    p[f'dg{k}']=p.groupby('iso3')[f'g{k}'].diff()
p['nobio']=p.renewable_ex_bio_share_pct
p['nohb']=100*(p.nh_twh-p.Bioenergy)/p.den
p['ws']=p.nohb-p.other_pp.fillna(0)
verify(p.nobio,100*(p.renewable_twh-p.Bioenergy)/p.den)
verify(p.nohb,p.ws+100*p['Other Renewables'].fillna(0)/p.den)
p['gapws']=p.ws-p.excl
p['gapbio']=p.nohb-p.excl
hyd=['incl','excl']
for d,col in zip(hyd,['renewable_twh','nh_twh']):
    p['twh_'+d]=p[col]
    p['log_'+d]=np.log(p[col])
    p['growth_'+d]=100*p.groupby('iso3')['log_'+d].diff()
    p['fd_'+d]=p.groupby('iso3')[d].diff()
def subset(lab, extended=False,fd3=False):
    q=p if extended else p[p.year.between(2014,2024)]
    ns=4 if fd3 else 3
    if lab=='B':
        q=q[~q[['fl'+str(j) for j in range(ns)]].eq(True).any(axis=1)]
    elif lab=='C':
        q=q[q[['raw'+str(j) for j in range(ns)]].gt(0).all(axis=1)]
    return q.copy()
sets={lab:subset(lab) for lab in 'ABC'}
for lab,s in sets.items():
    assert s.index.equals(a2.samples[lab].index)
ext={lab:subset(lab,True) for lab in 'ABC'}
assert p.duplicated(['iso3','year']).sum()==0
@lru_cache(maxsize=20)
def draw(g,seed=42,reps=9999):
    return np.random.default_rng(seed).choice(WEBB_WEIGHTS,size=(reps,g),replace=True).T.copy()
def design(s,terms,fd=False):
    # Keep nuisance columns before explicit regressors.
    arr=[np.ones((len(s),1))]
    if not fd:
        arr.extend([pd.get_dummies(s.iso3,drop_first=True,dtype=float).values,s[controls].values])
    arr.extend([pd.get_dummies(s.year,drop_first=True,dtype=float).values,s[terms].values])
    return np.column_stack(arr)
class Reg:
    def __init__(self,s,terms,fd=False):
        self.df=s
        self.terms=terms
        self.X=X=design(s,terms,fd)
        n,k=X.shape
        self.n=n;self.k=k
        assert np.isfinite(X).all() and np.linalg.matrix_rank(X)==k
        G,ii=np.unique(s.iso3.to_numpy(),return_inverse=True)
        self.clusters=G
        self.g=g=len(G)
        self.D=np.eye(g)[ii]
        self.corr=g/(g-1)*(n-1)/(n-k)
        Q,R=np.linalg.qr(X,mode='reduced')
        self.Q=Q
        self.A=np.linalg.solve(R,Q.T)
        self.h=np.sum(Q**2,axis=1)
        self.start=int(s.year.min())
        self.end=int(s.year.max())
    def contrast(self,cv):
        c=np.zeros(self.k)
        c[-len(self.terms):]=cv
        return c@self.A
    def test(self,dep,cv,seed=42,reps=9999):
        y=self.df[dep].to_numpy()
        assert np.isfinite(y).all()
        d=self.contrast(cv)
        b=d@y
        u=y-self.Q@(self.Q.T@y)
        S=(self.D*d[:,None]).T
        se=np.sqrt(self.corr*np.sum((S@u)**2))
        t=b/se
        ret=dict(b=b,se=se,t=t,n=self.n,groups=self.g,year0=self.start,year1=self.end)
        if not reps: return ret
        ur=u+d*(b/(d@d))
        E=self.D*ur[:,None]
        Z=E-self.Q@(self.Q.T@E)
        W=draw(self.g,seed,reps)
        tstar=((d@E)@W)/np.sqrt(self.corr*np.sum(((S@Z)@W)**2,axis=0))
        assert np.isfinite(tstar).all()
        pv=np.mean(np.abs(tstar)>=abs(t)-1e-10)
        lo,hi=b-np.quantile(tstar,[.975,.025])*se
        return dict(**ret,p=pv,lo=lo,hi=hi,seed=seed,reps=reps)
def row(step,lab,name,dep,h,reg,cv,**kw):
    return dict(step=step,s=lab,name=name,dep=dep,h=h,**reg.test(dep,cv,**kw))
def adjust(rows):
    r=pd.DataFrame(rows)
    if 'p' in r:
        r['holm']=r.groupby(['name','s','dep'],sort=False).p.transform(holm_adjust)
    return r
def compact(r,cols=['s','dep','h','b','se','p','holm','lo','hi','n']):
    print(r[cols].to_string(index=False,float_format=lambda x: f'{x:.5f}'))
terms=['g0','g1','g2']
def base3():
    r=[]
    for lab,s in sets.items():
        for k in range(3):
            reg=Reg(s,[f'g{k}'])
            for dep in hyd+['delta']:
                r.append(row(0,lab,'primary',dep,k,reg,[1],seed=a2.seeds[k]))
    r=adjust(r)
    cmp=a2.fit().rename(columns={'k':'h','sample':'s'})
    m=['b','se','p','lo','hi','holm']
    verify(r.sort_values(['s','dep','h'])[m].values,cmp.sort_values(['s','dep','h'])[m].values)
    return r
