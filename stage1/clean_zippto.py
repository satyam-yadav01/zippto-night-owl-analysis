"""Zippto v1.1. Run python clean_zippto.py /path/to/raw /path/to/output
Requires Python 3.10+ and pandas 2.2.3. Run with assertions enabled.
"""
import sys,json
from pathlib import Path
import pandas as pd
if not __debug__: raise RuntimeError('Enable assertions')
src,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
assert src.resolve()!=out.resolve()
def read(name):
    return pd.read_csv(src/(name+'.csv'),keep_default_na=False)
def save(df,name):
    df.to_csv(out/(name+'.csv'),index=False,float_format='%.2f')
o=read('orders')
c,s,r,a,h=map(read,['customers','stores','riders','experiment_assignment','cost_rider_by_hour'])
cost=json.loads((src/'cost_sheet.json').read_text())
start,launch,end=map(pd.Timestamp,['2026-08-03','2026-09-28','2026-11-23'])
for table in [c,s,r,a,h]:
    assert table.iloc[:,0].is_unique and not table.eq('').any().any()
assert set(h.hour)==set(range(24)) and set(a.customer_id)==set(c.customer_id)
assert a.assigned_at.eq(str(launch.date())).all()
assert o.is_test.dtype==bool and s.night_enabled.dtype==bool
assert set(o.status)=={'DELIVERED','REFUNDED','CANCELLED'}
assert o.delivered_minutes.eq('').equals(o.status.ne('DELIVERED'))
raw=len(o)
exact=o.duplicated().sum()
extra=o.order_id.duplicated().sum()
print('raw',raw,'exact',exact,'extra',extra,'tests',o.is_test.sum())
print(o[o.order_id.duplicated()].groupby(['status','is_test']).size())
print('discount above GMV',o[o.discount>o.gmv.clip(lower=0)].groupby(['status','is_test']).size())
print('blank code with discount',((o.promo_code=='')&(o.discount>0)).sum())
for field in ['gmv','discount','delivery_fee']:
    cents=o[field]*100
    assert (cents-cents.round()).abs().max()<1e-6
    o[field]=cents.round().astype('int64')
assert o.gmv.lt(0).equals(o.status.eq('REFUNDED'))
z=o.created_at.str.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ')
local=o.created_at.str.fullmatch(r'\d\d-\d\d-\d{4} \d\d:\d\d')
assert z.equals(o.source_system.eq('legacy_pos')) and local.equals(o.source_system.eq('app')) and (z|local).all()
t=pd.to_datetime(o.created_at.where(local),format='%d-%m-%Y %H:%M')
t.loc[z]=pd.to_datetime(o.created_at[z],format='%Y-%m-%dT%H:%M:%SZ',utc=True).dt.tz_convert('Asia/Kolkata').dt.tz_localize(None)
assert t.notna().all()
o['created_at_ist']=t
city=o.store_id.map(s.set_index('store_id').city)
assert city.notna().all() and city.equals(o.rider_id.map(r.set_index('rider_id').city))
assert o.is_test.equals(~o.customer_id.isin(c.customer_id))
assert city[~o.is_test].equals(o.customer_id[~o.is_test].map(c.set_index('customer_id').city))
assert city.groupby(o.city).nunique().max()==1
save(pd.DataFrame({'raw_city':o.city,'city':city}).value_counts().reset_index(name='raw_rows'),'city_mapping')
print('UTC',z.sum(),'city changes',o.city.ne(city).sum())
o.city=city
rep=o[o.order_id.duplicated(False)].drop(columns=['created_at','source_system']).copy()
rep.created_at_ist=rep.created_at_ist.dt.floor('min')
assert not rep.drop_duplicates().order_id.duplicated().any()
# Prefer the seconds-bearing record when present. Stable ties retain input order.
o=o.sort_values('source_system',ascending=False,kind='stable').drop_duplicates('order_id').copy()
print('after dedup',len(o),'tests',o.is_test.sum())
o=o[~o.is_test].copy()
print('after test',len(o),o.status.value_counts())
f=o[o.status.eq('REFUNDED')].copy()
d=o[o.status.eq('DELIVERED')].copy()
assert raw==extra+900+len(o) and len(d)==316981
assert f.order_id.str.endswith('-R').all()
f['original_order_id']=f.order_id.str.removesuffix('-R')
assert f.original_order_id.is_unique
orig=d.set_index('order_id')
for key in ['customer_id','store_id','rider_id','city']:
    assert f.original_order_id.map(orig[key]).eq(f[key]).all()
