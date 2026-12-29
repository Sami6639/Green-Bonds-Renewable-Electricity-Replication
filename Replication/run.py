"""Rebuild the analysis CSVs and every illustration from the included inputs."""
from pathlib import Path
import sys,os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
top=Path(__file__).resolve().parent
sys.path.insert(0,str(top/'src'))
import core
from core import *
from lag import sep
from mult import assembly,extra_sim
from loo import step10,brief
from influence import countrytrends,step11
out=top/'outputs'
out.mkdir(exist_ok=True)
def emit(r,f):
    r.to_csv(out/(f+'.csv'),index=False,float_format='%.12g')
def additional():
    # Calendar fixed effects remain in the direct no-growth-control comparisons.
    rows=[]
    for lab,s in sets.items():
        t=s.copy()
        t['three']=t.excl-t.other_pp.fillna(0)
        for h in range(3):
            rows.append(row(11,lab,'three_primary','three',h,Reg(t,[terms[h]]),[1],seed=a2.seeds[h]))
        for h in [1,2]:
            cv=np.eye(3)[h]-np.eye(3)[0]
            reg=Reg(t,terms)
            rows.append(row(11,lab,'three_H2','three',h,reg,cv))
            for short in [False,True]:
                core.controls=['gdp_growth_pct'] if short else controls
                rg=Reg(t,terms)
                core.controls=controls
                if short:
                    rows.append(row(11,lab,'omit_growth','excl',h,rg,cv))
                    rows.append(row(11,lab,'omit_growth_long','excl',h,rg,cv,reps=99999))
                # Exhaustive sign weights. Count ties, including the two all-equal signs.
                W=draw
                core.draw=lambda g,seed,reps:(2*((np.arange(2**g)[None,:]>>np.arange(g)[:,None])&1)-1).astype(float)
                try:
                    z=row(12,lab,'sign_omit' if short else 'sign','excl',h,rg,cv,reps=2**rg.g)
                    z['seed']=None
                    rows.append(z)
                finally: core.draw=W
    return adjust(rows)
def descriptives():
    sel=[];test=[]
    for lab,s in sets.items():
        z=s[['iso3','group','year','excl','incl','g0','g1','g2','raw0','raw1','raw2','flag','other_pp','nh_twh','den']].copy()
        z['s']=lab
        sel.append(z)
        for tag in ['G7','E7','All']:
            a=s if tag=='All' else s[s.group==tag]
            test.append(dict(s=lab,group=tag,n=len(a),clusters=a.iso3.nunique(),missing=a.raw0.isna().sum(),missing_window=a[['raw0','raw1','raw2']].isna().any(axis=1).sum(),other_missing=a.other_pp.isna().sum(),mean_share=a.excl.mean(),sd_share=a.excl.std(),mean_inc=a.incl.mean(),mean_exposure=a.g0.mean(),median_exposure=a.g0.median(),sd_exposure=a.g0.std(),p25=a.g0.quantile(.25),p75=a.g0.quantile(.75)))
    emit(pd.concat(sel),'membership')
    emit(pd.DataFrame(test),'description')
    a=sets['A']
    for y in ['excl','incl']:
        emit(a.groupby(['group','year'])[y].agg(['min','median','max','mean','size']).reset_index(),'trajectory_'+y)
    v=a.groupby('iso3')[['nh_twh','excl','den']].diff()
    pair=v.assign(iso3=a.iso3,year=a.year,opposite=(v.nh_twh*v.excl<0)).dropna()
    assert len(pair)==140 and pair.opposite.sum()==7
    emit(pair,'annual_changes')
    w=pd.read_csv(top/'data'/'reference_totals.csv').set_index('year')
    x=a.assign(GDP=a.gdp_current_usd/1e12,bond=a.gbsrc,power=a.den,renew=a.renewable_twh,nh=a.nh_twh,sw=a.ws*a.den/100)
    cols=['GDP','bond','power','renew','nh','sw']
    summary=[]
    for gr in ['G7','E7','All']:
        t=x if gr=='All' else x[x.group==gr]
        sums=t.groupby('year')[cols].sum()
        base=sums/w[cols]*100
        allz=pd.concat([sums,base.add_suffix('_pct'),w[cols].add_suffix('_base')],axis=1)
        allz['group']=gr
        allz['issuance_n']=t.groupby('year').bond.count()
        allz['systems']=w.systems
        summary.append(allz.reset_index())
    emit(pd.concat(summary),'coverage')
    dy=pd.read_csv(top/'data/energy_comparison.csv')
    assert len(dy)==154
    emit(dy.p_gap.abs().describe().rename('absolute_percent_gap').reset_index(),'energy_diagnostic')
    z=pd.read_csv(top/'data/overlap.csv')
    assert list(z.loc[z.group=='All','matched'])==[102,99,92]
    z['pct']=100*z.matched/z.positive
    emit(z,'match_rates')
    b=pd.read_csv(top/'data/bunds.csv')
    verify(b.increase,b.previous+b['first'])
    verify(b.increase.cumsum(),b.stock)
    emit(b,'bunds')
def main():
    descriptives()
    # All analytical results are built before the presentation layer.
    r=assembly();emit(r,'models')
    emit(sep(),'group_subsets')
    emit(countrytrends(),'trends')
    emit(step11(),'influence')
    emit(extra_sim(),'long_run')
    z=additional();emit(z,'additional')
    j=step10();emit(j,'deletions');emit(brief(j),'deletion_ranges')
    h=r.query("name=='lag_diff' and dep=='excl'").sort_values(['s','h'])
    assert list(h.holm.round(4))==[.036,.0419,.0294,.0869,.2958,.3668]
    assert h.across.min()>.088 and h.both.min()>.176
    assert np.allclose(z.query("name=='sign'").holm.values,[.03027344,.04101562,.02978516,.08642578,.30102539,.35559082],atol=1e-7)
    print('Passed membership, original estimates, timing, breadth, sign and document checks.')
    from exhibits import emit as write_tables
    write_tables()
    if '--analysis-only' not in sys.argv:
        from graphics import render
        render()
if __name__=='__main__':main()
