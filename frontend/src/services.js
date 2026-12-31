// Service layer: replace these with Supabase Auth and FastAPI calls later.
import {season} from './data'
export const load=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}}
export const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}}
export async function hash(text){const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(text));return [...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('')}
export const session={get:()=>sessionStorage.getItem('ab-uid')||localStorage.getItem('ab-uid'),
 set:(id,keep)=>(keep?localStorage:sessionStorage).setItem('ab-uid',id),
 clear:()=>{sessionStorage.removeItem('ab-uid');localStorage.removeItem('ab-uid')}}
const avg=a=>a.reduce((s,x)=>s+x,0)/a.length
export const priceRows=(db,crop)=>db.prices.filter(r=>r.crop.toLowerCase().startsWith(crop.toLowerCase()))
export const monthly=(rows,key)=>[...new Set(rows.map(r=>r.date.slice(0,7)))].sort().map(m=>({month:m,value:Math.round(avg(rows.filter(r=>r.date.startsWith(m)).map(r=>+r[key])))}))
// ILLUSTRATIVE crop facts per acre: replace with verified agronomy data
const INFO={Tomato:[['Red','Black','Alluvial'],['Kharif','Rabi','Zaid'],'High',60000,100],Onion:[['Red','Black','Alluvial'],['Kharif','Rabi'],'Medium',50000,70],Paddy:[['Alluvial','Black'],['Kharif','Rabi'],'High',30000,24],Maize:[['Red','Black','Alluvial'],['Kharif','Rabi','Zaid'],'Medium',22000,25],Ragi:[['Red','Laterite','Sandy'],['Kharif','Zaid'],'Low',15000,10],Groundnut:[['Red','Sandy'],['Kharif','Zaid'],'Low',25000,8],Cotton:[['Black'],['Kharif'],'Medium',35000,10],Potato:[['Red','Alluvial','Sandy'],['Rabi','Kharif'],'Medium',65000,80]}
export function recommend(f,db){const acres=+f.land,level={Scarce:'Low',Seasonal:'Medium',Plentiful:'High'}[f.water],n={Low:1,Medium:2,High:3}
 return Object.entries(INFO).map(([crop,[soils,seasons,need,cost,yieldQ]])=>{
  const soilOk=soils.some(s=>f.soil?.startsWith(s)),seasonOk=seasons.includes(f.season),waterOk=n[need]<=n[level]
  const m=monthly(priceRows(db,crop),'modal_price'),price=m.length?Math.round(avg(m.map(x=>x.value))):null
  const totalCost=cost*acres,revenue=price&&Math.round(price*yieldQ*acres),profit=price?revenue-totalCost:null
  const inBudget=!f.budget||totalCost<=+f.budget
  let score=(soilOk?35:5)+(seasonOk?30:0)+(waterOk?20:0)+(inBudget?10:0)+(f.preferred===crop?5:0)
  if(f.previous?.toLowerCase().includes(crop.toLowerCase()))score-=10
  if(f.priority==='Save water'&&need==='Low')score+=10
  if(f.priority==='Higher profit'&&profit>0)score+=Math.min(10,profit/totalCost*10)
  const trend=m.length>3?(m.at(-1).value>m.at(-4).value?'Rising':'Falling'):'Unknown'
  return {crop,score:Math.max(0,Math.min(100,Math.round(score))),soil:soilOk?'Suitable':'Weak match',season:seasonOk?'In season':'Off season',water:need+(waterOk?' (met)':' (short)'),price,trend,cost:totalCost,revenue,profit,budget:inBudget?'Within':'Over'}
 }).sort((a,b)=>b.score-a.score).slice(0,4)}
// Demo forecast: straight-line trend, range from past error. Not a trained model.
export function forecast(rows,history,horizon){const h=monthly(rows,'modal_price').slice(-history);if(h.length<3)return null
 const xm=(h.length-1)/2,ym=avg(h.map(p=>p.value)),slope=h.reduce((s,p,i)=>s+(i-xm)*(p.value-ym),0)/h.reduce((s,_,i)=>s+(i-xm)**2,0)
 const err=Math.sqrt(avg(h.map((p,i)=>(p.value-ym-slope*(i-xm))**2)))
 const last=new Date(h.at(-1).month+'-15')
 const future=Array.from({length:horizon},(_,i)=>{const d=new Date(last);d.setMonth(d.getMonth()+i+1);const v=Math.max(0,Math.round(ym+slope*(h.length+i-xm)));return{month:d.toISOString().slice(0,7),predicted:v,low:Math.max(0,Math.round(v-1.5*err)),high:Math.round(v+1.5*err)}})
 return {history:h.map(p=>({month:p.month,actual:p.value})),future,seasons:['Kharif','Rabi','Zaid'].map(s=>{const g=rows.filter(r=>season(+r.date.slice(5,7))===s);return{name:s,value:g.length?Math.round(avg(g.map(r=>+r.modal_price))):0}})}}
