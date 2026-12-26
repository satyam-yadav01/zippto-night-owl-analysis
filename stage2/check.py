"""Independent raw-file reconstruction using pandas, without the Stage 1 exports."""
import pandas as pd,json
def verify(src):
    read=lambda name: pd.read_csv(src/(name+'.csv'))
    o=read('orders')
    raw=len(o)-o.order_id.nunique(),o.created_at.str.endswith('Z').sum()
    o=o.drop_duplicates('order_id')
    f=o[o.status=='REFUNDED'].copy()
    f.index=f.order_id.str[:-2]
    d=o[(~o.is_test)&(o.status=='DELIVERED')].copy()
    total=len(d)
    def time(df):
        return pd.to_datetime(df.created_at.str.slice(0,16).where(df.source_system=='app',None),format='%d-%m-%Y %H:%M').fillna(pd.to_datetime(df.created_at.where(df.source_system!='app'),utc=True).dt.tz_localize(None)+pd.Timedelta(minutes=330))
    d['t']=time(d)
    d=d[d.t>='2026-09-28'].copy()
    d['night']=d.t.dt.hour<4
    s=read('stores')
    d.city=d.store_id.map(s.set_index('store_id').city)
    c=json.loads((src/'cost_sheet.json').read_text())
    rate=c['gross_margin_on_goods']
    fixed=s[s.night_enabled].groupby('city').size()*56*c['night_store_cost_per_store_per_night_inr']
    d['net']=d.gmv+d.order_id.map(f.gmv).fillna(0)
    d['ok']=d.delivered_minutes<=d.promised_minutes
    d['cm']=rate*(d.gmv-d.discount)+d.delivery_fee-c['packaging_cost_per_order']-d.t.dt.hour.map(read('cost_rider_by_hour').set_index('hour').rider_cost_per_order)
    n=d[d.night]
    freq=n.customer_id.value_counts()
    a=read('experiment_assignment')
    a['orders']=a.customer_id.map(freq).fillna(0)
    m=a.groupby('experiment_group').orders.mean()
    city=d.groupby('city').net.sum().sort_values(ascending=False)
    q=[total,*city,100*d.night.mean()]
    bands=[n,d[~d.night]]
    q.extend(x.gmv.mean() for x in bands)
    q.extend(100*x.ok.mean() for x in bands)
    q.extend([(n.cm.sum()-fixed.sum())/len(n),bands[1].cm.mean()])
    cm=(n.groupby('city').cm.sum()-fixed)/n.city.value_counts()
    q.extend([cm.min(),100*freq.ge(2).mean()])
    q.extend(100*(1-x.net.sum()/x.gmv.sum()) for x in bands)
    q.extend([*raw,m.free_delivery,m.control,100*(m.free_delivery/m.control-1)])
    return q,list(city.index),cm.idxmin()
