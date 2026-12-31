// DEMO DATA: generated for illustration, not real market observations
export const CROPS={Tomato:1800,Onion:2200,Paddy:2300,Maize:2100,Ragi:3400,Groundnut:6200,Cotton:7000,Potato:1900}
export const MARKETS=[['Tumakuru','Karnataka','Tumakuru'],['Kolar','Karnataka','Kolar'],['Lasalgaon','Maharashtra','Nashik'],['Pune','Maharashtra','Pune'],['Coimbatore','Tamil Nadu','Coimbatore'],['Indore','Madhya Pradesh','Indore']]
export const season=m=>m>=6&&m<=10?'Kharif':m>=4&&m<=5?'Zaid':'Rabi'
const prices=[],arrivals=[],production=[],seasonal=[],regions=[]
Object.entries(CROPS).forEach(([crop,base],c)=>{
 MARKETS.forEach(([market,state,district],k)=>{
  for(let m=1;m<=12;m++){
   const p=Math.round(base*(1+.18*Math.sin((m+c)/1.9)+(k-3)*.025)),date=`2025-${String(m).padStart(2,'0')}-15`
   prices.push({crop,market,state,district,date,min_price:Math.round(p*.88),max_price:Math.round(p*1.12),modal_price:p,unit:'INR/quintal'})
   arrivals.push({crop,market,date,quantity:Math.round(300-150*Math.sin((m+c)/1.9)+k*20),unit:'tonnes'})
  }
  for(const year of [2023,2024]){const area=800+c*90+k*130+(year-2023)*60,y=+(1.5+(c%4)*.8+k*.1).toFixed(1)
   production.push({crop,state,district,year,area_ha:area,production_t:Math.round(area*y),yield_t_ha:y})}
 })
 for(let m=1;m<=12;m++)seasonal.push({crop,season:season(m),month:m,average_price:Math.round(base*(1+.18*Math.sin((m+c)/1.9))),trend:Math.cos((m+c)/1.9)>0?'Rising':'Falling'})
})
MARKETS.forEach(([,state,district],i)=>regions.push({state,district,soil_type:['Red soil','Red soil','Black soil','Black soil','Red soil','Black soil'][i],irrigation:['Borewell','Drip irrigation','Canal','Canal','Borewell','Rainfed'][i],suitable_crops:['Ragi; Groundnut','Tomato; Potato','Onion; Cotton','Onion; Maize','Maize; Groundnut','Potato; Cotton'][i],growing_season:'Kharif'}))
export const SEED={prices,arrivals,production,seasonal,regions}
