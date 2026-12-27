(()=>{
const $=el, all=Object.keys(cities), shops=Object.values(cities).flat();
const safe=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const fresh=()=>({loc:'India',band:'N',w:'post',a:'A',metric:0});
let ctx=fresh(),history=[];
const locName=l=>l==='India'?'All cities':l;
const describe=x=>[locName(x.loc),({N:'Night',day:'Day',all:'All hours',E:'04–06',L:'22–24',D:'06–22'})[x.band],({post:'W9–16',pre:'W1–8',full:'W1–16'})[x.w]||x.w.toUpperCase(),({A:'Both groups',C:'Control',F:'Free delivery'})[x.a]].join(' · ');
const lookup=x=>stats(x.loc,x.a,x.band,x.w);
const names=['Orders','Gross GMV','AOV','CM per order','Repeat rate','On time','Total contribution','Net GMV','Refund rate','Customers','Net revenue','Refunds','Store cost/order','Rider cost/order','Contribution before stores/order','Orders per assigned user'];
const formula=['Count of unique delivered, non-test orders','Sum of gross basket values','Gross GMV ÷ orders','(Net revenue − riders − packaging − allocated store costs) ÷ orders','Buyers with 2+ orders ÷ unique buyers in scope','Deliveries within the promised minutes ÷ orders','Net revenue − riders − packaging − store costs','Gross GMV − refunds linked to the original order','Refunded GMV ÷ gross GMV','Distinct purchasing customers','22% × (GMV − discounts) + delivery fees','Refund amounts linked to original orders','Allocated store cost ÷ orders','Hourly rider charges ÷ orders','(Net revenue − rider costs − packaging) ÷ orders','Orders ÷ all assigned users, including zero buyers'];
const denom=x=>{let u=users[x.loc];return !u?NaN:x.a=='C'?u.control:x.a=='F'?u.free_delivery:u.free_delivery+u.control};
function value(x){let d=lookup(x);return [...d.k,d.m,d.g-d.f,d.f*100/d.g,d.u,d.v,d.f,d.s/d.q,d.r/d.q,(d.m+d.s)/d.q,d.q/denom(x)][x.metric]}
const fmt=(v,i)=>!Number.isFinite(v)?'—':[0,9].includes(i)?num(v):[4,5,8].includes(i)?pct(v):i==15?num(v,4):money(v);
const suggest=['Compare cities by margin per order','Show weekly orders','Compare night vs day','Why are nights losing money?'];
const guide={title:'Try a more specific question',body:'I can compare orders, AOV, GMV, contribution, refunds, repeat and on-time rates. Try a city, store ID, week 1–16 or fee group. I cannot look up customers, products or external information.',next:suggest};
function solve(q){
 let t=q.toLowerCase().replace(/bangalore|blr\b/g,'bengaluru').replace(/bombay/g,'mumbai').replace(/gurgaon/g,'gurugram').replace(/\bhyd\b/g,'hyderabad').replace(/[-–]/g,' ');
 if(/^(why|why is that)\??$/.test(t))t='why margin';
 if(/^(what about |and |how about )?(the )?(first|second|last) (four|4) weeks/.test(t))return {...guide,title:'Choose one week or a full study phase.'};
 let x={...ctx},has=r=>r.test(t),locs=[...all,...shops].filter(k=>t.includes(k.toLowerCase()));
 if(locs.length===2 && locs.every(l=>all.includes(l)) && has(/cfo|reconsider|operating|keep open|close|continue|prioriti|expand|strategy|recommend|viable|better bet|why.*perform/) && !has(/what if|%|week\s*\d|daytime|pre launch/)){
   const view={loc:'India',a:'A',band:'N',w:'post',metric:3};
   const pair=locs.map(city=>{
     const d=lookup({...view,loc:city});
     const before=(d.m+d.s)/d.q;
     return {city,orders:d.q,fixed:d.s,unit:d.s/d.q,cm:d.m/d.q,extra:Math.ceil(d.s/before)-d.q};
   }).sort((a,b)=>b.cm-a.cm);
   const [a,b]=pair;
   const describeCity=z=>z.city+' handled '+num(z.orders)+' orders, so store costs averaged '+money(z.unit)+' per order. It needed '+num(z.extra)+' more orders to break even.';
   return {strategy:true,x:view,title:a.city+' is closer to break-even',
      body:'Both cities spent '+money(a.fixed)+' each to keep stores open. '+describeCity(a)+' '+describeCity(b)+' Check avoidable costs and delivery times before reducing coverage.',
      bars:pair.map(z=>[z.city,z.cm]),format:money,
      proof:'Night contribution per order, both groups, weeks 9–16. Divide each city’s fixed costs by its average contribution before store costs, round up and subtract actual volume. Assumes unchanged prices, capacity and basket mix.',
      next:pair.map(z=>'Break even in '+z.city)};
 }

 let w=[...t.matchAll(/\b(?:week|wk|w)\s*(\d+)\b/g)].map(m=>+m[1]);
 if(has(/\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|june|july|august|september|october|november|december)\b|\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|yesterday|weekend|today)\b/))return {...guide,title:'Choose a study week instead of a calendar date.'};
 if(has(/\b(recommend|recommendation|cfo|should we|should zippto|business decision)\b/))return {title:'Keep the ₹25 fee as the default',scope:'CFO memo · All cities · W9–16',body:'Waiving the fee lifted night orders per user by 14.855% but reduced contribution before shared costs by ₹12.48 per assignment. Bengaluru was closest to break-even. Review coverage in Hyderabad and Gurugram before expanding.',proof:'Stage 4 · The experiment randomized fees, not night access. It cannot measure the effect of closing stores.',next:['Did free delivery work?','Break even in Bengaluru']};
 if(has(/password|customer id|address|phone|product|weather|salary|inventor|stock|lifetime|profit percentage|median|basket items|cancel|discount rate|tips|distance|top customers|tomorrow|yesterday|2027/))return guide;
 if(has(/help|what can|examples/))return {...guide,title:'Ask about one measure at a time'};
 if(has(/\b(delhi|pune|kolkata|chennai|noida|jaipur|goa)\b/)||has(/\bs[a-z]{3}\d\d\b/)&&!locs.length)return {...guide,title:'That location is outside this study.'};
 if(has(/minimum order|competitor|tomorrow|reasons for cancellation|gender|age group|customer names|weather|how many riders|profit margin percentage|how many stores|what time|average time|refund count|number of refunds|busiest hour|by hour|top product|profitability ratio|average delivery time|forecast.*(gmv|sales|margin)/))return guide;
 if(has(/forecast|predict|next (four|4) weeks/)){
 if(locs.length||has(/daytime|revenue|gmv|per city|by city/))return {...guide,title:'The forecast covers night orders across all four cities only.',next:['Forecast night orders']};
 return {title:'14,152 night deliveries projected',scope:'All cities · 23 Nov – 20 Dec 2026 · Night',body:'3,538 orders per week would leave a gap of 7,002 against break-even. At unchanged prices, costs and capacity, that implies a contribution loss of ₹3,41,061.37.',bars:[['Last week',14152],['2-week mean',14210],['4-week mean',14280],['Linear trend',13433],['Break-even',21154]],proof:'Stage 7B · Four models tested on eight observed weeks. Repeating W16 had the lowest rolling mean absolute error (45.4 orders). Only one full four-week backtest was possible. These are scenarios, not actuals.',next:['How many orders to break even?','Show weekly orders']}}
 if(has(/night (users|customers|buyers).*(day|morning)|cannibali|daytime spillover/))return {title:'Night buyers placed almost the same number of daytime orders',scope:'Stage 7A · All cities · W9–16',body:'3.439 orders per night buyer versus 3.437 for other assigned users. The difference was not statistically clear (p = 0.960). Customers chose whether to order at night, so this comparison cannot establish causation.',bars:[['Night buyers',3.439],['Others',3.437]],format:v=>num(v,3),proof:'30,842 ÷ 8,968 versus 113,541 ÷ 33,032. Includes users with zero daytime deliveries. Eight-week pre-launch means were 3.454 and 3.399.',next:['Did free delivery work?']};
 if(has(/duplicate|utc|cleaning|cleaned|raw rows|test orders/)&&!has(/since launch|post launch|pre launch/)&&!locs.length&&!w.length&&!has(/day|night/))return {title:'316,981 cleaned deliveries',scope:'Stage 1 · Full 16 weeks',body:'Of 340,249 raw events, 102,224 used UTC. Remove 3,702 extra IDs and 900 remaining test records. Separate 10,005 refunds and exclude 8,661 cancellations.',proof:'Refund IDs end in -R. Deduplicate before removing that suffix for the purchase lookup.',next:['All hours orders all weeks']};
 if(w.some(i=>i<1||i>16)||has(/weeks?\s*\d+\s*(to| )\s*\d+/))return {...guide,title:'Choose one week (1–16), pre-launch or since launch.'};
 if(locs.length)x.loc=locs[0];if(has(/all cities|overall|national|all india/))x.loc='India';
 if(w.length)x.w='w'+w[0];else if(has(/before launch|pre launch/))x.w='pre';else if(has(/all weeks|16 weeks|full study|entire/))x.w='full';else if(has(/after launch|since launch|post launch/))x.w='post';
 const day=has(/\b(day|daytime|days)\b/),night=has(/night/),free=has(/free|waiver|waived/),ctrl=has(/control|paid group/);
 if(day||night||has(/all hours/))x.band=day&&night||has(/all hours/)?'all':day?'day':'N';
 if(free||ctrl||has(/both groups/))x.a=free&&ctrl||has(/both groups/)?'A':ctrl?'C':'F';
 if(has(/\b(what if|suppose|assuming|simulate)\b/)&&!has(/orders|volume|demand/))return {...guide,title:'The scenario tool currently changes order volume only.',next:['What if orders grow by 20%?']};
 if(has(/\b(in|for)\s+[a-z]+(\s+city)?\s*\??$/)&&!locs.length&&!has(/(in|for) (all|the|week|india|control|night|day|both|free|cities|november|each|every|stores|total|store|daytime|orders|revenue|margin|sales|gmv|launch|comparison|delivery|weeks|overall)\b/))return {...guide,title:'Select Bengaluru, Mumbai, Hyderabad or Gurugram.'};
 let match=[[/total.*(cleaned|delivered).*16 weeks/,0],[/share.*night|night.*share|percent.*orders.*night/,16],[/refund.*(rate|%|percent)/,8],[/refund/,11],[/net gmv/,7],[/aov|basket|average order value/,2],[/on time|punctual|sla|late rate/,5],[/repeat|retention/,4],[/before store/,14],[/rider cost/,13],[/store cost/,12],[/margin|loss|profit|contribution|\bcm\b|lose(s)?|losing|lost/,has(/per order|per delivery|each|unit/)?3:6],[/gmv|sales/,1],[/revenue/,10],[/orders? per (assigned )?(user|customer)|frequency/,15],[/buyers|users|customers/,9],[/orders?|deliveries|volume|demand/,0]].find(([r])=>has(r));
 if(match)x.metric=match[1];
 if(x.metric===16){
 let base={...x,band:'all',metric:0},total=lookup(base).q,nights=lookup({...base,band:'N'}).q;
 if(!total)return guide;
 return {x:base,title:pct(100*nights/total)+' of deliveries were at night',body:num(nights)+' of '+num(total)+' orders.',bars:[['Night',nights],['Day',total-nights]],proof:'Night orders divided by all orders for this location, group and period.',next:suggest}
 }
 if(has(/experiment|lift|did free|significan|novelty|habit|conversion|fee waiver|effect of free|waiver work|impact of free/)){
 let e={...x,band:'N',a:'A',metric:15};if(shops.includes(e.loc))return {...guide,title:'Experiment users are assigned by customer, not by store.'};
 let f={...e,a:'F'},c={...e,a:'C'},fv=value(f),cv=value(c);
 if(!cv)return {...guide,title:'The night fee experiment began in week 9.'};
 let full=e.loc=='India'&&e.w=='post',a=lookup(f),b=lookup(c);
 return {x:e,title:num(100*(fv/cv-1),3)+'% lift in night orders per user',body:`Conversion was ${pct(100*a.u/denom(f))} with free delivery and ${pct(100*b.u/denom(c))} in control. Contribution before store costs changed by ${money((a.m+a.s)/denom(f)-(b.m+b.s)/denom(c))} per assigned user. `+(full?'Lift fell from 22.37% to 7.46% between the two four-week periods. A lasting habit is unproven.':'This subgroup comparison is descriptive.'),bars:[['Free delivery',fv],['Control',cv]],format:v=>num(v,4),proof:`Free: ${a.q} orders / ${denom(f)} assignments. Control: ${b.q} / ${denom(c)}. Lift = (free frequency ÷ control frequency − 1) × 100. `+(full?'Stage 4 · Lift 95% CI 10.09% to 19.83%. Conversion p = 0.3773.':'Stage 5 · Includes nonbuyers.'),next:['Week 9 lift','Week 16 lift','Do night buyers order more during the day?']}}
 if(has(/break even|breakeven|what if|increase.*%|grow.*%|suppose|assuming|simulate/)){
 let e={...x,band:'N',a:'A',w:'post',metric:3},d=lookup(e),v=(d.m+d.s)/d.q,target=Math.ceil(d.s/v);
 if(w.length||day||free||ctrl||!d.q)return {...guide,title:'Break-even uses eight weeks of night orders with both groups.'};
 let change=t.match(/(\d+(?:\.\d+)?)\s*%/);
 if(has(/what if|grow.*%|increase.*%|suppose|assuming|simulate/)){
 if(!change||!has(/orders|volume|demand/)||has(/fee|price|cost|discount|margin|double/))return {...guide,title:'I can model an order-volume change at fixed costs.',next:['What if orders grow by 20%?']};
 let factor=1+(has(/fall|drop|decrease|decline|lower|less|down|reduce/)||q.includes('-'+change[1])?-1:1)*Number(change[1])/100;
 if(factor<0||factor>11)return guide;
 let count=Math.round(d.q*factor);
 return {x:e,title:money(count*v-d.s)+' projected contribution',body:'At '+num(count)+' night orders, the change in contribution would be '+money((count-d.q)*v)+'. This assumes spare capacity and unchanged order economics.',bars:[['Current',d.q],['Scenario',count],['Break-even',target]],proof:'Scenario orders × '+money(v)+' before store costs − '+money(d.s)+' fixed cost. Uses unrounded values.',next:['How many orders to break even?']}}
 return {x:e,title:num(target)+' night orders to break even',body:target>d.q?num(target-d.q)+' additional orders needed ('+pct(100*(target/d.q-1))+' growth) at the observed fee and basket mix.':'This selection already covers store costs.',bars:[['Actual',d.q],['Break-even',target]],proof:'Round up '+money(d.s)+' fixed cost ÷ '+money(v)+' per order before store costs. Uses full precision. This is an eight-week scenario.',next:['What if orders grow by 20%?','Break even in Bengaluru']}}


 if(has(/cities|which city|by city|best city|worst city|city wise/))x.loc='India';
 let d=lookup(x),i=x.metric,format=v=>fmt(v,i);
 if(has(/why|explain|cost breakdown/)&&(has(/loss|los|margin|cost|profit|cm/)||[3,6].includes(i))&&d.q){
 x.metric=3;return {x,title:money(d.m/d.q)+' contribution per order',body:'After rider and packaging costs, each delivery contributes '+money((d.m+d.s)/d.q)+'. Store allocation takes '+money(d.s/d.q)+' per order.',bars:[['Net revenue',d.v/d.q],['Rider',-d.r/d.q],['Packaging',-d.p/d.q],['Store cost',-d.s/d.q],['Contribution',d.m/d.q]],format:money,proof:formula[3]+'. Store costs use the entire store-night as denominator. Refunds are excluded from this baseline.',next:['How many orders to break even?','Compare cities by margin per order']}}
 if(has(/refund adjusted|after refunds|including refunds/) && has(/margin|contribution|cm|profit|loss/) && d.q){
 let v=d.m-.22*d.f;return {x,title:money(v/d.q)+' refund-adjusted CM per order',body:'Total adjusted contribution: '+money(v)+'. Cost-sheet baseline: '+money(d.m/d.q)+' per order.',bars:[['Baseline',d.m/d.q],['Adjusted',v/d.q]],format:money,proof:'Sensitivity check: subtract 22% of refunded GMV from baseline contribution, then divide by deliveries.',next:suggest}}
 let rows=[],label=names[i],note='',next=suggest.slice(0,3);
 if(locs.length>1)rows=locs.map(l=>[l,value({...x,loc:l})]);
 else if(day&&night)rows=[['Night',value({...x,band:'N'})],['Day',value({...x,band:'day'})]];
 else if(ctrl&&free)rows=[['Free delivery',value({...x,a:'F'})],['Control',value({...x,a:'C'})]];
 else if(has(/weekly|trend|by week|each week|which week/)||w.length>1){
 if(w.length<2&&x.w.startsWith('w'))x.w=+x.w.slice(1)<=8?'pre':'post';let range=w.length>1?w:weeks.filter(j=>x.w=='full'||(x.w=='pre'?j<=8:j>=9));
 if(w.length>1)x.w='full';
 else if(x.w.startsWith('w'))x.w='post';
 rows=range.map(j=>['W'+j,value({...x,w:'w'+j})]);
 }else if(has(/cities|city|store ranking|stores|which store|best store|worst store/)&&!has(/before store/)){
 let list=has(/stores|which store|best store|worst store|store ranking/)?cities[x.loc]||shops:all;
 rows=list.map(l=>[l,value({...x,loc:l})]).filter(([l,v])=>lookup({...x,loc:l}).q>0);
 rows.sort((a,b)=>(has(/loss|loses|losing|lowest|worst|least|lost/)?-1:1)*(b[1]-a[1]));
 if(i==6&&has(/loss|lost|loses|losing/)&&rows.length){
 let worst=rows.map(([l])=>[l,value({...x,loc:l,metric:3})]).sort((a,b)=>a[1]-b[1])[0];
 note='Lowest contribution per order: '+worst[0]+' at '+money(worst[1])+'.'}
 }
 if(rows.length&&has(/which week/))rows.sort((a,b)=>(has(/lowest|worst|least|fewest/)?1:-1)*(a[1]-b[1]));
 if(!match&&!rows.length&&!locs.length&&!w.length&&!day&&!night&&!ctrl&&!free&&!has(/all weeks|since launch|all hours|pre launch/))return guide;
 if(!rows.length&&!d.q)return {title:'No deliveries in this selection',scope:describe(x),body:'Averages and rates are undefined. Night service started in week 9 at enabled stores.',next:['Overall night orders since launch','All hours orders all weeks']};
 if(i==15&&(!denom(x)||rows.some(r=>!isFinite(r[1]))))return {...guide,title:'Orders per assigned user needs a city or all cities.'};
 if(!rows.length){
 rows=wsFor(x.w).map(j=>['W'+j,value({...x,w:'w'+j})]);
 note=num(d.q)+' orders from '+num(d.u)+' distinct buyers. '+(i===4?num(d.b)+' bought at least twice. ':i===5?num(d.t)+' deliveries were on time. ':i===8?'Refunds total '+money(d.f)+'. ':'')+(rows.length>1?'Weekly breakdown below.':'');
 label+=' · '+format(value(x))
 }else if(rows.length){
 if(has(/trend|weekly|each week|by week/)&&!has(/which week/))label+=' by week';
 else if(rows.length===2&&rows.every(r=>Number.isFinite(r[1]))){
 label+=' · '+rows[0][0]+' vs '+rows[1][0];
 let diff=rows[0][1]-rows[1][1];
 note=rows[0][0]+' minus '+rows[1][0]+': '+([4,5,8].includes(i)?num(diff,2)+' percentage points':format(diff))+'.';
 }else label+=' · '+rows[0][0]+' '+format(rows[0][1]);
 }
 return {x,title:label,body:note,bars:rows,format,proof:formula[i]+'. Stage 5 · Delivered non-test orders in IST. Bars show magnitude. Red values are negative. A dash means no denominator.',next}
}
function wsFor(w){return weeks.filter(j=>w=='full'||w=='pre'&&j<=8||w=='post'&&j>=9||w=='w'+j)}
function buttons(parent,items){
 for(let q of items){let b=document.createElement('button');b.textContent=q;b.onclick=()=>send(q);parent.append(b)}
}
function scope(){$('scope').textContent=describe(ctx)}
function clear(sync=false){
 history=[];ctx=sync?{loc:store||val('city'),a:val('arm'),band:val('band'),w:val('period'),metric:+val('measure')}:fresh();
 $('chat').replaceChildren($('welcome').content.cloneNode(true));scope();$('recent').replaceChildren();
 ['Which city loses the most?','Did free delivery work?','What if orders grow by 20%?','Forecast the next 4 weeks'].forEach((q,j)=>{
 let b=document.createElement('button');b.innerHTML='<span class="eyebrow">'+['01   /   City ranking','02   /   Experiment','03   /   Scenario lab','04   /   Demand forecast'][j]+'</span>'+q;b.onclick=()=>send(q);$('ideas').append(b)});
}

