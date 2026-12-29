"""Generate transcribable tables, notes and the complete supplementary tabulations."""
from pathlib import Path
import numpy as np, pandas as pd,json,csv
R=Path(__file__).resolve().parents[1];OUT=R/'outputs';E=R/'tables'
def data(f):return pd.read_csv(OUT/(f+'.csv'))
def f(v,n=3):return f'{v:.{n}f}'.replace('-','−')
def ci(r):return f(r.lo)+' to '+f(r.hi)
ns=dict(A=154,B=144,C=110)
def rows(tab,name='primary',dep='excl'):
    return tab[(tab.name==name)&(tab.dep==dep)].sort_values(['s','h'])
def one(tab,s,name,dep,h):
    r=tab[(tab.name==name)&(tab.dep==dep)&(tab.s==s)&(tab.h==h)]
    assert len(r)==1,(s,name,dep,h)
    return r.iloc[0]
def tables():
    m=data('models');z=data('additional');tr=data('trends');d=data('description')
    long=data('long_run');cv=data('coverage');L=data('deletion_ranges');g=data('group_subsets')
    db={}
    def add(k,title,w,heads,body,note,left=1):
        heads=heads.split('|')
        assert len(heads)==len(w) and all(len(b)==len(w) for b in body),k
        db[k]=dict(key=k,title=title,widths=w,heads=heads,body=[[str(x) for x in b] for b in body],note=note,left=left)
    test='Two-sided restricted wild cluster bootstrap-t, 14 countries, 9,999 Webb draws. '
    a=[]
    for s,v in d.groupby('s'):
        h=v.set_index('group')
        a.append([s,ns[s],h.loc['G7','n'],h.loc['E7','n'],h.loc['All','missing'],h.loc['All','missing_window'],f(h.loc['All','mean_share'],2),f(h.loc['All','mean_exposure'])])
    t=cv[(cv.year==2024)&(cv.group=='All')].iloc[0]
    add('1','Country-year coverage and average exposure, 2014–2024',[12,8,8,8,14,16,17,17],'Sample|n|G7|E7|Blank at t|Any blank|Share [%]|Issue [%]',a,
        'a) A retains all rows, B removes flagged histories, and C requires three positive records. Any blank covers years t to t − 2. Share is mean non-hydro generation as a percentage of total generation. Issue is mean issuance as a percentage of gross domestic product (GDP).\\n'.replace('\\n','\n')+
        'b) In 2024 the panel accounts for '+f(t.GDP_pct,2)+'% of world GDP, '+f(t.bond_pct,2)+'% of recorded world green issuance (13 observed amounts), '+f(t.power_pct,2)+'% of electricity and '+f(t.nh_pct,2)+'% of non-hydro renewable output in the 197-system electricity extract. Table S3 gives denominators.')
    a=[]
    for r in rows(m).itertuples():
        q=one(m,r.s,'primary','incl',r.h)
        a.append([r.s,r.h,f(r.b),ci(r),f(r.p),f(r.holm),f(q.b),f(q.holm)])
    add('2','Separate horizon estimates with and without hydroelectricity',[7,6,12,26,10,12,13,14],'Set|Lag|NH slope|95% interval, NH|p, NH|pₕ, NH|All slope|pₕ, all',a,
        'a) NH excludes hydro from the numerator. All includes hydro. Slopes are percentage points of share per percentage point of issuance/GDP. Lag is in years. A, B, and C use 154, 144, and 110 observations, respectively.\\n'.replace('\\n','\n')+
        'b) '+test+'Intervals are pointwise. pₕ denotes Holm adjustment over three horizons per sample and definition. Equation (6) includes country and year effects and both growth controls.')
    a=[[r.s,r.n,r.h,f(r.b),ci(r),f(r.p),f(r.holm),f(r.across)] for r in rows(m,'lag_diff').itertuples()]
    add('3','Lagged minus contemporaneous slopes in the joint model',[8,9,8,14,26,10,12,13],'Set|n|Lag|Difference|95% interval|p|pₕ (2)|pₕ (6)',a,
        'a) Equation (7) includes all three exposures. Lag denotes years before generation. Differences use percentage points of non-hydro share per percentage point of issuance/GDP.\\n'.replace('\\n','\n')+
        'b) '+test+'Pointwise intervals. Holm probabilities adjust over the two contrasts per sample or all six non-hydro contrasts.')
    a=[]
    for r in rows(m,'H3').itertuples():
        a.append([r.s,r.h]+[f(one(m,r.s,l,'excl',r.h).b) for l in ['G7','E7']]+[f(r.b),ci(r),f(r.p),f(r.holm)])
    add('4','Group-specific slopes and direct tests of heterogeneity',[7,7,11,12,14,27,10,12],'Set|Lag|G7|E7|E7 − G7|95% interval|p|pₕ',a,
        'a) Slopes from Equation (8) use non-hydro percentage points per percentage point of issuance/GDP. Lag in years. A, B, and C contain 154, 144, and 110 observations. Intervals and tests concern the interaction.\\n'.replace('\\n','\n')+'b) '+test+'Pointwise intervals. Holm adjustment covers the three interactions within each sample.')
    a=[]
    for lab,tab,name,dep,h in [('Output [TWh], lag 2',m,'quantity','twh_excl',2),('Log output, lag 2',m,'quantity','log_excl',2),('Log output with trends, lag 2',tr,'trend','log_excl',2),('Output growth, lag 2',m,'quantity','growth_excl',2),('Share change, lag 0',m,'FD','fd_excl',0),('Three fuels, 1 vs. 0',z,'three_H2','three',1),('No generation control, 1 vs. 0',z,'omit_growth','excl',1),('Country trends, 1 vs. 0',tr,'trendH2','excl',1)]:
        a.append([lab]+[vi for s in 'ABC' for r in [one(tab,s,name,dep,h)] for vi in [f(r.b),f(r.holm,4)]])
    add('5','Sensitivity of slopes and timing contrasts to specification',[34,11,11,11,11,11,11],'Specification|A|pₕ|B|pₕ|C|pₕ',a,
        'a) A, B, and C contain 154, 144, and 110 observations. Output excludes hydro. Growth is 100 times the log change. Share change uses annual differences. Three fuels include wind, solar, and bioenergy. The last three rows compare one-year and current slopes in share points.\\n'.replace('\\n','\n')+
        'b) '+test+'Holm adjustment is within sample and specification over three slopes or two contrasts. Tables S8–S12 give further results.')
    add('S1','Source series, transformations, and observation units',[21,32,47],'Source|Series and scale|Construction and scope',[
    ['IMF','Green Bond Issuances by Country [US$ billion]','Annual nominal flow. Store source blanks before creating the zero-coded version. World coverage uses the separate global flow.'],
    ['IMF','Cumulative Green Bond Issuances by Type of Currency','World breakdown only. The cumulative totals cannot reveal annual country coverage.'],
    ['World Bank','NY.GDP.MKTP.CD [US$]','GDP at current prices. Multiply the issuance series by one billion before dividing.'],
    ['World Bank','NY.GDP.MKTP.KD.ZG [%]','Annual real GDP growth, entered as reported.'],
    ['Ember','Generation by fuel [TWh]','Total includes all reported generation types. Hydro is subtracted only from the renewable numerator.'],
    ['Energy Institute','Statistical Review 2025 [TWh]','Total generation for 2014–2024 and a 2024 comparison of non-hydro shares.'],
    ['LSEG','Green security records','Security identifier for deduplication. Issuer identifier for country linkage. Issue year for matching.'],
    ['Bundesbank','Federal securities [€ billion]','Last available trading day of each month, 2020–2024. December levels define changes.'],
    ['German government','Allocation and impact reports','Dates eligible expenditure separately from security issuance.']],
    'a) IMF denotes International Monetary Fund. GDP denotes gross domestic product. LSEG denotes London Stock Exchange Group. TWh denotes terawatt-hours.\\n'.replace('\\n','\n')+
    'b) The archived panel begins in 2006. The 2014–2024 primary window uses 2012–2013 issuance for lags. The source manifest records snapshot identifiers and file checksums.',3)
    mem=data('membership');p=pd.read_csv(R/'data/country_panel.csv')
    a=[]
    for iso,h in mem.query("s=='A'").groupby('iso3'):
        t=p[(p.iso3==iso)&(p.year>=2014)]
        blank=', '.join(str(y) for y in t[t.unreported==1].year) or '—'
        a.append([iso,h.group.iloc[0],blank,', '.join(map(str,t[t.flag==1].year)) or '—']+[len(mem[(mem.s==s)&(mem.iso3==iso)]) for s in 'ABC'])
    add('S2','Country-level audit of issuance blanks and retained outcome years',[10,10,39,14,9,9,9],'Code|Group|Blank issuance years|Flagged|A|B|C',a,'a) Three-letter country codes identify the economies listed in Section 3.1. Dashes indicate no such records in 2014–2024. Counts refer to outcome years. A has 154 observations, B has 144, and C has 110.\\n'.replace('\\n','\n')+'b) Exposure histories start in 2012. A flag in year t affects rows t, t + 1, and t + 2 within the study window. Pre-2014 records appear in Figure S2.',4)
    a=[]
    t=cv[(cv.year==2024)&(cv.group=='All')].iloc[0]
    for nm,v,k in [('GDP [US$ trillion]','GDP',3),('Green issues [US$ billion]','bond',3),('Electricity [TWh]','power',2),('Renewables [TWh]','renew',2),('Non-hydro [TWh]','nh',2),('Wind and solar [TWh]','sw',2)]:
        a.append([nm,f(t[v],k),f(t[v+'_base'],k)]+[f(cv.loc[(cv.year==2024)&(cv.group==s),v+'_pct'].iloc[0],2) for s in ['G7','E7','All']])
    add('S3','Coverage of reference totals in 2024',[30,15,17,12,12,14],'Measure|Panel|Reference|G7 [%]|E7 [%]|Total [%]',a,'a) Both group percentages use the same reference total. Totals use unrounded inputs. World Bank and IMF world series supply the first two denominators. Russia has no reported 2024 green issuance amount. Electricity denominators cover 197 systems in the Ember extract.\\n'.replace('\\n','\n')+'b) GDP denotes gross domestic product. TWh denotes terawatt-hours. Renewables include hydro. Non-hydro subtracts hydroelectric output.')
    x=data('match_rates')
    add('S4','Country-year overlap of IMF issuance and LSEG securities',[13,14,11,21,20,21],'Sample|Group|n|IMF positive|LSEG match|Overlap [%]',[[r.s,r.group,r.n,r.positive,r.matched,f(r.pct,2)] for r in x.itertuples()],'a) Overlap divides matched positive country-years by all positive IMF country-years. It does not measure the percentage of dollars or the number of securities captured.\\n'.replace('\\n','\n')+'b) A is the full panel. B excludes flagged histories. C requires a positive record in each of three consecutive years.',2)
    b=data('bunds')
    add('S5','German green federal securities at year-end',[11,12,17,17,22,21],'Year|ISINs|Stock|Increase|Existing ISINs|New ISINs',[[r.year,r.lines,f(r.stock,2),f(r.increase,2),f(r.previous,2),f(r.first,2)] for r in b.itertuples()],
    'a) All amounts are nominal figures in billions of euros. ISIN denotes International Securities Identification Number. The first year starts from a zero green stock. An existing identifier has a positive amount in the preceding December.\\n'.replace('\\n','\n')+'b) Stock changes are specific to this window, in which the tracked lines do not decline. They are not a general measure of gross borrowing when redemptions occur.')

    a=[]
    for nm in ['primary','dlm','lag_diff']:
        for s in 'ABC':
            for h in range(int(nm=='lag_diff'),3):
                u=one(m,s,nm,'excl',h);v=one(m,s,nm,'incl',h)
                a.append([dict(primary='Separate',dlm='Joint',lag_diff='Contrast')[nm],s,h,f(u.b),f(u.se),f(u.p),f(u.holm),f(v.b),f(v.se),f(v.p),f(v.holm)])
    add('S6a','Horizon slopes and timing contrasts by outcome',[16,6,6,9,9,9,9,9,9,9,9],'Model|Set|Lag|NH|SE|p|pₕ|Incl.|SE|p|pₕ',a,
    'a) NH and Incl. are slopes for non-hydro and inclusive shares in percentage points per percentage point of issuance/GDP. SE denotes country-clustered standard error. Joint includes all three horizons. Contrast compares a lag with the same-year slope within that model.\\n'.replace('\\n','\n')+
    'b) '+test+'Holm adjustment spans three slopes or two contrasts within each definition and sample. Sample sizes are 154 (A), 144 (B), and 110 (C).')
    a=[]
    for nm in ['primary','lag_diff']:
        for r in rows(m,nm,'delta').itertuples():
            a.append(['Slope' if nm=='primary' else 'Contrast',r.s,r.h,r.n,f(r.b),ci(r),f(r.p),f(r.holm)])
    add('S6b','Direct comparisons of non-hydro and hydro-inclusive estimates',[15,7,7,9,14,26,11,11],'Quantity|Set|Lag|n|NH − Incl.|95% interval|p|pₕ',a,
    'a) The outcome in every row is non-hydro minus inclusive share on identical observations. The difference in slopes is estimated directly for each separate horizon. Contrast rows test changes in the lagged minus current difference.\\n'.replace('\\n','\n')+'b) '+test+'Pointwise intervals. Holm adjustment covers three slopes or two contrasts.')
    a=[]
    for s in 'ABC':
        for group in ['G7','E7']:
            for h in range(3):
                r=one(g,s,'split_'+group,'excl',h);i=one(g,s,'split_'+group,'incl',h)
                a.append([s,group,h,r.n,f(r.b),ci(r),f(r.p),f(r.holm),f(i.b),f(i.holm)])
    add('S7','Separate within-group models',[7,9,7,8,11,25,9,9,10,10],'Set|Group|Lag|n|NH|95% interval, NH|p|pₕ|Incl.|pₕ, all',a,
    'a) Each model has seven countries, its own year effects and common controls within the group. The interaction test in Table 4 uses all 14 countries. NH excludes hydro and Incl. includes it.\\n'.replace('\\n','\n')+
    'b) Two-sided wild cluster bootstrap-t, 9,999 Webb draws. Intervals and the first two p columns refer to NH. Holm adjustment is within group, definition and sample across the three horizons. Seven clusters warrant particular caution.')
    def byh(setslist):
        a=[]
        for l,tab,nm,dep in setslist:
            for s in 'ABC':
                d0=[l,s]
                for h in range(3):
                    v=one(tab,s,nm,dep,h)
                    d0.extend([f(v.b),f(v.holm)])
                a.append(d0)
        return a
    w=[28,8,11,10,11,10,11,11]
    hh='Specification|Set|Year 0|pₕ|Year 1|pₕ|Year 2|pₕ'
    add('S8','Fuel aggregation and scaling of issuance',w,hh,byh([('Wind and solar',m,'wind_solar','ws'),('No hydro or bio',m,'nonbio','nohb'),('Three fuels',z,'three_primary','three'),('Log issuance',m,'logbond','excl')]),
    'a) Non-hydro generation is the starting point. Three fuels include wind, solar and bioenergy. No hydro or bio retains other reported renewables. Log issuance uses Equation (5) with the non-hydro share. The remaining rows use Equation (4).\\n'.replace('\\n','\n')+'b) '+test+'Holm adjustment covers three slopes per row. A, B, and C have 154, 144, and 110 observations.')
    add('S9','Alternative measures of renewable output',w,hh,byh([('TWh, NH',m,'quantity','twh_excl'),('TWh, inclusive',m,'quantity','twh_incl'),('Log, NH',m,'quantity','log_excl'),('Log, inclusive',m,'quantity','log_incl'),('Growth, NH',m,'quantity','growth_excl'),('Growth, inclusive',m,'quantity','growth_incl'),('Log, NH + trends',tr,'trend','log_excl')]),
    'a) TWh denotes terawatt-hours. NH excludes hydro. Inclusive restores it. Growth is the annual log change multiplied by 100. The last three rows include country-specific linear trends. Units are outcome units per percentage point of issuance/GDP.\\n'.replace('\\n','\n')+
    'b) '+test+'Holm adjustment spans three slopes per row. A, B, and C have 154, 144, and 110 observations.')
    a=[]
    for nm,label,dep in [('FD','First difference','fd_excl'),('FDcommon','Fixed FD rows','fd_excl'),('ext','Extended','excl'),('extCommon','Fixed extended','excl')]:
        for v in rows(m,nm,dep).itertuples():
            a.append([label,v.s,v.h,v.n,str(v.year0)+'–24',f(v.b),f(v.p),f(v.holm)])
    add('S10','Annual changes and extended estimation windows',[23,8,8,9,16,12,12,12],'Model|Set|Lag|n|Years|Slope|p|pₕ',a,
    'a) First differences (FD) include year effects only. Lag two also uses issuance at t − 3. Fixed FD uses that restriction for every horizon. The extended source history starts in 2006. Growth and lag construction determine the earliest estimable year. Fixed extended imposes the common exposure window.\\n'.replace('\\n','\n')+'b) All outcomes exclude hydro. '+test+'Holm adjustment spans three horizons for each model and set. All models include 14 countries.')
    a=[]
    for s in 'ABC':
        for h in [1,2]:
            v=L[(L.s==s)&(L.h==h)&(L.name=='H2')&(L.dep=='excl')].iloc[0]
            j=data('influence').query("dep=='H2' and s==@s and h==@h").iloc[0]
            a.append([s,h,f(v.minimum),v.min_out,f(v.maximum),v.max_out,str(int(v.holm))+'/14',j.maincl,f(j.maincl_pct*100,1)])
    add('S11a','Influence on the two timing contrasts',[8,8,11,12,11,12,13,13,12],'Set|Lag|Min.|Omit|Max.|Omit|pₕ < .05|Largest|Wt. [%]',a,
    'a) Min. and Max. are extremes after omitting one country at a time. Omit identifies the country removed. Counts use 13 clusters, with two-sided bootstrap tests, 9,999 draws and two contrasts per Holm family.\\n'.replace('\\n','\n')+'b) Largest identifies the country with the greatest share of squared least-squares weights for the contrast in the undeleted sample. Wt. reports that percentage. The full deletion series is in deletions.csv.')
    a=[]
    for name,tab,nm,dep in [('Country trends',tr,'trendH2','excl'),('Omit generation growth',z,'omit_growth','excl'),('Three fuels',z,'three_H2','three')]:
        for r in rows(tab,nm,dep).itertuples():
            a.append([name,r.s,r.h,r.n,f(r.b),f(r.p,4),f(r.holm,4)])
    add('S11b','Sensitivity of timing contrasts to controls and fuel coverage',[32,9,9,10,14,13,13],'Model|Set|Lag|n|Contrast|p|pₕ',a,'a) Omit generation growth retains real GDP growth and both sets of fixed effects. Three fuels are wind, solar and bioenergy. All comparisons concern the lagged minus current slope.\\n'.replace('\\n','\n')+'b) '+test+'Holm adjustment covers two contrasts per sample and specification.')
    a=[]
    for r in rows(m,'lag_diff').itertuples():
        a.append([r.s,r.h,f(r.p,4),f(r.holm,4),f(one(long,r.s,'H2','excl',r.h).holm,4),f(one(z,r.s,'sign','excl',r.h).holm,4),f(r.across,4),f(r.both,4)])
    add('S12','Bootstrap weights and alternative multiplicity families',[8,8,13,14,14,14,14,15],'Set|Lag|Raw p|Webb|Long|Signs|Six|Twelve',a,
    'a) Raw p uses 9,999 Webb draws. Webb, Long (99,999 draws), and Signs (all 16,384 Rademacher weight vectors) give two-contrast Holm probabilities. These are two-sided null-imposed country bootstrap tests on the same 14 clusters. Sign enumeration removes simulation error for those weights.\\n'.replace('\\n','\n')+'b) Six pools the non-hydro timing contrasts across samples. Twelve adds the inclusive contrasts. Both use 9,999 Webb draws. A, B, and C have 154, 144, and 110 rows.')
    return db
def emit():
    E.mkdir(exist_ok=True)
    db=tables()
    for k,v in db.items():
        with (E/('Table_'+k+'.csv')).open('w',encoding='utf-8-sig',newline='') as f0:
            w=csv.writer(f0);w.writerow(v['heads']);w.writerows(v['body'])
    (E/'tabulations.json').write_text(json.dumps(db,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':emit()
