"""Run from project root with upload/, stage1/data/ and stage2/answers.sql."""
import json,math,re
from decimal import Decimal
from pathlib import Path
import pandas as pd
import duckdb
out=Path(__file__).resolve().parent
read=lambda name:pd.read_csv(name+'.csv')
c=json.loads(Path('upload/cost_sheet.json').read_text(),parse_float=Decimal)
def scale(v):
    assert v*100==int(v*100)
    return int(v*100)
rate=scale(c['gross_margin_on_goods'])
pack=scale(c['packaging_cost_per_order'])
fixed=scale(c['night_store_cost_per_store_per_night_inr'])
prices=read('upload/cost_rider_by_hour').set_index('hour').rider_cost_per_order
d=read('stage1/data/orders_clean')
d=d[d.since_launch].copy()
cal=read('stage1/data/store_nights')
stores=read('upload/stores').query('night_enabled')
assert cal.store_cost.eq(fixed/100).all()
keys=['city','store_id','order_date']
expected=stores.merge(pd.DataFrame({'order_date':pd.date_range('2026-09-28','2026-11-22').strftime('%Y-%m-%d')}),how='cross')
assert len(expected)==len(cal)==896 and set(map(tuple,expected[keys].values))==set(map(tuple,cal[keys].values))
assert d.rider_cost.eq(d.hour.map(prices)).all() and d.packaging_cost.eq(pack/100).all()
bands=['00–04','04–06','06–22','22–24']
d['band']=pd.cut(d.hour,[0,4,6,22,24],right=False,labels=bands).astype(str)
assert d.band.eq(bands[0]).equals(d.hour_band.eq('Night'))
# Every monetary column below is an integer in 1/10,000 INR.
for src,dest in [('gmv','gross'),('discount','discounts'),('delivery_fee','fees'),('refund_amount','refunds'),('rider_cost','rider')]:
    p=d[src]*100
    assert (p-p.round()).abs().max()<1e-6
    d[dest]=p.round().astype('int64')*100
d['orders']=1
d['packaging']=pack*100
d['goods']=(d.gross-d.discounts)//100*rate
d['revenue']=d.goods+d.fees
d['before_store']=d.revenue-d.rider-d.packaging
d['refund_effect']=d.refunds//100*rate
cols='orders gross refunds discounts goods fees revenue rider packaging before_store refund_effect'.split()
def finish(x):
    x=x.fillna(0).astype('int64')
    x['cm']=x.before_store-x.store_cost
    x['adjusted_cm']=x.cm-x.refund_effect
    return x
night=d[d.hour<4]
sn=cal.set_index(keys)[['night_orders']].join(night.groupby(keys)[cols].sum()).fillna(0)
assert sn.orders.eq(sn.night_orders).all() and sn.orders.sum()==len(night)
sn['store_cost']=fixed*100
sn=finish(sn.drop(columns='night_orders'))
cities=sorted(d.city.unique())
ix=pd.MultiIndex.from_product([cities,bands],names=['city','band'])
x=d.groupby(['city','band'])[cols].sum().reindex(ix,fill_value=0)
x['store_cost']=0
for k,v in sn.groupby(level='city').store_cost.sum().items(): x.loc[(k,bands[0]),'store_cost']=v
x=finish(x)
co=x.groupby(level=0).sum()
bo=x.groupby(level=1).sum()
dn=x.reset_index().assign(period=lambda z:z.band.eq(bands[0]).map({True:'Night',False:'Day'})).groupby(['city','period'])[x.columns].sum()
p=dn.groupby(level='period').sum()
nc=dn.xs('Night',level=1)
pd.testing.assert_frame_equal(nc,sn.groupby(level=0).sum())
assert p.orders.sum()==173726 and p.loc['Night','orders']==29343
assert (p.gross-p.refunds).sum()==951210244100
assert (p.revenue-p.rider-p.packaging-p.store_cost).equals(p.cm)
assert (p.sum()==bo.sum()).all()
db=duckdb.connect()
db.execute(re.split(r'-- Q1\n',Path('stage2/answers.sql').read_text())[0])
results=db.execute('select city,hour_band,qty,cm,adjustment from economics').fetchall()
assert len(results)==len(dn)
for city,period,q,cm,adj in results:
    z=dn.loc[(city,period)]
    assert q==z.orders and cm*10000==int(z.cm) and adj*10000==int(z.refund_effect)
