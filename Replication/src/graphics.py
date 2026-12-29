"""Journal figures. All labels are reconstructed from numerically estimated series."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parents[1]
O=root/'outputs';F=root/'figures'
def read(t):return pd.read_csv(O/(t+'.csv'))
blue='#164E72';green='#00796C';gold='#AF501D';ink='#152F40';grey='#607585'
country={'CAN':'Canada','FRA':'France','DEU':'Germany','ITA':'Italy','JPN':'Japan','GBR':'United Kingdom','USA':'United States','BRA':'Brazil','CHN':'China','IND':'India','IDN':'Indonesia','MEX':'Mexico','RUS':'Russia','TUR':'Türkiye'}
def save(fig,n):
    fig.savefig(F/(n+'.pdf'),metadata={'CreationDate':None,'ModDate':None})
    fig.savefig(F/(n+'.png'),dpi=600)
    plt.close(fig)
def grid(a,axis='y'):
    a.grid(axis=axis,color='#D6DFE3',lw=.6,zorder=0)
    a.set_axisbelow(True)
def trail(inc=False):
    z=read('trajectory_incl' if inc else 'trajectory_excl')
    fig,axs=plt.subplots(1,2,figsize=(6.42,2.95),sharey=True)
    fig.subplots_adjust(left=.122,right=.965,bottom=.285,top=.855,wspace=.16)
    for a,g,letter,c in zip(axs,['G7','E7'],'ab',[blue,green]):
        t=z[z.group==g]
        grid(a)
        a.fill_between(t.year,t['min'],t['max'],color=c,alpha=.105,lw=0)
        for m,ls in [('min',':'),('max','--'),('median','-')]:
            a.plot(t.year,t[m],color=c,lw=1.65 if m=='median' else 1.1,ls=ls,marker='o' if m=='median' else None,ms=3.2)
        a.set(ylim=(0,100 if inc else 60),xlim=(2013.6,2024.4),xticks=range(2014,2025,2))
        a.set_title('('+letter+')  '+g,loc='left',weight='bold',pad=7)
    axs[0].set_ylabel(('Renewable' if inc else 'Non-hydro')+' share [%]')
    fig.text(.53,.119,'Year',ha='center')
    fig.legend(handles=[Line2D([],[],ls=u,color=ink,marker=m,ms=3,label=l) for u,m,l in [(':',None,'Minimum'),('-','o','Median'),('--',None,'Maximum')]],loc='lower center',ncol=3,bbox_to_anchor=(.53,-.017))
    save(fig,'Figure_S1' if inc else 'Figure_1')
def joint():
    m=read('models').query("name=='dlm' and dep=='excl'")
    f,axes=plt.subplots(1,3,figsize=(6.42,2.7),sharey=True)
    f.subplots_adjust(left=.159,right=.983,top=.8,bottom=.23,wspace=.14)
    for ax,(s,v),letter,c in zip(axes,m.groupby('s'),'abc',[blue,green,gold]):
        grid(ax,'x')
        y=2-v.h
        ax.axvline(0,color=ink,lw=1,ls='--')
        ax.errorbar(v.b,y,xerr=[v.b-v.lo,v.hi-v.b],color=c,capsize=3,fmt='o',ms=5,lw=1.4)
        for xx,yy in zip(v.b,y):
            ax.text(xx,yy+.20,'%.2f'%xx,color=c,ha='center',bbox=dict(facecolor='white',edgecolor='none',pad=.32))
        ax.set(yticks=[0,1,2],yticklabels=['Two years','One year','Same year'],ylim=(-.48,2.61),xticks=[-2,0,2,4],xlim=(-2.64,4.45))
        ax.set_title(f'({letter})  {s}   n = {int(v.n.iloc[0])}',weight='bold',loc='left',pad=7)
    f.text(.54,.045,'Joint slope [percentage points per percentage point of GDP]',ha='center')
    save(f,'Figure_2')
def dot(si=False):
    r=read('deletions').query("name=='H2' and dep=='excl'")
    main=read('models').query("name=='lag_diff' and dep=='excl'")
    grids=['B','C'] if si else ['A']
    f,axes=plt.subplots(1,2,figsize=((5.6,3.99) if si else (6.39,4.54)),sharey=True)
    f.subplots_adjust(left=.242 if si else .214,right=.97,top=.875,bottom=.21,wspace=.14)
    for j,ax in enumerate(axes):
        grid(ax,'x');ax.set(ylim=(-.65,13.65),yticks=list(range(14)),yticklabels=list(country.values())[::-1],xticks=[0,1,2,3],xlim=(-.06,3.02))
        ax.axvline(0,color=ink,lw=.85)
        ax.axhline(6.5,color='#899DA7',lw=.65)
        ax.set_title(['(a)  One year','(b)  Two years'][j],weight='bold',loc='left',pad=8)
        for i,lab in enumerate(grids):
            c=([green,gold][i] if si else [blue,green][j])
            t=r[(r.s==lab)&(r.h==j+1)].set_index('drop').loc[list(country)]
            ax.axvline(main[(main.s==lab)&(main.h==j+1)].b.iloc[0],ls='--',color=c,lw=1)
            for yy,b,ph in zip(range(13,-1,-1),t.b,t.holm):
                ax.plot(b,yy+((.13 if i==0 else -.13) if si else 0),ms=5,mec=c,mfc=c if ph<.05 else 'white',marker=['o','s'][i])
    f.text(.545,.101,'Lagged minus same-year slope [points per point of GDP]',ha='center')
    key=[Line2D([],[],color=ink,ls='none',marker='o',ms=5,mfc=fc,label=l) for l,fc in [('Holm p < 0.05',ink),('Holm p ≥ 0.05','white')]]
    if si:key=[Line2D([],[],marker=m,ms=4,color=c,ls='',label=l) for m,c,l in [('o',green,'B'),('s',gold,'C')]]+key
    key+=[Line2D([],[],color=grey,ls='--',label='All countries')]
    f.legend(handles=key,ncol=len(key),loc='lower center',bbox_to_anchor=(.51,.0),columnspacing=.85,handlelength=1.36,handletextpad=.41)
    save(f,'Figure_S3' if si else 'Figure_3')
def cells():
    p=pd.read_csv(root/'data/country_panel.csv').query('year>=2012').copy()
    p['cell']=p.unreported+p.flag
    c=p.pivot(index='iso3',columns='year',values='cell').loc[list(country)]
    f,ax=plt.subplots(figsize=(5.45,3.85))
    f.subplots_adjust(left=.25,right=.972,top=.85,bottom=.14)
    colors=[blue,'#DDE4E7','#D67A2F']
    ax.pcolormesh(np.arange(14),np.arange(15),c,cmap=ListedColormap(colors),edgecolors='white',lw=1)
    ax.set(xticks=np.arange(13)+.5,xticklabels=c.columns,yticks=np.arange(14)+.5,yticklabels=country.values())
    ax.xaxis.tick_top()
    ax.tick_params(axis='x',rotation=45)
    ax.invert_yaxis()
    for ii,jj in zip(*np.where(c.values==2)):ax.text(jj+.5,ii+.5,'×',color='black',ha='center',va='center')
    ax.axvline(2,color='#152F40',lw=1.3)
    ax.axhline(7,color='#152F40',lw=1.3)
    f.legend(handles=[Patch(facecolor=x,label=l) for x,l in zip(colors,['Positive record','Source blank','Flagged blank (×)'])],loc='lower center',ncol=3,columnspacing=1.18,handlelength=1.3,handletextpad=.5)
    save(f,'Figure_S2')
def toc():
    t=read('models').query("name=='lag_diff' and dep=='excl'")
    with plt.rc_context({'font.size':10,'legend.fontsize':10,'axes.labelsize':10,'xtick.labelsize':10,'ytick.labelsize':10}):
        f,ax=plt.subplots(figsize=(55/25.4,50/25.4))
        f.subplots_adjust(left=.174,right=.968,bottom=.313,top=.733)
        f.text(.5,.907,'Lagged − current slope',ha='center',weight='bold')
        f.text(.5,.794,'[points per point of GDP]',ha='center')
        grid(ax,'y');ax.axhline(0,color=ink,lw=.75)
        for j,(s,v) in enumerate(t.groupby('s')):
            ax.plot([j-.14,j+.14],v.b,lw=1,c=grey)
            for i,(v1,m,c) in enumerate(zip(v.b,['o','s'],[blue,gold])):ax.plot(j-.14+i*.28,v1,m,ms=4.6,mfc=c,mec=c)
        ax.set(xticks=[0,1,2],xticklabels=['A','B','C'],yticks=[0,.5,1,1.5],yticklabels=['0','0.5','1','1.5'],xlim=(-.52,2.52),ylim=(-.1,1.57))
        f.text(.57,.118,'Sample',ha='center')
        f.legend(handles=[Line2D([],[],color=c,ls='',marker=m,ms=4,label=l) for c,m,l in [(blue,'o','1 year'),(gold,'s','2 years')]],ncol=2,loc='lower center',bbox_to_anchor=(.5,-.039),handlelength=1.1,handletextpad=.22,columnspacing=1.2)
        save(f,'ToC')
def render():
    F.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10.35,'axes.titlesize':12,'axes.labelsize':10.35,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.spines.right':False,'text.color':ink,'axes.labelcolor':ink,'ytick.color':ink,'xtick.color':ink,'xtick.major.size':0,'ytick.major.size':0,'legend.frameon':False,'pdf.fonttype':42,'legend.fontsize':10.35})
    trail();trail(True);joint();dot();dot(True);cells();toc()
if __name__=='__main__':render()
