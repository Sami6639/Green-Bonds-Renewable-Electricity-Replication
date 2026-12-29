from core import *
def influence(reg,dep,cv):
    y=reg.df[dep].to_numpy()
    d=reg.contrast(cv)
    b=d@y
    u=y-reg.Q@(reg.Q.T@y)
    h=reg.h
    assert h.max()<1-1e-7
    v=u@u/(reg.n-reg.k)
    cook=u**2*h/(reg.k*v*(1-h)**2)
    bn=b-u*d/(1-h)
    part=d*d/np.sum(d*d)
    assert abs(sum(part)-1)<1e-10
    geo=reg.df.iso3.to_numpy()
    yrs=reg.df.year.to_numpy()
    def tag(i):return f'{geo[i]}-{yrs[i]}'
    f=dict(b=b,lev=h.max(),hat=tag(h.argmax()),maxcook=cook.max(),cook=tag(cook.argmax()),
           bmin=bn.min(),low=tag(bn.argmin()),bmax=bn.max(),high=tag(bn.argmax()),
           shift=tag(abs(bn-b).argmax()),move=bn[abs(bn-b).argmax()]-b,ld=part.max(),
           part=tag(part.argmax()),maincl=reg.clusters[np.argmax(reg.D.T@part)],maincl_pct=max(reg.D.T@part))
    # Direct re-estimation confirms the extreme values for each deletion.
    for idx in [bn.argmin(),bn.argmax(),cook.argmax(),part.argmax()]:
        cvv=np.r_[np.zeros(reg.k-len(cv)),cv]
        keep=np.arange(reg.n)!=idx
        z=cvv@np.linalg.lstsq(reg.X[keep],y[keep],rcond=None)[0]
        np.testing.assert_allclose(z,bn[idx],atol=1e-8,rtol=1e-8)
    return f
def step11():
    rows=[]
    for lab,s in sets.items():
        for h in [0,1,2]:
            r=Reg(s,[f'g{h}'])
            for dep in ['excl','incl','log_excl','growth_excl','twh_excl']:
                rows.append(dict(s=lab,dep=dep,h=h,**influence(r,dep,[1])))
            r=Reg(subset(lab,fd3=h==2),[f'dg{h}'],fd=True)
            for dep in ['fd_incl','fd_excl']:
                rows.append(dict(s=lab,dep=dep,h=h,**influence(r,dep,[1])))
            r=Reg(s,[f'g{h}',f'x{h}'])
            rows.append(dict(s=lab,dep='H3',h=h,**influence(r,'excl',[0,1])))
        r=Reg(s,terms)
        for h in [1,2]:
            rows.append(dict(s=lab,dep='H2',h=h,**influence(r,'excl',np.eye(3)[h]-np.eye(3)[0])))
    return pd.DataFrame(rows)
def log_parts():
    rows=[]
    for lab,s in sets.items():
        t=s.copy()
        t['log_share']=np.log(t.excl/100)
        t['log_total']=np.log(t.den)
        verify(t.log_excl,t.log_share+t.log_total)
        for k in range(3):
            reg=Reg(t,[f'g{k}'])
            for dep in ('log_share','log_total','log_excl'):
                rows.append(row(11,lab,'parts',dep,k,reg,[1]))
            verify(rows[-3]['b']+rows[-2]['b'],rows[-1]['b'])
    return adjust(rows)
def countrytrends():
    # Additional diagnostic. Country linear trends, final country's omitted as a common trend is absorbed by year FE.
    rows=[]
    for lab,s in sets.items():
        t=s.copy()
        cols=[]
        for c in sorted(t.iso3.unique())[:-1]:
            t['tr'+c]=(t.year-2019)*t.iso3.eq(c)
            cols.append('tr'+c)
        for k in range(3):
            reg=Reg(t,cols+[f'g{k}'])
            for dep in ('incl','excl','log_excl','twh_excl','growth_excl'):
                rows.append(row(11,lab,'trend',dep,k,reg,[0]*len(cols)+[1]))
        reg=Reg(t,cols+terms)
        for h in [1,2]:
            for dep in hyd:
                rows.append(row(11,lab,'trendH2',dep,h,reg,np.r_[np.zeros(len(cols)),np.eye(3)[h]-np.eye(3)[0]]))
    return adjust(rows)