for name,table in [('city_band',x),('city_period',dn),('period',p),('band',bo),('store_nights',sn),('store_summary',sn.groupby(level=[0,1]).sum())]:
    export=table.drop(columns='orders')/10000
    export.insert(0,'orders',table.orders)
    for k in ['gross','revenue','before_store','store_cost','cm','adjusted_cm']:
        export[k+'_per_order']=export[k]/table.orders.where(table.orders>0)
    export.to_csv(out/(name+'.csv'),float_format='%.6f',encoding='utf-8-sig')
def threshold(row,adj=False):
    v=int(row.before_store-(row.refund_effect if adj else 0))
    need=int(row.store_cost)*int(row.orders)
    assert v>0
    n=(need+v-1)//v
    assert (n-1)*v<need<=n*v
    return n
breaks=[]
for city,z in list(nc.iterrows())+[('Pooled',p.loc['Night'])]:
    subs=sn if city=='Pooled' else sn.loc[city]
    target=threshold(z)
    breaks.append([city,len(subs),int((subs.cm>=0).sum()),z.orders,z.orders/len(subs),target,target/len(subs),target-z.orders,100*(target/z.orders-1),threshold(z,True)])
b=pd.DataFrame(breaks,columns='city store_nights nonnegative_store_nights orders avg_per_store_night target target_per_store_night extra growth_pct adjusted_target'.split()).set_index('city')
b.to_csv(out/'break_even.csv',float_format='%.6f')
print(b.to_string())
print('Per order',p.div(p.orders,axis=0).T/10000)
print('Totals',p.T/10000)
print('City',nc[['orders','cm']].to_string())
print('Store CM',sn.groupby(level=[0,1]).cm.sum()/10000)
print('combined loss share',nc.loc[['Gurugram','Hyderabad']].cm.sum()/nc.cm.sum()*100)
print('variable share',100*p.loc['Night','before_store']/p.loc['Night','store_cost'])
print('band totals',bo[['orders','cm']])
print('PASS: exact Stage 2 reconciliation, store coverage, break-even minimality')
# Generate the standalone report from unrounded calculations.
def fmt(value):return f'{value:,.2f}'.replace('-','−')
def row(*values):return '| '+' | '.join(map(str,values))+' |'
def header(*columns):return [row(*columns),row('---',*['---:']*(len(columns)-1))]
N=p.loc['Night']
share=nc.loc[['Gurugram','Hyderabad']].cm.sum()/N.cm
v=p.div(p.orders,axis=0)/10000
lines=['# Zippto Night Owl | Unit economics','',
'28 September–22 November 2026 · IST · Delivered, non-test orders · INR','',
f'**Night contribution was −₹{fmt(-N.cm/10000)}.** The {N.orders:,} night deliveries generated ₹{fmt(N.before_store/10000)} after rider and packaging costs. That covered {100*N.before_store/N.store_cost:.2f}% of the ₹{fmt(N.store_cost/10000)} cost of keeping stores open.','',
f'Gurugram and Hyderabad accounted for {100*share:.2f}% of the loss. Hyderabad lost the most per order. Gurugram lost the most in total. Bengaluru was closest to break-even.','',
'## How an order contributes','',
'The cost sheet applies 22% to GMV after discount. Add the actual fee collected, then deduct the hourly rider charge, ₹7 packaging and allocated night store cost. Costs are displayed as positive deductions. The alternative subtracts 22% of refunds from contribution. All calculations use unrounded inputs.','',
*header('Item','Night per order','Day per order','Night total','Day total')]
for key,label in [('gross','GMV'),('discounts','Discount'),('goods','22% of discounted GMV'),('fees','Delivery fee'),('revenue','Net revenue'),('rider','Rider'),('packaging','Packaging'),('before_store','Before store cost'),('store_cost','Night store cost'),('cm','**Contribution**'),('refunds','Refunded GMV, for reference'),('adjusted_cm','Refund-adjusted contribution')]:
    lines.append(row(label,*[fmt(t.loc[k,key]/scale_) for t,scale_ in [(v,1),(p,10000)] for k in ['Night','Day']]))
