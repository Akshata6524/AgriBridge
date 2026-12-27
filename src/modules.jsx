import React,{useState} from 'react'
import {ResponsiveContainer,ComposedChart,BarChart,Bar,Line,XAxis,YAxis,Tooltip,Legend} from 'recharts'
import {Field,Grid,FARM,PLACE} from './ui'
import {Recommend} from './CropRecommend'
import {forecast,priceRows,monthly} from './services'
const record=(user,update,type,title,rows)=>update({history:[{id:Date.now(),type,title,date:new Date().toLocaleDateString('en-IN'),rows},...user.history]})
const Plot=({title,data,x,lines,bar})=><div className="card"><h3>{title}</h3>{data.length?<ResponsiveContainer height={240}>{bar?<BarChart data={data}><XAxis dataKey={x}/><YAxis/><Tooltip/><Bar dataKey="value" fill="#1e4d36"/></BarChart>:<ComposedChart data={data}><XAxis dataKey={x} fontSize={11}/><YAxis/><Tooltip/><Legend/>{lines.map(([k,c,d])=><Line key={k} dataKey={k} stroke={c} strokeDasharray={d} strokeWidth={2} connectNulls/>)}</ComposedChart>}</ResponsiveContainer>:<p>No data for this selection.</p>}</div>
export function Dashboard({user}){const f=user.farm
 return <><h2>Namaskara, {user.name}</h2><div className="card">{user.village}, {user.district}, {user.state} Â· {f.land?f.land+' acres':'Land not added'} Â· Previous crops: {f.previous||'not added'}</div>
  <div className="grid">{[['recommend','Get Crop Recommendations'],['predict','Predict Market Prices'],['profile','View My Farm'],['history','View Previous Analyses']].map(([h,t])=><a className="card action" key={h} href={'#'+h}>{t} â†’</a>)}</div>
  <h3>Recent activity</h3>{user.history.length?user.history.slice(0,4).map(h=><div className="card" key={h.id}>{h.type}: {h.title} <small>{h.date}</small></div>):<p>No analyses saved yet.</p>}</>}
export function Profile({user,update}){const [f,setF]=useState({...user,...user.farm}),[msg,setMsg]=useState('')
 const keys=[...Object.keys(PLACE),...Object.keys(FARM)],done=Math.round(keys.filter(k=>f[k]).length/keys.length*100)
 const bind=k=>({value:f[k],onChange:v=>{setF({...f,[k]:v});setMsg('')}})
 const submit=e=>{e.preventDefault();const pick=o=>Object.fromEntries(Object.keys(o).map(k=>[k,f[k]||'']));update({...pick(PLACE),farm:pick(FARM)});setMsg('Saved.')}
 return <><h2>My farm and profile</h2><p>{user.name} Â· {user.mobile} Â· Profile {done}% complete</p><progress max="100" value={done}/><form className="card grid" onSubmit={submit}>{Object.entries(PLACE).map(([k,l])=><Field key={k} label={l} required {...bind(k)}/>)}{Object.entries(FARM).map(([k,[l,o,p]])=><Field key={k} label={l} options={o} {...p} {...bind(k)}/>)}<button className="btn">Save changes</button><p>{msg}</p></form></>}
const STEPS=[['Location',['state','district','village']],['Farm details',['land','soil','irrigation','water']],['Cultivation',['season','previous','preferred']],['Preferences',['budget','priority']]]
const ALL={...Object.fromEntries(Object.entries(PLACE).map(([k,l])=>[k,[l]])),...FARM,preferred:['Preferred crop (optional)'],budget:['Budget in â‚¹ (optional)',null,{type:'number',min:0}],priority:['Priority',['Higher profit','Save water','Balanced']]}
export function Predict({user,update,db}){const [f,setF]=useState({history:'12',horizon:'3'}),[res,setRes]=useState(null),[saved,setSaved]=useState(false),[msg,setMsg]=useState('')
 const uniq=(r,k)=>[...new Set(r.map(x=>x[k]))].sort(),inState=db.prices.filter(r=>!f.state||r.state===f.state),inDist=inState.filter(r=>!f.district||r.district===f.district)
 const bind=(k,reset={})=>({value:f[k],required:true,onChange:v=>{setF({...f,...reset,[k]:v});setRes(null);setMsg('')}})
 const run=e=>{e.preventDefault();const crop=db.prices.filter(r=>r.crop===f.crop),rows=crop.filter(r=>r.state===f.state&&r.district===f.district&&r.market===f.market),out=forecast(rows,+f.history,+f.horizon)
  if(!out)return setMsg('Not enough records: at least 3 months are needed for this crop and mandi.')
  const markets=uniq(crop,'market').map(m=>({name:m,value:monthly(crop.filter(r=>r.market===m),'modal_price').at(-1).value}))
  const arrivals=monthly(db.arrivals.filter(r=>r.crop===f.crop&&r.market===f.market),'quantity')
  setRes({...out,markets,arrivals});setSaved(false)}
 const end=res?.future.at(-1),now=res?.history.at(-1)
 return <><h2>Market price prediction</h2><p>Choose a crop and mandi to see past prices and a trend-based estimate.</p><form className="card grid" onSubmit={run}>
  <Field label="Crop" options={uniq(db.prices,'crop')} {...bind('crop')}/><Field label="State" options={uniq(db.prices,'state')} {...bind('state',{district:'',market:''})}/><Field label="District" options={uniq(inState,'district')} {...bind('district',{market:''})}/><Field label="Mandi" options={uniq(inDist,'market')} {...bind('market')}/><Field label="History (months)" options={['6','12','24']} {...bind('history')}/><Field label="Predict ahead (months)" options={['1','3','6']} {...bind('horizon')}/>
  <button type="button" onClick={()=>setF({...f,state:user.state,district:user.district,market:''})}>Use my location</button><button className="btn">Predict Market Price</button></form><p role="alert">{msg}</p>
  {res&&<><p className="note">Demo straight-line estimate, not a trained model. The range shows past error, not a confidence level.</p><div className="card">Latest observation ({now.month}): â‚¹{now.actual}/quintal<br/>Expected modal price ({end.month}): <b>â‚¹{end.predicted}</b>, range â‚¹{end.low} to â‚¹{end.high}</div>
   <Plot title="Past and predicted price" x="month" data={[...res.history,...res.future]} lines={[['actual','#1e4d36'],['predicted','#d97706','6 4'],['low','#a3a3a3','2 3'],['high','#a3a3a3','2 3']]}/>
   <Plot title="Latest price by mandi" x="name" data={res.markets} bar/><Plot title="Arrivals (demo data), tonnes" x="month" data={res.arrivals} lines={[['value','#65a30d']]}/><Plot title="Seasonal average price" x="name" data={res.seasons} bar/>
   <button className="btn" disabled={saved} onClick={()=>{record(user,update,'Prediction',f.crop+' at '+f.market,res.future);setSaved(true)}}>{saved?'Saved':'Save prediction'}</button></>}</>}
export function History({user,update}){return <><h2>Analysis history</h2>{!user.history.length&&<p>Nothing saved yet. Run a recommendation or prediction first.</p>}{user.history.map(h=><details className="card" key={h.id}><summary>{h.type}: {h.title} ({h.date})</summary><Grid rows={h.rows} cols={Object.keys(h.rows[0])}/><button onClick={()=>update({history:user.history.filter(x=>x.id!==h.id)})}>Delete</button></details>)}</>}
