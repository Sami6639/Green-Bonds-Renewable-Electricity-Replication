from core import *
def step10():
    rows=[]
    for lab,s in sets.items():
        for country in sorted(s.iso3.unique()):
            u=s[s.iso3!=country]
            z=[]
            for k in range(3):
                reg=Reg(u,[f'g{k}'])
                for dep in hyd+['log_excl','twh_excl','growth_excl']:
                    z.append(row(10,lab,'level',dep,k,reg,[1],seed=a2.seeds[k] if dep in hyd else 42))
            reg=Reg(u,terms)
            for dep in hyd:
                for k in [1,2]:
                    z.append(row(10,lab,'H2',dep,k,reg,np.eye(3)[k]-np.eye(3)[0]))
            for k in range(3):
                f=subset(lab,fd3=k==2)
                reg=Reg(f[f.iso3!=country],[f'dg{k}'],fd=True)
                for dep in ('fd_excl','fd_incl'):
                    z.append(row(10,lab,'FD',dep,k,reg,[1]))
            for rr in z:
                rr['drop']=country
            rows.extend(z)
    r=pd.DataFrame(rows)
    r['holm']=r.groupby(['s','name','dep','drop']).p.transform(holm_adjust)
    return r
def brief(r):
    g=r.groupby(['name','dep','s','h'])
    tab=[]
    for (name,dep,lab,h),z in g:
        mn=z.loc[z.b.idxmin()];mx=z.loc[z.b.idxmax()]
        tab.append(dict(name=name,dep=dep,s=lab,h=h,minimum=mn.b,min_out=mn['drop'],maximum=mx.b,max_out=mx['drop'],pos=(z.b>0).sum(),nom=(z.p<.05).sum(),holm=(z.holm<.05).sum(),minp=z.p.min(),maxp=z.p.max(),minH=z.holm.min(),maxH=z.holm.max()))
    return pd.DataFrame(tab)
def show(r):
    z=brief(r)
    print(z[ ((z.name=='level')&(z.h==2))|((z.name=='FD')&(z.h==0)) | (z.name=='H2')].round(4).to_string(index=False))
    print('H2 excl',r[(r.name=='H2')&(r.dep=='excl')].pivot(index='drop',columns=['s','h'],values='holm').round(4).to_string())
    print('leave-one-out main excl',r[(r.name=='level')&(r.dep=='excl')].pivot(index='drop',columns=['s','h'],values='b').round(4).to_string())
    print('UK Germany France USA')
    print(r[(r.name=='level') & (r.h==2) & (r.dep=='log_excl') & r['drop'].isin(['GBR','DEU','FRA','USA','JPN','RUS'])][['s','drop','b','p','holm']].round(5).to_string(index=False))