let busy=false,local=false,pending=null;
const notice=document.querySelector('#owl .note');
const mode=document.createElement('button');
function updateMode(){
 mode.textContent=local?'Local · Enable Gemini':'Gemini · Switch to local';
 notice.textContent=local?'Local only · No external requests':'Gemini receives your question, recent chat and aggregate results. Avoid personal information.';
}
if(window.ollieEnabled){
 document.querySelector('#owl .top').append(mode);
 updateMode();mode.onclick=()=>{if(!busy){local=!local;history=[];clear();updateMode()}};
 window.addEventListener('message',e=>{
  const r=e.data?.ollieReply;
  if(e.source===parent&&pending&&r?.id===pending.id){clearTimeout(pending.timer);pending.resolve(r);pending=null}
 });
}
function call(phase,payload){
 return new Promise(resolve=>{
  let id=crypto.randomUUID();
  pending={resolve,id,timer:setTimeout(()=>{pending=null;resolve({error:'Request timed out'})},65000)};
  parent.postMessage({ollieRequest:{id,phase,payload}},'*');
 })
}
async function send(q){
 if(!q.trim()||busy)return;
 let prev={...ctx},ans=solve(q),explanation='',source='',canonical=q;
 if(window.ollieEnabled&&!local){
  busy=true;let draft=$('prompt');draft.disabled=true;
  document.querySelectorAll('#owl button').forEach(b=>b.disabled=true);
  try{
   let recent=history.slice(-3).map(r=>r.text.slice(0,450));
   let context={question:q,scope:describe(ctx),recent};
   notice.textContent='Ollie is interpreting your question…';
   let plan=ans.strategy?{answer:q}:await call('plan',context);
   if(!plan.answer)throw Error(plan.error);
   canonical=plan.answer;
   const previous=[q,...recent].join(' ');
   const requested=q.match(/\d+(?:\.\d+)?\s*%/);
   if((requested&&!canonical.includes(requested[0].replace(' ','')))||
      (canonical.match(/\d+(?:\.\d+)?/g)||[]).some(v=>!previous.includes(v)&&!context.scope.includes(v)))throw Error('Unverified number');
   if(canonical.toUpperCase()==='HELP')ans=guide;
   else ans=solve(canonical);
   source=ans.strategy?'City comparison · Night margin per order':'Gemini interpreted · '+canonical;
   if(ans.proof){
    notice.textContent='Checking the results and explaining them…';
    let evidence={scope:ans.scope||(ans.x?describe(ans.x):''),title:ans.title,body:ans.body,formula:ans.proof,rows:(ans.bars||[]).map(([k,v])=>[k,(ans.format||(v=>num(v)))(v)])};
    let response=await call('explain',{...context,canonical,evidence});
    if(response.answer)explanation=response.answer;
    else source+=' · Local explanation ('+response.error+')';
   }
  }catch(err){source='Local fallback · '+err.message;ans=solve(q)}
  finally{busy=false;draft.disabled=false;document.querySelectorAll('#owl button').forEach(b=>b.disabled=false);updateMode()}
 }

 if(ans.x)ctx=ans.x;
 scope();$('prompt').value='';
 if(!history.length)$('chat').replaceChildren();
 const a=document.createElement('article'),question=document.createElement('div');question.className='question';question.textContent=q;
 let bars=ans.bars||[],format=ans.format||(v=>num(v)),max=Math.max(1,...bars.map(r=>isFinite(r[1])?Math.abs(r[1]):0));
 let subtitle=ans.scope||(ans.x?describe(ans.x):'Question guide');
 a.innerHTML=`<div class="eyebrow">OLLIE &nbsp; / &nbsp; ${safe(subtitle)}</div><h3>${safe(ans.title)}</h3><p>${safe(ans.body||'')}</p>`+
 (bars.length?'<div class="bars">'+bars.map(([k,v])=>`<div class="line"><span>${safe(k)}</span><div class="rail"><b style="width:${isFinite(v)?100*Math.abs(v)/max:0}%;background:${v<0?'#d45b46':'#6554c8'}"></b></div><strong class="${v<0?'neg':''}">${safe(format(v))}</strong></div>`).join('')+'</div>':'')+
 (ans.proof?'<details><summary>How this was calculated</summary><p>'+safe(ans.proof)+'</p></details>':'')+'<div class="actions"></div>';
 if(source){let tag=document.createElement('div');tag.className='dim';tag.textContent=source;a.prepend(tag)}
 if(explanation){let line=document.createElement('p');line.style.cssText='padding:12px;background:#f0edff;border-radius:10px;color:#30285a';line.textContent=explanation;a.querySelector('h3').after(line)}
 let actions=a.querySelector('.actions');
 if(ans.x){
 let b=document.createElement('button');b.textContent='View filters on dashboard';b.onclick=()=>{let x=ans.x;store=shops.includes(x.loc)?x.loc:'';$('city').value=store?all.find(c=>cities[c].includes(store)):x.loc;$('band').value=x.band;$('arm').value=x.a;$('period').value=x.w;$('measure').value=x.metric<6?x.metric:0;draw();toggle(false)};actions.append(b)}
 let copy=document.createElement('button');copy.textContent='Copy answer';copy.onclick=async()=>{try{await navigator.clipboard.writeText([subtitle,ans.title,explanation,ans.body,...bars.map(([k,v])=>k+' '+format(v)),ans.proof].join('\n'));copy.textContent='Copied'}catch{copy.textContent='Use Save conversation'}};actions.append(copy);
 buttons(actions,ans.next||suggest);
 $('chat').append(question,a);$('chat').scrollTop=question.offsetTop-$('chat').offsetTop;
 history.push({q,prev,text:[q,canonical,subtitle,ans.title,explanation,ans.body,...bars.map(([l,v])=>l+' '+format(v)),ans.proof].join('\n')});
 $('recent').replaceChildren();for(let r of history.slice(-5).reverse()){let b=document.createElement('button');b.textContent=r.q;b.onclick=()=>{ctx=r.prev;send(r.q)};$('recent').append(b)}
}
function toggle(on){
 $('owl').hidden=!on;document.querySelector('main').hidden=on;$('ask').textContent=on?'Dashboard':'Ask Ollie';$('export').hidden=on;
 if(on&&!history.length)clear(true);window.scrollTo(0,0)
}
$('ask').onclick=()=>toggle($('owl').hidden);
$('askform').onsubmit=e=>{e.preventDefault();send($('prompt').value)};
$('new').onclick=()=>clear();$('sync').onclick=()=>{ctx={loc:store||val('city'),a:val('arm'),band:val('band'),w:val('period'),metric:+val('measure')};scope()};
buttons($('topics'),['Why are nights losing money?','Compare night vs day AOV','Weekly order trend','How many orders to break even?','Do night buyers order more during the day?','What should we do?','Help']);
$('saveChat').onclick=()=>{if(!history.length){$('prompt').focus();return}let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([history.map(r=>r.text).join('\n\n')],{type:'text/plain'}));a.download='Zippto_chat.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)};
})();
