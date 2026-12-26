"""Run python stage4/experiment.py from project root. No random sampling."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats as st
out=Path(__file__).resolve().parent
def read(name):return pd.read_csv('stage1/data/'+name+'.csv')
u=read('assigned_users').set_index('customer_id',verify_integrity=True)
g=u.experiment_group.eq('free_delivery').to_numpy()
assert set(u.experiment_group)=={'free_delivery','control'} and u.assigned_at.eq('2026-09-28').all()
assert len(u)==42000 and g.sum()==21098
d=read('orders_clean')
assert d.order_id.is_unique and d.customer_id.map(u.experiment_group).eq(d.experiment_group).all()
assert d.customer_id.map(u.city).eq(d.city).all()
assert d.since_launch.equals(d.week.ge(9))
cost=json.loads(Path('upload/cost_sheet.json').read_text())
r=cost['gross_margin_on_goods']
d['v']=r*(d.gmv-d.discount)+d.delivery_fee-d.rider_cost-d.packaging_cost
d['adj']=d.v-r*d.refund_amount
d['without_fee']=d.v-d.delivery_fee
n=d[d.hour_band.eq('Night')].copy()
assert n.since_launch.all()
assert n.delivery_fee.eq(n.experiment_group.map({'control':25,'free_delivery':0})).all()
cal=read('store_nights')
keys=['store_id','order_date']
n=n.merge(cal[keys+['store_cost','night_orders']],on=keys,how='left',validate='m:1')
assert len(cal)==896 and cal.night_orders.gt(0).all() and n.night_orders.notna().all()
n['allocated']=n.v-n.store_cost/n.night_orders
n['allocated_adj']=n.allocated-r*n.refund_amount
assert abs(n.allocated.sum()-(n.v.sum()-cal.store_cost.sum()))<1e-6
day=d[d.since_launch & d.hour_band.eq('Day')]
assert day.delivery_fee.eq(15).all()
m2=pd.read_csv('stage3/period.csv').set_index('period')
for band,data in [('Night',n),('Day',day)]:
    for key,col in [('orders',len(data)),('gross',data.gmv.sum()),('before_store',data.v.sum()),('cm',data.allocated.sum() if band=='Night' else data.v.sum()),('adjusted_cm',data.allocated_adj.sum() if band=='Night' else data.adj.sum())]:
        assert abs(m2.loc[band,key]-col)<1e-5
def users(data):
    cols=['gmv','v','adj','delivery_fee','without_fee']+[k for k in ['allocated','allocated_adj'] if k in data]
    z=data.groupby('customer_id')
    a=z[cols].sum()
    a['orders']=z.size()
    return a.reindex(u.index,fill_value=0)
pre=users(d[~d.since_launch])
a=users(n)
dayusers=users(day)
assert a.orders.sum()==29343 and a.orders.eq(0).sum()==33032
assert a.orders[g].sum()==15754 and a.orders[~g].sum()==13589
assert a.orders.ge(2).sum()==7687
city=pd.crosstab(u.city,u.experiment_group)
city.to_csv(out/'city_balance.csv')
srm=st.binomtest(int(g.sum()),len(g),.5).pvalue
city_p=st.chi2_contingency(city).pvalue
print('allocation,city p',srm,city_p,city)
def parts(s):
    x=np.asarray(s,dtype=float)
    return x[g],x[~g]
def welch(x):
    t,c=parts(x)
    res=st.ttest_ind(t,c,equal_var=False)
    ci=res.confidence_interval()
    smd=(t.mean()-c.mean())/np.sqrt((t.var(ddof=1)+c.var(ddof=1))/2)
    return [t.mean(),c.mean(),t.mean()-c.mean(),ci.low,ci.high,res.pvalue,smd]
def delta(x,y):
    # Customer influence function for ratio of totals. Includes nonbuyers.
    est=[]; vari=[]
    for t,c in zip(parts(x),parts(y)):
        q=t.sum()/c.sum()
        est.append(q)
        vari.append(((t-q*c)/c.mean()).var(ddof=1)/len(c))
    v=est[0]-est[1]; se=np.sqrt(sum(vari)); z=st.norm.ppf(.975)
    return [*est,v,v-z*se,v+z*se,2*st.norm.sf(abs(v/se)),np.nan]
def relative(x):
    t,c=parts(x)
    se=np.sqrt(sum(y.var(ddof=1)/len(y)/y.mean()**2 for y in (t,c)))
    l=np.log(t.mean()/c.mean()); z=st.norm.ppf(.975)
    return [100*np.expm1(v) for v in [l,l-z*se,l+z*se]]
fields=['free','control','difference','lo95','hi95','p','smd']
def table(rows,name):
    df=pd.DataFrame.from_dict(rows,orient='index',columns=fields)
    df.to_csv(out/(name+'.csv'),index_label='metric')
    print(df.to_string())
    return df
balance=table({'Any purchase (%)':welch(100*pre.orders.gt(0)),'Orders/user':welch(pre.orders),'GMV/user':welch(pre.gmv),'AOV':delta(pre.gmv,pre.orders),'CM/user':welch(pre.v),'Days since signup':welch((pd.Timestamp('2026-09-28')-pd.to_datetime(u.signup_date)).dt.days)},'balance')
def measures(a):
    return {'Conversion (%)':welch(100*a.orders.gt(0)),'Orders/user':welch(a.orders),'AOV':delta(a.gmv,a.orders),'Variable CM/user':welch(a.v),'Allocated CM/user':welch(a.allocated),'Allocated CM/order':delta(a.allocated,a.orders)}
results=table({**measures(a),'Adjusted variable CM/user':welch(a.adj),'Adjusted allocated CM/user':welch(a.allocated_adj),'At least two orders (%)':welch(100*a.orders.ge(2)),'Orders/buyer':delta(a.orders,a.orders.gt(0)),'GMV/user':welch(a.gmv),'Fees/user':welch(a.delivery_fee),'Variable CM excluding fees/user':welch(a.without_fee),'Day orders/user':welch(dayusers.orders),'Day CM/user':welch(dayusers.v),'All-hours variable CM/user':welch(dayusers.v+a.v),'All-hours allocated CM/user':welch(dayusers.v+a.allocated)},'effects')
print('lift',relative(a.orders))
print('buyers, repeats',[(sum(x>0),sum(x>=2)) for x in parts(a.orders)])
weekly=[]; counts=[]
for w in range(9,17):
    j=users(n[n.week==w])
    counts.append(j.orders)
    for key,values in measures(j).items():
        weekly.append([w,str((pd.Timestamp('2026-08-03')+pd.Timedelta(weeks=w-1)).date()),key,*values])
weekly=pd.DataFrame(weekly,columns=['week','start','metric',*fields])
counts=pd.concat(counts,axis=1)
assert counts.sum(axis=1).eq(a.orders).all()
for i in range(8):
    weekly.loc[(weekly.week==9+i)&(weekly.metric=='Orders/user'),['lift_pct','lift_lo','lift_hi']]=relative(counts.iloc[:,i])
weekly.to_csv(out/'weekly.csv',index=False)
print(weekly[weekly.metric=='Orders/user'].to_string(index=False))
early=counts.iloc[:,:4].sum(axis=1)
late=counts.iloc[:,4:].sum(axis=1)
trend=table({'First four weeks':welch(early),'Last four weeks':welch(late),'Late minus early':welch(late-early),'Weekly slope':welch(counts.to_numpy()@((np.arange(8)-3.5)/42))},'novelty')
print('half lifts',relative(early),relative(late))
# Regression adjustment with separate slopes and HC3 standard errors.
cov=pd.concat([pre.orders.gt(0),pre.orders,pre.gmv,(pd.Timestamp('2026-09-28')-pd.to_datetime(u.signup_date)).dt.days,pd.get_dummies(u.city,drop_first=True)],axis=1).to_numpy(float)
cov=(cov-cov.mean(axis=0))/cov.std(axis=0)
X=np.column_stack([np.ones(len(u)),g,cov,g[:,None]*cov])
B=np.linalg.inv(X.T@X)@X.T
hat=(X*B.T).sum(axis=1)
def adjusted(s):
    y=np.array(s,dtype=float)
    coef=B@y
    se=np.linalg.norm(B[1]*(y-X@coef)/(1-hat))
    t=coef[1]
    return [coef[0]+t,coef[0],t,t-1.95996398454*se,t+1.95996398454*se,2*st.norm.sf(abs(t/se)),np.nan]
adjtab=table({k:adjusted(y) for k,y in [('Conversion (%)',100*a.orders.gt(0)),('Orders/user',a.orders),('Variable CM/user',a.v),('Allocated CM/user',a.allocated),('All-hours variable CM/user',a.v+dayusers.v),('Late minus early',late-early)]},'covariate_adjusted')
def holm(ps):
    ps=np.asarray(ps); ix=ps.argsort()
    return np.minimum(1,np.maximum.accumulate(ps[ix]*np.arange(len(ps),0,-1)))[ix.argsort()]
main=results.iloc[:4].copy()
main['holm_p']=holm(main.p)
main.to_csv(out/'main_holm.csv')
weeks=weekly[weekly.metric=='Orders/user'].copy()
weeks['holm_p']=holm(weeks.p)
weeks.to_csv(out/'weekly_frequency.csv',index=False)
print(main[['difference','holm_p']])
print(weeks[['week','holm_p']])
summary=[]
for label,mask in [('free_delivery',g),('control',~g)]:
    sub=a[mask]
    summary.append([label,len(sub),sub.orders.sum(),sub.orders.gt(0).sum(),sub.orders.eq(0).sum(),sub.orders.ge(2).sum(),sub.gmv.sum(),sub.v.sum(),sub.allocated.sum()])
summary=pd.DataFrame(summary,columns=['arm','assigned','orders','buyers','zero','repeat','gmv','variable_cm','allocated_cm'])
summary.to_csv(out/'arms.csv',index=False)
# Independent aggregate check against the raw assignments, calendar and deliveries.
import duckdb
sql=Path(out/'check.sql').read_text()
actual=duckdb.sql(sql).df().set_index('arm').sort_index()
np.testing.assert_allclose(actual,summary.set_index('arm').sort_index(),rtol=0,atol=1e-5)
assert abs(results.loc['Variable CM/user','difference']-results.loc['Fees/user','difference']-results.loc['Variable CM excluding fees/user','difference'])<1e-8
print('PASS',summary.to_string(index=False))
# Build the readout after all checks have passed.
def pv(x):return '<0.001' if x<.001 else f'{x:.4f}'
def row(*s):return '| '+' | '.join(map(str,s))+' |'
def head(*s):return [row(*s),row('---',*['---:']*(len(s)-1))]
def effects(t,holm=False):
    lines=head('Metric','Free','Control','Difference','95% CI','p',*(['Holm p'] if holm else []))
    for k,x in t.iterrows():
        places=4 if ('Orders' in k or 'weeks' in k or 'early' in k or 'slope' in k) else 2
        f=lambda v:f'{v:,.{places}f}'
        lines.append(row(k,f(x.free),f(x.control),f(x.difference),f'[{f(x.lo95)}, {f(x.hi95)}]',pv(x.p),*([pv(x.holm_p)] if holm else [])))
    return lines
lift=relative(a.orders)
L=['# Zippto Night Owl | M4 experiment readout','',
'**Keep the ₹25 night fee as the default.** The waiver increased orders, but lost contribution in every week. Test a narrower incentive against a paid control before expanding it. This experiment compared two prices for night access. It cannot tell us what would happen if night service closed.','',
f'From 28 September through 22 November 2026, the waiver lifted night orders per assigned user by **{lift[0]:.3f}%** (95% CI {lift[1]:.2f}% to {lift[2]:.2f}%). Night contribution before store costs fell **₹{-results.loc["Variable CM/user","difference"]:.2f} per assigned user**. No clear increase in conversion or basket size emerged.','',
'## Assignment and delivery checks','',
*head('Assignment','Assigned','Night buyers','Zero night orders','Two or more','Night orders')]
for x in summary.itertuples():L.append(row(x.arm,*[f'{k:,}' for k in [x.assigned,x.buyers,x.zero,x.repeat,x.orders]]))
L+=['',f'All 42,000 assignments were unique and dated 28 September. The exact binomial test against a 50/50 split gave p = {srm:.3f}. City composition was similar (chi-square p = {city_p:.3f}). Every recorded free-arm night delivery had a ₹0 fee, every control delivery ₹25. Day fees were ₹15 in both groups. These checks cannot verify the assignment algorithm.','',
'### Pre-launch balance, 3 August through 27 September','',
*effects(balance),'',
'The free group had a higher pre-launch purchase rate and slightly shorter account tenure. The absolute standardized differences were small (0.031 and 0.026). Retain the original groups. No pre-launch night orders existed, so baseline activity uses daytime deliveries.','',
'## Main effects over eight weeks','',
'All differences are free minus control. Percentage differences are percentage points. Money is INR. Conversion means at least one delivered night order. Variable CM is contribution after rider and packaging costs, before shared store costs. AOV is total gross GMV divided by total deliveries.','',
*effects(main,True),'',
f'Lost delivery fees of ₹{-results.loc["Fees/user","difference"]:.2f} per assignment exceeded the ₹{results.loc["Variable CM excluding fees/user","difference"]:.2f} improvement in contribution excluding fees. Shared store costs do not change with a customer’s assignment at a fixed operating schedule. Variable CM is therefore the pricing decision metric.','',
'### Additional outcomes and sensitivity checks','',
*effects(results.iloc[4:]),'',
'The allocated measures charge each order its share of ₹2,300 for that store-night. The denominator depends on demand in both groups. Treat these figures and their intervals as accounting comparisons conditional on observed allocations. Adjusted CM additionally deducts 22% of refunds. The all-hours measures combine daytime and night activity by assignment.','',
'More assigned users placed two or more night orders. Orders per buyer describe selected customers, so they do not isolate a causal effect on existing buyers. No follow-up after the offer ended is available to establish a lasting habit.','',
'## Did the effect fade?','',
*head('Week','Start','Free orders/user','Control orders/user','Lift','95% CI for lift','Holm p','Variable CM difference/user')]
for x in weeks.itertuples():
    money=weekly.loc[(weekly.week==x.week)&(weekly.metric=='Variable CM/user'),'difference'].item()
    L.append(row(x.week,x.start,f'{x.free:.4f}',f'{x.control:.4f}',f'{x.lift_pct:+.2f}%',f'[{x.lift_lo:.2f}%, {x.lift_hi:.2f}%]',pv(x.holm_p),f'{money:.2f}'))
L+=['',f'Lift fell from {relative(early)[0]:.2f}% in weeks 9–12 to {relative(late)[0]:.2f}% in weeks 13–16. The table below compares four-week counts per assigned user. For the change test, each customer contributes one late-minus-early difference. The slope uses all eight weekly counts per customer.','',
*effects(trend),'',
'The reduction is statistically clear. The second half still shows a positive average effect. Week 16 alone is consistent with either a modest decrease or increase. The pattern fits an early novelty effect, though other time-varying influences could contribute.','',
'## Baseline-adjusted sensitivity','',
*effects(adjtab),'',
'Linear regression used centered baseline purchase status, order count, GMV, days since signup and city indicators, each interacted with assignment. HC3 robust intervals account for unequal variances. The main frequency and contribution conclusions hold.','',
'## Statistical and reconciliation notes','',
'- Intention-to-treat analysis uses one record per assigned customer. Nonbuyers have zero counts and total contribution. No zero-valued baskets were imputed.',
'- Two-sided Welch tests compare customer means, including binary indicators. For AOV, orders per buyer and CM per order, customer-level delta-method standard errors account for repeated purchases. Relative lift uses log-ratio intervals. Weekly p-values test absolute frequency differences.',
'- Reported 95% intervals are pointwise. Holm corrections cover four main outcomes and separately eight weekly frequency comparisons. Other analyses are exploratory. Inference assumes independent customers and no material spillovers through shared stores.',
'- Day and night totals match Stage 3, including the refund sensitivity. Independent DuckDB SQL rebuilt assignment counts, buyers, repeaters, gross GMV and margins from the original inputs. All 896 store-nights had deliveries, so order allocation reconciles to the full calendar.',
'- The test covers the fee waiver only. It provides no randomized comparison of night availability and no direct evidence of long-term retention.']
(out/'Zippto_M4.md').write_text('\n'.join(L)+'\n',encoding='utf8')
