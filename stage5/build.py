"""Build a self-contained, aggregate-only Streamlit component and offline copy."""
import pandas as pd, numpy as np,json
from pathlib import Path
here=Path(__file__).parent
read=lambda path:pd.read_csv(path+'.csv')
o=read('stage1/data/orders_clean')
s=read('stage1/data/store_nights')
assert len(s)==896 and (s.night_orders>0).all(), 'Review unallocated calendar costs before rebuilding'
o=o.merge(s,on=['store_id','order_date','city'],how='left',validate='m:1')
o['fixed']=np.where(o.hour_band=='Night',o.store_cost/o.night_orders,0)
assert o.fixed.notna().all() and abs(o.fixed.sum()-s.store_cost.sum())<.0001
rate=json.loads(Path('upload/cost_sheet.json').read_text())['gross_margin_on_goods']
o['revenue']=rate*(o.gmv-o.discount)+o.delivery_fee
o['cm']=o.revenue-o.rider_cost-o.packaging_cost-o.fixed
o['slot']=pd.cut(o.hour,[0,4,6,22,24],labels=['N','E','D','L'],right=False).astype(str)
o['arm']=o.experiment_group.map({'free_delivery':'F','control':'C'})
o['period']=o.since_launch.map({True:'post',False:'pre'})
o['w']='w'+o.week.astype(str)
o['orders']=1
cities={k:sorted(v.store_id.tolist()) for k,v in read('upload/stores').groupby('city')}
cols=['orders','gmv','cm','on_time','refund_amount','revenue','rider_cost','packaging_cost','fixed']
# Each scope is independently aggregated, so a returning buyer is counted once.
cube={}
for loc in ['city','store_id',None]:
 for arm in ['arm',None]:
  for slot,df in [('slot',o),('day',o[o.hour>=4]),('all',o)]:
   for per in ['period','w',None]:
    keys=[k for k in [loc,arm,'slot' if slot=='slot' else None,per] if k]
    if not keys: keys=['global_key'];df=df.assign(global_key='India')
    stats=df.groupby(keys)[cols].sum()
    counts=df.groupby(keys+['customer_id']).size()
    stats['buyers']=counts.groupby(level=list(range(len(keys)))).size()
    stats['repeat']=counts.ge(2).groupby(level=list(range(len(keys)))).sum()
    for r in stats.reset_index().to_dict('records'):
        idx='|'.join([r.get(loc,'India'),r.get(arm,'A'),r.get('slot',slot),r.get(per,'full')])
        assert idx not in cube
        cube[idx]=[round(r[k],7) for k in cols+['buyers','repeat']]
u=read('stage1/data/assigned_users')
assigned={k:v.experiment_group.value_counts().to_dict() for k,v in u.groupby('city')}
assigned['India']=u.experiment_group.value_counts().to_dict()
# Reconcile every geographic, arm and date roll-up on additive metrics.
zero=[0]*11
def get(*ks):return np.array(cube.get('|'.join(ks),zero))
for key,x in cube.items():
    loc,arm,slot,per=key.split('|')
    pieces=[]
    if loc=='India':pieces.append([get(k,arm,slot,per) for k in cities])
    if loc in cities:pieces.append([get(k,arm,slot,per) for k in cities[loc]])
    if arm=='A':pieces.append([get(loc,k,slot,per) for k in ['F','C']])
    if per in ['full','pre','post']:pieces.append([get(loc,arm,slot,'w'+str(i)) for i in {'post':range(9,17),'pre':range(1,9),'full':range(1,17)}[per]])
    if slot in ['all','day']:pieces.append([get(loc,arm,k,per) for k in ('NEDL' if slot=='all' else 'EDL')])
    for parts in pieces:assert np.allclose(np.sum(parts,axis=0)[:9],x[:9],rtol=0,atol=.00001),key
    assert 0<=x[10]<=x[9]<=x[0]
for _,r in read('stage3/period').iterrows():
    x=get('India','A','N' if r.period=='Night' else 'day','post')
    assert np.allclose(x[[0,1,2,4,5,6,7,8]],r[['orders','gross','cm','refunds','revenue','rider','packaging','store_cost']].to_numpy(float),rtol=0,atol=1e-5)
for _,r in read('stage4/arms').iterrows():
    x=get('India','F' if r.arm=='free_delivery' else 'C','N','post')
    assert np.allclose(x[[0,1,2,9,10]],[r.orders,r.gmv,r.allocated_cm,r.buyers,r['repeat']],rtol=0,atol=1e-5)
assert get('India','A','N','post')[10]==7687 and get('India','A','all','full')[0]==316981
for _,r in read('stage4/weekly_frequency').iterrows():
    f,c=[get('India',a,'N','w'+str(r.week))[0]/assigned['India'][k] for a,k in [('F','free_delivery'),('C','control')]]
    assert abs(100*(f/c-1)-r.lift_pct)<1e-7
print('Reconciled',len(cube),'nonempty selections')
(here/'metrics.json').write_text(json.dumps([cube,cities,assigned],separators=(',',':')))
