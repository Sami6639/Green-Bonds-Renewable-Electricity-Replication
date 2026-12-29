from core import *
def step1():
    rows=[]
    for lab, s in sets.items():
        reg=Reg(s,terms)
        for dep in hyd:
            for k in range(3):
                rows.append(row(1,lab,'dlm',dep,k,reg,np.eye(3)[k]))
    return adjust(rows)
def step2():
    rows=[]
    for lab,s in sets.items():
        reg=Reg(s,terms)
        for dep in hyd+['delta']:
            for h in [1,2]:
                rows.append(row(2,lab,'lag_diff',dep,h,reg,np.eye(3)[h]-np.eye(3)[0]))
    return adjust(rows)
def step3():
    rows=[]
    for lab,s in sets.items():
        for k in range(3):
            reg=Reg(s,[f'g{k}',f'x{k}'])
            for dep in hyd:
                for code,c in zip(['G7','E7','H3'],[[1,0],[1,1],[0,1]]):
                    rows.append(row(3,lab,code,dep,k,reg,c))
    return adjust(rows)
def sep():
    rows=[]
    for lab,s in sets.items():
        for k in range(3):
            for gp in ['G7','E7']:
                reg=Reg(s[s.group.eq(gp)],[f'g{k}'])
                for dep in hyd:
                    rows.append(row(3,lab,'split_'+gp,dep,k,reg,[1]))
    return adjust(rows)
