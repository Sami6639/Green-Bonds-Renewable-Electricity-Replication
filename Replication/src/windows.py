from core import *
from measures import mini
def step8():
    # Keep all calendar years for differences BEFORE selecting rows. Check exposure t-3 where required.
    rows=[]
    for lab,s in sets.items():
        for h in range(3):
            strict=subset(lab,fd3=True)
            for name,u in [('FD',strict if h==2 else s),('FDcommon',strict)]:
                reg=Reg(u,[f'dg{h}'],fd=True)
                for dep in hyd:
                    rr=row(8,lab,name,'fd_'+dep,h,reg,[1])
                    rr['p_t']=2*ss.t.sf(abs(rr['t']),rr['groups']-1)
                    rows.append(rr)
    return adjust(rows)
def step9():
    rows=[]
    for lab,s in ext.items():
        for h in range(3):
            for name,need in [('ext',[f'g{h}']),('extCommon',terms)]:
                u=s.dropna(subset=need+controls)
                reg=Reg(u,[f'g{h}'])
                for dep in hyd:
                    z=row(9,lab,name,dep,h,reg,[1])
                    z['singles']=(u.groupby('year').size()==1).sum()
                    rows.append(z)
    return adjust(rows)
