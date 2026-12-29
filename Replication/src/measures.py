from core import *
def all_h(step,subset,name,deps,prefix='g',fd=False):
    rows=[]
    for lab,s in subset.items():
        for h in range(3):
            reg=Reg(s,[prefix+str(h)],fd=fd)
            for dep in deps: rows.append(row(step,lab,name,dep,h,reg,[1]))
    return adjust(rows)
def step4():
    return all_h(4,sets,'nonbio',['nobio','nohb','gapbio'])
def step5():
    return all_h(5,sets,'wind_solar',['ws','gapws'])
def step6():
    return all_h(6,sets,'logbond',hyd,'l')
def step7():
    # 100 times log change and TWh in levels.
    r=all_h(7,sets,'quantity',[x+'_'+y for x in ('twh','log','growth') for y in hyd])
    u=all_h(7,sets,'growth_logbond',['growth_incl','growth_excl'],'l')
    return pd.concat([r,u],ignore_index=True)
def mini(r):
    print(r.pivot(index=['name','dep','s'],columns='h',values=['b','p','holm']).round(5).to_string())
