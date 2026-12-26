"""Run python verify_exports.py /path/to/raw /path/to/output"""
import csv,sys
from decimal import Decimal
from pathlib import Path
from collections import Counter
src,out=map(Path,sys.argv[1:])
def rows(folder,name):
    with open(folder/(name+'.csv'),newline='',encoding='utf-8-sig') as file:
        yield from csv.DictReader(file)
gross={}
refund={}
for x in rows(src,'orders'):
    if x['is_test']=='TRUE': continue
    if x['status']=='DELIVERED': gross[x['order_id']]=Decimal(x['gmv'])
    if x['status']=='REFUNDED': refund[x['order_id'][:-2]]=-Decimal(x['gmv'])
assert len(gross)==316981 and len(refund)==10005
assert {x['original_order_id']:Decimal(x['refund_amount']) for x in rows(out,'refunds')}==refund
users={x['customer_id']:x['experiment_group'] for x in rows(out,'assigned_users')}
assert len(users)==42000
counts=Counter()
for x in rows(out,'orders_clean'):
    key=x['order_id']
    assert gross.pop(key)==Decimal(x['gmv'])
    assert refund.pop(key,0)==Decimal(x['refund_amount'])
    assert Decimal(x['net_gmv'])==Decimal(x['gmv'])-Decimal(x['refund_amount'])
    assert users[x['customer_id']]==x['experiment_group']
    night=x['created_at_ist'][11:16]<'04:00'
    assert night==(x['hour_band']=='Night')
    if night: counts[x['store_id'],x['order_date']]+=1
assert not gross and not refund
calendar=list(rows(out,'store_nights'))
assert len(calendar)==896 and sum(Decimal(x['store_cost']) for x in calendar)==2060800
for x in calendar: assert counts.pop((x['store_id'],x['order_date']),0)==int(x['night_orders'])
assert not counts
print('PASS: exported IDs, amounts, assignment, night flags, calendar')
