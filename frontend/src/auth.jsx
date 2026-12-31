import React,{useState} from 'react'
import {Sprout} from 'lucide-react'
import {hash} from './services'
import {Field,PLACE} from './ui'
export default function Auth({page,users,setUsers,login}){const [f,setF]=useState({}),[msg,setMsg]=useState(''),[show,setShow]=useState(false),[keep,setKeep]=useState(false)
 const bind=k=>({value:f[k],onChange:v=>setF(o=>({...o,[k]:v}))}),pw={type:show?'text':'password',required:true,minLength:6}
 const mobile={required:true,pattern:'[6-9][0-9]{9}',title:'10-digit mobile number'}
 async function submit(e){e.preventDefault();setMsg('')
  if(page==='login'){const u=users.find(u=>u.mobile===f.id||(u.email&&u.email===f.id))
   if(!u||u.hash!==await hash(u.id+f.password))return setMsg('Wrong mobile/email or password.')
   return login(u.id,keep)}
  if(f.password!==f.confirm)return setMsg('Passwords do not match.')
  if(page==='forgot'){const u=users.find(u=>u.mobile===f.mobile&&u.village===f.village&&u.name===f.name)
   if(!u)return setMsg('Details do not match any account.')
   const h=await hash(u.id+f.password);setUsers(users.map(x=>x===u?{...u,hash:h}:x));return location.hash='login'}
  if(users.some(u=>u.mobile===f.mobile||(f.email&&u.email===f.email)))return setMsg('This mobile or email is already registered. Please log in.')
  const id=crypto.randomUUID(),{password,confirm,...info}=f
  setUsers([...users,{...info,id,hash:await hash(id+password),farm:{},history:[]}]);login(id,false)}
 if(page==='home')return <div className="landing"><nav><span className="logo"><Sprout/>AgriBridge</span><a href="#login">Log in</a></nav><section><h1>Connecting Farmers with Smarter Decisions.</h1><p>Plan what to grow and understand where mandi prices are heading.</p><a className="btn" href="#register">Create farmer account</a></section></div>
 const title={register:'Create farmer account',forgot:'Reset password',login:'Welcome back'}[page]
 return <div className="wizard"><a href="#home">Home</a><h2>{title}</h2><p className="note">Demo authentication: accounts stay in this browser and are not secure. Do not use a real password.</p>
  <form className="card" onSubmit={submit} key={page}>
   {page==='login'?<Field label="Mobile number or email" required {...bind('id')}/>:<><Field label="Full name" required {...bind('name')}/><Field label="Mobile number" {...mobile} {...bind('mobile')}/></>}
   {page==='register'&&<><Field label="Email (optional)" type="email" {...bind('email')}/>{Object.entries(PLACE).map(([k,l])=><Field key={k} label={l} required {...bind(k)}/>)}</>}
   {page==='forgot'&&<Field label="Village" required {...bind('village')}/>}
   <Field label={page==='forgot'?'New password':'Password'} {...pw} {...bind('password')}/>
   {page!=='login'&&<Field label="Confirm password" {...pw} {...bind('confirm')}/>}
   <label className="row"><input type="checkbox" checked={show} onChange={()=>setShow(!show)}/>Show password</label>
   {page==='login'&&<label className="row"><input type="checkbox" checked={keep} onChange={()=>setKeep(!keep)}/>Remember me</label>}
   <p role="alert">{msg}</p><button className="btn">{page==='login'?'Login':title}</button>
  </form><p>{page==='login'?<><a href="#register">Create account</a> · <a href="#forgot">Forgot password?</a></>:<a href="#login">Back to login</a>}</p></div>}
