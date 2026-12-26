"""Run from project root with upload/ and stage1/data/ present."""
import duckdb,math,re,csv
from pathlib import Path
from check import verify
here=Path(__file__).resolve().parent
db=duckdb.connect()
def query(sql): return db.execute(sql).fetchall()
setup,*sql=re.split(r'-- Q\d+\n',(here/'answers.sql').read_text())
query(setup)
res=[query(s) for s in sql]
expected,cities,worst=verify(Path('upload'))
actual=[float(x) for result in res for row in result for x in row if not isinstance(x,str)]
assert len(sql)==12 and len(expected)==len(actual)
for i,(v,w) in enumerate(zip(actual,expected)):
    assert math.isclose(v,w,rel_tol=0,abs_tol=1e-6),(i,v,w)
assert [x[0] for x in res[1]]==cities and res[6][0][0]==worst
sens="""SELECT hour_band,sum(qty),sum(cm)/sum(qty),sum(cm-adjustment)/sum(qty)
FROM economics GROUP BY hour_band ORDER BY hour_band DESC"""
citysql="""SELECT city,cm/qty AS baseline,(cm-adjustment)/qty AS adjusted
FROM economics WHERE hour_band='Night' AND qty>0 ORDER BY baseline"""
arms=query("SELECT * FROM arms ORDER BY experiment_group DESC")
bands=query(sens)
bycity=query(citysql)
total,net=query('SELECT count(*),sum(net_gmv) FROM post')[0]
buyers,repeat=query('SELECT count(*),count(*) FILTER(WHERE k>=2) FROM (SELECT customer_id,count(*) k FROM night GROUP BY customer_id)')[0]
assert total==sum(row[1] for row in bands) and net==sum(row[1] for row in res[1])
assert sum(row[2] for row in arms)==bands[0][1] and sum(row[1] for row in arms)==42000
assert min(bycity,key=lambda x:x[2])[0]==worst
assert all(x[1]<0 and x[2]<0 for x in bycity)
titles=['Clean deliveries, 16 weeks','Net GMV by city, ranked','Night share','Gross AOV','On-time rate','Contribution per order','Lowest night contribution per order','Night repeat rate','Refunded GMV / gross GMV','Extra raw event rows','Raw UTC rows','Night orders per assigned user and lift']
def money(x): return ('−' if x<0 else '')+f'₹{abs(x):,.2f}'
def answer(i,rows):
    if i in [1,10,11]:return f'{rows[0][0]:,}'
    if i in [3,8]:return f'{rows[0][0]:.2f}%'
    if i==12:
        f,c,lift=rows[0]
        return f'Free {f:.6f} · Control {c:.6f} · Lift +{lift:.4f}%'
    return '<br>'.join(k+' '+(money(v) if i in [2,4,6,7] else f'{v:.2f}%') for k,v in rows)
lines=['# Zippto Night Owl | M3 answer table','',f'**Night deliveries lost {money(-bands[0][2])} each on average.** All four cities had negative night contribution. The free-delivery group placed {res[11][0][2]:.4f}% more night orders per assigned user. Statistical testing and margin effects by group belong to Stage 4.','',
'Q1, Q10 and Q11 cover the full file. Other answers cover purchases from 28 September through 22 November 2026 IST. Night is midnight inclusive to 04:00 exclusive. Run the shared view definitions below before the queries.','',
'| # | Metric | Answer | DuckDB query |','|---|---|---|---|']
with (here/'answers.csv').open('w',encoding='utf-8-sig',newline='') as out:
    writer=csv.writer(out)
    writer.writerow(['Question','Metric','Answer','DuckDB SQL'])
    for i,(title,rows,s) in enumerate(zip(titles,res,sql),1):
        a=answer(i,rows)
        writer.writerow([i,title,a.replace('<br>',' / '),s.strip()])
        lines.append(f'| {i} | {title} | {a} | `{s.strip()}` |')
lines+=['','## Reconciliation','',f'- {bands[0][1]:,} night + {bands[1][1]:,} day = {total:,} post-launch orders. The four city totals sum to {money(net)} net GMV.',
f'- {repeat:,} of {buyers:,} night buyers ordered at least twice. This conditional rate alone cannot establish habit formation.',
f'- Free delivery had {arms[0][2]:,} orders across {arms[0][1]:,} assignments. Control had {arms[1][2]:,} across {arms[1][1]:,}. Lift uses the unrounded ratio. Zero-order assignments are included.',
'- Q10 counts extra full event IDs before filtering. This includes repeated refund records. Original deliveries and their suffixed refund IDs stay separate.',
'- Independent pandas reconstruction from the original inputs matched all 12 results, including city rank and the lowest-margin city.','',
'## Refund sensitivity for Q6 and Q7','',
'The cost sheet applies 22% to gross GMV less discount, then adds delivery fees. Deduct rider and packaging costs plus the full calendar cost at night. The alternative subtracts refunded GMV from the goods base before applying 22%. Q2 and Q9 assign refunds to the purchase timestamp in both cases.','',
'| Scope | Cost sheet per order | Refund-adjusted per order |','|---|---:|---:|']
for k,v,w in [(b[0],b[2],b[3]) for b in bands]+[(city+' night',v,w) for city,v,w in bycity]:
    lines.append(f'| {k} | {money(v)} | {money(w)} |')
lines+=['',f'{worst} remains lowest under both formulas.','','## Shared DuckDB setup','','```sql',setup.strip(),'```','','## Sensitivity queries','','```sql',sens+';',citysql+';','```']
(here/'Zippto_M3.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('All 12 verified',arms,bands,bycity)