f['purchase_ist']=f.original_order_id.map(orig.created_at_ist)
f['refund_amount']=-f.gmv
assert f.refund_amount.le(f.original_order_id.map(orig.gmv)).all()
print('refund processing before purchase',f.created_at_ist.lt(f.purchase_ist).sum())
print('refund band, launch, late',f.created_at_ist.dt.hour.lt(4).ne(f.purchase_ist.dt.hour.lt(4)).sum(),f.created_at_ist.ge(launch).ne(f.purchase_ist.ge(launch)).sum(),f.created_at_ist.ge(end).sum())
d['refund_amount']=d.order_id.map(f.set_index('original_order_id').refund_amount).fillna(0).astype('int64')
d['net_gmv']=d.gmv-d.refund_amount
assert d.refund_amount.sum()==-f.gmv.sum() and d.net_gmv.sum()==d.gmv.sum()+f.gmv.sum()
print('paise gross refund net',d[['gmv','refund_amount','net_gmv']].sum().to_dict())
assert d.discount.le(d.gmv).all()
d.delivered_minutes=pd.to_numeric(d.delivered_minutes).astype(int)
d['on_time']=d.delivered_minutes.le(d.promised_minutes)
d=d.drop(columns=['created_at','status','is_test'])
users=c.merge(a,validate='1:1',on='customer_id')
d=d.merge(a[['customer_id','experiment_group']],on='customer_id',validate='m:1',how='left')
assert d.experiment_group.notna().all() and d.order_id.is_unique
dt=d.created_at_ist
assert dt.ge(pd.to_datetime(d.customer_id.map(c.set_index('customer_id').signup_date))).all()
d['order_date']=dt.dt.normalize()
d['week']=((d.order_date-start).dt.days//7)+1
d['hour']=dt.dt.hour
d['since_launch']=dt.ge(launch)
d['hour_band']=d.hour.lt(4).map({True:'Night',False:'Day'})
d['rider_cost']=d.hour.map(h.set_index('hour').rider_cost_per_order)
d['packaging_cost']=cost['packaging_cost_per_order']
assert d.rider_cost.notna().all() and set(d.week)==set(range(1,17))
n=d[d.hour_band.eq('Night')]
stores=s[s.night_enabled][['store_id','city']]
assert n.since_launch.all() and n.store_id.isin(stores.store_id).all()
cal=stores.merge(pd.DataFrame({'order_date':pd.date_range(launch,end,inclusive='left')}),how='cross')
keys=['store_id','order_date']
cal=cal.merge(n.groupby(keys).size().reset_index(name='night_orders'),on=keys,how='left',validate='1:1')
cal.night_orders=cal.night_orders.fillna(0).astype(int)
cal['store_cost']=cost['night_store_cost_per_store_per_night_inr']
assert cal.night_orders.sum()==len(n)
print('calendar, empty, INR',len(cal),cal.night_orders.eq(0).sum(),cal.store_cost.sum())
print('zero post and zero night',len(users)-d[d.since_launch].customer_id.nunique(),len(users)-n.customer_id.nunique())
for col in ['gmv','discount','delivery_fee','refund_amount','net_gmv']:
    d[col]=d[col]/100
f['refund_amount']=f.refund_amount/100
save(d.sort_values('order_id'),'orders_clean')
save(f[['order_id','original_order_id','customer_id','store_id','city','purchase_ist','created_at_ist','refund_amount']].rename(columns={'order_id':'refund_id','created_at_ist':'refund_ist'}),'refunds')
save(users,'assigned_users')
save(cal,'store_nights')
print('PASS')
