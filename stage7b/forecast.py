"""Run python stage7b/forecast.py from the project root after stages 1 and 3."""
from pathlib import Path
import pandas as pd
import numpy as np
from math import ceil
out=Path(__file__).parent
s=pd.read_csv('stage1/data/store_nights.csv',parse_dates=['order_date'])
dates=pd.date_range('2026-09-28',periods=56)
daily=s.groupby('order_date').night_orders.sum().reindex(dates)
assert len(s)==896 and s.groupby('order_date').store_id.nunique().eq(16).all() and daily.notna().all()
o=pd.read_csv('stage1/data/orders_clean.csv',usecols=['order_date','hour'],parse_dates=['order_date'])
assert daily.eq(o[o.hour<4].groupby('order_date').size().reindex(dates,fill_value=0)).all()
y=daily.to_numpy().reshape(8,7).sum(1)
assert y.sum()==29343
pd.DataFrame({'week':range(9,17),'orders':y}).to_csv(out/'history.csv',index=False)
def models(t):
    return {'Last week':t[-1],'Two-week mean':t[-2:].mean(),'Four-week mean':t[-4:].mean(),
            'Linear trend':None}
def predict(t,k,h):
    if k=='Linear trend':
        return max(0,np.polyval(np.polyfit(np.arange(len(t)),t,1),len(t)+h-1))
    return models(t)[k]
# Train through W12, W13, W14 and W15. Never update within a forecast path.
rows=[]
for i in range(4,8):
    for k in models(y[:i]):
        for h in range(1,9-i):
            rows.append([k,i+8,h,i+8+h,y[i+h-1],predict(y[:i],k,h)])
b=pd.DataFrame(rows,columns='model through horizon target actual predicted'.split())
b['error']=b.predicted-b.actual
b['abs_error']=b.error.abs()
b.to_csv(out/'backtest.csv',index=False)
m=b.groupby('model').abs_error.mean().to_frame('MAE')
m['RMSE']=b.groupby('model').error.agg(lambda x:np.sqrt((x*x).mean()))
m['one_step_MAE']=b[b.horizon==1].groupby('model').abs_error.mean()
m['four_week_holdout_MAE']=b[b.through==12].groupby('model').abs_error.mean()
m['future_total']=[round(sum(predict(y,k,h) for h in range(1,5))) for k in m.index]
m=m.sort_values('MAE')
m.to_csv(out/'scores.csv')
k=m.index[0]
f=pd.DataFrame({'week':range(17,21),'start':pd.date_range(dates[-1]+pd.Timedelta(days=1),periods=4,freq='7D')})
f['end']=f.start+pd.Timedelta(days=6)
f['orders']=[predict(y,k,h) for h in range(1,5)]
f.to_csv(out/'forecast.csv',index=False)
z=pd.read_csv('stage3/period.csv').set_index('period').loc['Night']
assert z.orders==y.sum() and z.store_cost==s.store_cost.sum()
fixed=s.store_cost.sum()/2
unit=z.before_store/z.orders
target=ceil(fixed/unit)
total=f.orders.sum()
print(y,m.to_string(),f.to_string(),sep='\n')
print('total, threshold, shortfall, CM',total,target,target-total,total*unit-fixed)
print('recent range',y[-4:].min()*4,y[-4:].max()*4)
# Standalone chart. Vertical scale runs from 0 to 5,600 orders.
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 390" font-family="Arial,sans-serif" fill="#152548"><rect width="880" height="390" fill="white"/>',
'<text x="30" y="34" font-size="22" font-weight="bold">Zippto | Night deliveries by week</text>',
'<text x="30" y="60" font-size="14">Actuals through week 16 in navy · Forecast in teal · Same operating schedule</text>']
line=330-fixed/4/unit*.044
svg.append(f'<path d="M30 {line} H850" stroke="#ad3b2c" stroke-dasharray="5 4"/><text x="30" y="{line-8}" fill="#ad3b2c" font-size="14">Break-even ≈ {fixed/4/unit:,.0f} orders/week</text>')
for i,v in enumerate([*y,*f.orders]):
    x=55+i*70
    height=v*.044
    color='#152548' if i<8 else '#007768'
    svg.append(f'<rect x="{x-21}" y="{330-height}" width="42" height="{height}" fill="{color}"/><g text-anchor="middle" font-size="13"><text x="{x}" y="{322-height}">{v:,.0f}</text><text x="{x}" y="353">W{i+9}</text></g>')
(out/'demand.svg').write_text(''.join(svg)+'</svg>',encoding='utf8')
