"""Run python stage7a/daytime.py after Stage 1. Requires pandas and scipy."""
from pathlib import Path
import pandas as pd
from scipy.stats import ttest_ind
out=Path(__file__).resolve().parent
u=pd.read_csv('stage1/data/assigned_users.csv').set_index('customer_id',verify_integrity=True)
d=pd.read_csv('stage1/data/orders_clean.csv')
assert d.customer_id.isin(u.index).all() and d.order_id.is_unique
def count(mask):
    return d.customer_id[mask].value_counts().reindex(u.index,fill_value=0)
u['prior']=count((d.week<=8)&(d.hour>=4))
u['after']=count((d.week>8)&(d.hour>=4))
u['night']=count((d.week>8)&(d.hour<4))
u['change']=u.after-u.prior
u['buyer']=u.night.gt(0)
u['active']=u.after.gt(0)
assert (len(u),u.buyer.sum(),u.after.sum(),u.night.sum(),u.prior.sum())==(42000,8968,144383,29343,143255)
summary=u.groupby('buyer').agg(users=('night','size'),prior=('prior','mean'),after=('after','mean'),change=('change','mean'),day_orders=('after','sum'),day_buyers=('active','sum'))
summary.to_csv(out/'groups.csv')
print(summary.to_string())
rows=[]
def test(name,x,g):
    a,b=x[g],x[~g]
    t=ttest_ind(a,b,equal_var=False)
    lo,hi=t.confidence_interval()
    rows.append([name,len(a),len(b),a.mean(),b.mean(),a.mean()-b.mean(),lo,hi,t.pvalue])
for k in ['prior','after','change']:test(k,u[k],u.buyer)
test('active day buyers only',u.after[u.active],u.buyer[u.active])
for city,v in u.groupby('city'):test(city,v.change,v.buyer)
test('randomized free vs control',u.after,u.experiment_group.eq('free_delivery'))
res=pd.DataFrame(rows,columns='metric n1 n0 mean1 mean0 difference low95 high95 p'.split())
print(res.to_string(index=False))
res.to_csv(out/'comparisons.csv',index=False)
print('post gap %',100*(summary.after[True]/summary.after[False]-1))
import sqlite3
import numpy as np
with sqlite3.connect(':memory:') as db:
    u.reset_index()[['customer_id']].to_sql('assigned_users',db,index=False)
    d[['customer_id','week','hour']].to_sql('orders_clean',db,index=False)
    check=pd.read_sql_query((out/'daytime.sql').read_text(),db)
    np.testing.assert_allclose(check.set_index('buyer').values,summary.values,rtol=0,atol=1e-9)
print('PASS: SQL and pandas agree')
