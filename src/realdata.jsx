import React,{useState} from 'react'
const parse=t=>t.replace(/^\uFEFF/,'').trim().split(/\r?\n/).map(l=>l.split(/,(?=(?:[^"]*"[^"]*")*[^"]*$)/).map(v=>v.replace(/^"|"$/g,'').trim()))
// matches "Min_Price", "Min_x0020_Price", "Min Price (Rs./Quintal)"
const clean=h=>h.toLowerCase().replace(/_x0020_/g,'').replace(/\(.*?\)/g,'').replace(/[^a-z]/g,'')
const iso=d=>{let m=d.match(/^(\d{1,2})[\/-](\d{1,2})[\/-](\d{4})$/);if(m)return `${m[3]}-${m[2].padStart(2,'0')}-${m[1].padStart(2,'0')}`;return /^\d{4}-\d{2}-\d{2}/.test(d)?d.slice(0,10):''}
export default function RealData({db,setDb}){const [msg,setMsg]=useState('')
 const load=async e=>{const file=e.target.files[0];e.target.value='';if(!file)return
  const [head,...lines]=parse(await file.text()),h=head.map(clean)
  const col=(...n)=>h.findIndex(x=>n.includes(x))
  const at={crop:col('commodity'),market:col('market','marketname'),state:col('state'),district:col('district','districtname'),date:col('arrivaldate','pricedate','reporteddate'),min_price:col('minprice'),max_price:col('maxprice'),modal_price:col('modalprice')}
  const lack=Object.keys(at).filter(k=>at[k]<0)
  if(lack.length)return setMsg('Not imported. Missing columns: '+lack.join(', '))
  const seen=new Set(),rows=[]
  lines.forEach(l=>{const r=Object.fromEntries(Object.entries(at).map(([k,i])=>[k,l[i]||'']));r.date=iso(r.date);r.unit='INR/quintal'
   const id=Object.values(r).join('|');if(r.crop&&r.market&&r.date&&+r.modal_price>0&&!seen.has(id)){seen.add(id);rows.push(r)}})
  if(!rows.length)return setMsg('No valid records found in this file.')
  setDb({...db,prices:rows,source:file.name})
  setMsg(`Imported ${rows.length} records, skipped ${lines.length-rows.length}.`)}
 return <div className="card"><h3>Import official Agmarknet prices</h3><p>Choose a CSV downloaded from data.gov.in or Agmarknet. It replaces the demo prices.</p><input type="file" accept=".csv" onChange={load}/><p>{msg}</p></div>}
