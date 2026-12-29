from pathlib import Path as P
import pandas as pd,numpy as np,pyarrow.parquet as pq
import sys
root=P(sys.argv[1]);update=P(sys.argv[2])
read=lambda f,cols=None:pq.ParquetFile(f).read(columns=cols).to_pandas()
t=read(next(root.rglob('*Araci_Kurum*parquet')))
t['year']=pd.to_numeric(t.IssueDate.str[:4]); t['id']=t.IssuerOAPermID.astype('string')
t['green']=t.IsGreenBond.astype('string').eq('1')
d=t[t.green & t.year.between(2012,2024)].copy()
ds=[]
for directory, idcol,s in [(root/'Climate_Energy_Expansion_Parquet','organization_id','corp'),(root/'Global_Banking_Final_Parquet','bank_id','banks'),(update,'permid','update')]:
 for f in directory.rglob('*.parquet'):
  cc=pq.ParquetFile(f).schema_arrow.names
  cols=[idcol,'country','name']
  if set(cols).issubset(cc):
   a=read(f,cols).dropna(subset=[idcol,'country']).drop_duplicates().rename(columns={idcol:'id'});a['id']=a.id.astype('string');a['source']=s;ds.append(a)
l=pd.concat(ds,ignore_index=True).drop_duplicates()
l['country']=l.country.str.strip().replace({'Türkiye':'Turkey','Turkiye':'Turkey','Türkiye, Republic of':'Turkey','China (Mainland)':'China','Russian Federation':'Russia','United States of America':'United States'})
labels=dict(zip(['Canada','France','Germany','Italy','Japan','United Kingdom','United States','Brazil','China','India','Indonesia','Mexico','Russia','Turkey'],['CAN','FRA','DEU','ITA','JPN','GBR','USA','BRA','CHN','IND','IDN','MEX','RUS','TUR']))
noc=l.groupby('id').country.nunique()
valid=l[l.id.isin(noc[noc==1].index)]
countries=valid.set_index('id').country.to_dict()
d['country']=d.id.map(countries);d['iso3']=d.country.map(labels)

fn=['EJVAssetID','ISIN','IssuerOAPermID','IssuerName','IssueDate','RCSCurrencyLeaf','IsGreenBond']
g0=pd.concat([read(f,fn) for f in root.rglob('*Gunluk*parquet')],ignore_index=True).drop_duplicates()
g=g0[g0.IsGreenBond.astype(str)=='1'].copy()
g['year']=pd.to_numeric(g.IssueDate.str[:4]);g=g[g.year.between(2012,2024)];g['id']=g.IssuerOAPermID.astype('string')
g['iso3']=g.id.map(countries).map(labels)

add=g[~g.EJVAssetID.isin(t.EJVAssetID)].copy()
a=pd.concat([d,add],ignore_index=True)
assert a.EJVAssetID.is_unique
a['country']=a.id.map(countries)
a['org']=a['country'].map(labels)
a['code']=a.org
assert a[a.id.isin(noc[noc>1].index)].empty
u=a[a.year>=2014].copy()

assert len(u)==8775 and u.org.notna().sum()==1384
assert u.loc[u.org.notna(),'id'].nunique()==489
p=pd.read_csv(P(__file__).resolve().parents[1]/'data'/'country_panel.csv')
p=p[p.year>=2014].copy()
for h in [1,2]:
 for col in ['flag','unreported']:
  a=pd.read_csv(P(__file__).resolve().parents[1]/'data'/'country_panel.csv')
  p[col+str(h)]=a.groupby('iso3')[col].shift(h).loc[p.index]
p['match']=pd.MultiIndex.from_frame(p[['iso3','year']]).isin(list(u[['org','year']].dropna().itertuples(index=False,name=None)))
def aggregate(x):
 return dict(n=len(x),positive=int((x.unreported==0).sum()),matched=int((x.match & x.unreported.eq(0)).sum()))
out=[]
for name,t in [('A',p),('B',p[p[['flag','flag1','flag2']].sum(axis=1)==0]),('C',p[p[['unreported','unreported1','unreported2']].sum(axis=1)==0])]:
 for label in ['G7','E7','All']:
  out.append(dict(s=name,group=label,**aggregate(t if label=='All' else t[t.group==label])))
print(pd.DataFrame(out).to_csv(index=False),end='')
