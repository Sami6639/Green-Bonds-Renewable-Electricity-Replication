import sys
from openpyxl import load_workbook
from pathlib import Path
import datetime as dt, re
import pandas as pd
rows=[]
for yr in range(2020,2025):
 for month in range(1,13):
    book=Path(sys.argv[1])/f'{yr}/{yr}-{month:02d}-excel-data.xlsx'
    wb=load_workbook(book,read_only=True,data_only=True)
    sh=wb.worksheets[-1]
    for r in sh.values:
        if 'Green' not in str(r[4]):continue
        assert r[0]=='DE000'
        rows.append((sh.title,''.join(str(c) for c in r[:3]),r[4],r[5],r[7]))
    wb.close()
x=pd.DataFrame(rows,columns=['date','ISIN','issuer','mat','face'])
x['date']=pd.to_datetime(x.date,format='%d.%m.%Y')

assert len(x)==262 and x.ISIN.nunique()==8
Y=x.pivot(index='date',columns='ISIN',values='face').fillna(0)
assert (Y.diff().fillna(0)>=0).all().all()
R=Y[Y.index.month==12]
r=R.diff().fillna(R)
z=pd.DataFrame({'year':R.index.year,'stock':R.sum(axis=1),'increase':r.sum(axis=1),'previous':r.where(R.shift(1)>0).sum(axis=1),'first':r.where(R.shift(1).fillna(0)==0).sum(axis=1),'lines':(R>0).sum(axis=1)})
print(z.to_csv(index=False),end='')