diff=v.loc['Day']-v.loc['Night']
lines+=['',f'Night contribution trails day by ₹{fmt(diff.cm)} per order. The differences are ₹{fmt(diff.revenue)} less revenue, ₹{fmt(-diff.rider)} higher rider costs and ₹{fmt(-diff.store_cost)} for night stores. Packaging is identical.','',
'## Per-order results by time and city','',
'Bands include the starting hour and exclude the ending hour. The 04–06 band has no delivered orders. A dash means the average is undefined. Store costs are summed once per store-night and divided by the corresponding order count.','']
for title,table in [('All cities by hour',bo),('City by day and night',dn),('City by hour',x)]:
    lines+=['### '+title,'',*header('Scope','Orders','GMV','Discount','Goods margin','Fee','Revenue','Rider','Pack','Store','CM')]
    for k,z in table.iterrows():
        label=' · '.join(k) if isinstance(k,tuple) else k
        lines.append(row(label,f'{z.orders:,}',*[fmt(z[key]/10000/z.orders) if z.orders else '—' for key in 'gross discounts goods fees revenue rider packaging store_cost cm'.split()]))
    lines+=['']
lines+=['## Break-even volume over 56 nights','',
'Each city operated four stores over 224 store-nights at ₹2,300 per store-night. Divide total fixed cost by average contribution before store cost and round up to the next whole order. This scenario assumes unchanged basket, discounts, fee mix, rider rates and store capacity. It does not predict demand.','',
*header('City','Night CM total','Actual','Target','Extra','Growth','Actual/store-night','Target/store-night','Adjusted target')]
for k,z in b.iterrows():
    base=N if k=='Pooled' else nc.loc[k]
    lines.append(row(k,fmt(base.cm/10000),f'{z.orders:,.0f}',f'{z.target:,.0f}',f'{z.extra:,.0f}',f'{z.growth_pct:.2f}%',fmt(z.avg_per_store_night),fmt(z.target_per_store_night),f'{z.adjusted_target:,.0f}'))
st=sn.groupby(level=[0,1]).sum()
assert (st.cm>0).sum()==1 and (st.adjusted_cm<0).all()
win=st.loc[st.cm.idxmax()]
lines+=['',f'The pooled target uses the current overall order mix. Requiring every city to break even independently gives {b.drop("Pooled").target.sum():,} orders because the city mix changes and each target rounds up. Adjusted targets use the refund sensitivity formula.','',
f'Only {int((sn.cm>=0).sum())} of {len(sn)} store-nights covered costs. Across the full period, {st.cm.idxmax()[1]} was the only positive store at ₹{fmt(win.cm/10000)}. It falls to −₹{fmt(-win.adjusted_cm/10000)} under the refund adjustment.','',
'## Decision and checks','',
'Prioritize a limited Bengaluru test. Before reducing coverage in Gurugram or Hyderabad, verify whether the store cost is avoidable and how orders would shift. The supplied costs support a contribution analysis. They do not establish total company profit or the cash saved by closing stores.','',
'The full calendar includes zero-order nights by construction. All eight city and day/night totals matched the Stage 2 DuckDB results exactly, including the refund sensitivity. The night calendar and delivery data also matched store by store and date by date.','',
'Source files include orders_clean.csv, store_nights.csv and stores.csv. Only cost_sheet.json and cost_rider_by_hour.csv supply cost assumptions.']
(out/'Zippto_M2.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
