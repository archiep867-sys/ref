// Live Google Places mode. The key stays in this browser and results are never saved.
(()=>{
const $=id=>document.getElementById(id);
const box=document.createElement("div");box.className="box";
box.innerHTML='<label><input type="checkbox" id="live"> Live places (Google Maps)</label><div class="row"><input id="gkey" type="password" placeholder="Paste your Places API key" autocomplete="off" style="flex:1"></div><small>The key is saved only in this browser.</small>';
$("ask").before(box);
try{$("gkey").value=localStorage.getItem("gkey")||""}catch{}
$("gkey").onchange=()=>{try{localStorage.setItem("gkey",$("gkey").value.trim())}catch{}};
const openAt=(p,d,h)=>{const per=p.regularOpeningHours?.periods;if(!per)return null;const t=((4+d)%7)*24+h;
return per.some(x=>{if(!x.close)return true;const a=x.open.day*24+x.open.hour+(x.open.minute||0)/60;let z=x.close.day*24+x.close.hour+(x.close.minute||0)/60;if(z<=a)z+=168;return(t>=a&&t<z)||(t+168>=a&&t+168<z)})};
window.liveSearch=async({place,people,times,currency,rate,money,label})=>{
const out=$("result"),say=m=>out.innerHTML=`<div class="box">${m}</div>`,key=$("gkey").value.trim();
if(!key)return say("Paste your Places API key, then approve again.");
if(!times.length)return say("There’s no time when everyone is free.");
say("Searching Google Maps…");
const cravings=[...new Set(people.flatMap(p=>[...p.crave]))].slice(0,3),found=new Map();
try{for(const c of cravings.length?cravings:["food"]){
const r=await fetch("https://places.googleapis.com/v1/places:searchText",{method:"POST",headers:{"Content-Type":"application/json","X-Goog-Api-Key":key,"X-Goog-FieldMask":"places.id,places.displayName,places.formattedAddress,places.rating,places.priceRange,places.regularOpeningHours,places.servesVegetarianFood,places.googleMapsUri"},body:JSON.stringify({textQuery:`${c} restaurants and cafes in ${place}`,pageSize:8})});
const j=await r.json();if(!r.ok)throw new Error(j.error?.message||r.status);
for(const p of j.places||[]){const v=found.get(p.id)||{...p,food:new Set()};v.food.add(c);found.set(p.id,v)}}}
catch(e){return say("Google search failed: "+esc(String(e.message)))}
const veg=people.some(p=>p.diet.has("Vegetarian")||p.diet.has("Vegan"));
const other=[...new Set(people.flatMap(p=>[...p.diet]))].filter(d=>d!=="Vegetarian");
const list=[...found.values()].filter(p=>!(veg&&p.servesVegetarianFood===false)).map(p=>{
const open=times.filter(([d,h])=>openAt(p,d,h)===true),pr=p.priceRange;
const n=[pr?.startPrice,pr?.endPrice].filter(x=>x&&x.currencyCode===currency).map(x=>+x.units||0);
const price=n.length?n.reduce((a,b)=>a+b)/n.length/rate:null;
const pain=people.map(q=>Math.min(100,(price===null?0:Math.round(Math.max(0,price-q.budget)/Math.max(q.budget,1)*100))+(q.crave.size&&![...q.crave].some(c=>p.food.has(c))?30:0)));
return{p,open,price,max:Math.max(...pain),sum:pain.reduce((a,b)=>a+b,0)}})
.filter(v=>v.open.length).sort((a,b)=>(a.price===null)-(b.price===null)||a.max-b.max||a.sum-b.sum||(b.p.rating||0)-(a.p.rating||0));
if(!list.length)return say("No listed place is confirmed open at your shared times.");
out.innerHTML=`<h2>Ref’s closest match in ${esc(place)}</h2>`+list.map((v,i)=>`<div class="box ${i?"":"win"}"><h3 style="margin:0">${i?"#"+(i+1)+" ":""}${esc(v.p.displayName.text)}</h3><p>${esc(v.p.formattedAddress||"")}</p><p>${v.price===null?"Price not listed":"About "+money(v.price)+" a head"}. Worst compromise: ${v.max}/100${v.price===null?" (budget not checked)":""}.</p><p>Open: ${v.open.map(label).join(", ")}</p>${other.length?`<p><strong>Ask the venue about:</strong> ${other.join(", ").toLowerCase()}. Not verified.</p>`:""}<a style="color:inherit" target="_blank" rel="noopener" href="${esc(v.p.googleMapsUri||"")}">View on Google Maps</a></div>`).join("")+'<p>Data from Google Maps</p>';
out.scrollIntoView({behavior:"smooth"})};
})();
