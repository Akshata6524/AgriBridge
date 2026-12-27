import React,{useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import {Sprout,Home,LayoutDashboard,Leaf,TrendingUp,User,History as Clock,Database,Search,BarChart3,Upload,LogOut} from 'lucide-react'
import {SEED} from './data'
import {DataDash,Explorer,Analytics,Admin} from './pages'
import Auth from './auth'
import {Dashboard,Profile,Predict,History} from './modules'
import {Recommend} from './CropRecommend'
import {load,save,session} from './services'
import './style.css'
const NAV=[['dashboard','Dashboard',LayoutDashboard,Dashboard],['recommend','Crop recommendation',Leaf,Recommend],['predict','Price prediction',TrendingUp,Predict],['profile','My farm & profile',User,Profile],['history','Analysis history',Clock,History],['data','Agri data',Database,DataDash],['prices','Price explorer',Search,Explorer],['analytics','Production & arrivals',BarChart3,Analytics],['admin','Data admin',Upload,Admin]]
function App(){
 const [page,setPage]=useState(location.hash.slice(1)||'home'),[uid,setUid]=useState(session.get()),[users,setUsers]=useState(()=>load('ab-users',[])),[db,setDb]=useState(()=>load('ab-data',SEED))
 useEffect(()=>{const f=()=>setPage(location.hash.slice(1)||'home');addEventListener('hashchange',f);return()=>removeEventListener('hashchange',f)},[])
 useEffect(()=>save('ab-users',users),[users]);useEffect(()=>save('ab-data',db),[db])
 const user=users.find(u=>u.id===uid)
 const login=(id,keep)=>{session.set(id,keep);setUid(id);location.hash='dashboard'}
 const logout=()=>{session.clear();setUid(null);location.hash='login'}
 if(!user||['home','login','register','forgot'].includes(page))return <Auth key={page} page={['home','register','forgot'].includes(page)?page:'login'} users={users} setUsers={setUsers} login={login}/>
 const Page=(NAV.find(n=>n[0]===page)||NAV[0])[3]
 const update=patch=>setUsers(all=>all.map(u=>u.id===user.id?{...u,...patch}:u))
 return <div className="shell"><aside><a className="logo" href="#dashboard"><Sprout/>AgriBridge</a><a href="#home"><Home size={18}/>Home</a>{NAV.map(([id,label,Icon])=><a key={id} href={'#'+id} className={page===id?'on':''}><Icon size={18}/>{label}</a>)}<a href="#login" onClick={e=>{e.preventDefault();logout()}}><LogOut size={18}/>Logout</a></aside>
  <main><div className="top"><span className="demo">{db.source?`Prices: ${db.source} Â· other data: DEMO`:'DEMO DATA'}</span><a href="#profile">{user.name}</a><button onClick={logout}>Logout</button></div><Page key={user.id+page} user={user} update={update} db={db} setDb={setDb}/></main></div>}
createRoot(document.getElementById('root')).render(<App/>)
