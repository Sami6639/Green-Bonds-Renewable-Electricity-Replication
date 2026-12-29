from core import *
from lag import step1,step2,step3
from measures import step4,step5,step6,step7
from windows import step8,step9
def assembly():
    r=pd.concat([base3(),step1(),step2(),step3(),step4(),step5(),step6(),step7(),step8(),step9()],ignore_index=True)
    # Report the original Holm families, plus a separate across-samples sensitivity for the same question.
    r['across']=r.groupby(['name','dep']).p.transform(holm_adjust)
    r['type']=r.dep.str.replace(r'(?:incl|excl)$','',regex=True)
    r['both']=r.groupby(['name','type']).p.transform(holm_adjust)
    def odds(p):
        return np.array([min(1,max(q*np.sum(p>=q) for q in p if q<=v)) for v in p])
    for cols,val in [(['name','s','dep'],'holm'),(['name','dep'],'across'),(['name','type'],'both')]:
        for _,g in r.groupby(cols):
            verify(g[val].values,odds(g.p.values))
    return r
def extra_sim():
    cases=[]
    for lab,s in sets.items():
        for h in [1,2]:
            for dep in hyd:
                cases.append(row(12,lab,'H2',dep,h,Reg(s,terms),np.eye(3)[h]-np.eye(3)[0],reps=99999))
        for h in [0,1,2]:
            for dep in ['log_excl','growth_incl','fd_excl']:
                g=Reg(subset(lab,fd3=h==2),[f'dg{h}'],fd=True) if dep=='fd_excl' else Reg(s,[f'g{h}'])
                cases.append(row(12,lab,'alt',dep,h,g,[1],reps=99999))
            g=Reg(ext[lab].dropna(subset=controls+[f'g{h}']),[f'g{h}'])
            cases.append(row(12,lab,'ext','incl',h,g,[1],reps=99999))
    a=adjust(cases)
    a['across']=a.groupby(['name','dep']).p.transform(holm_adjust)
    return a
