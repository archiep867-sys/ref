import json, os, re, shutil, subprocess, sys, pathlib
R = pathlib.Path(__file__).resolve().parent
SITE = os.environ.get("SITE_URL", "http://127.0.0.1:8121").rstrip("/")
VEN = os.environ.get("VENUES_URL", "http://127.0.0.1:8122").rstrip("/")
page = (R/"page.html").read_text()
raw = re.search(r"const V=(\[.*?\]\]);", page, re.S).group(1)
venues = json.loads(raw)
diets = ["vegetarian","vegan","halal","gluten-free","nut-free"]
slug = lambda n: re.sub(r"[^a-z]+", "_", n.lower()).strip("_")
shutil.rmtree(R/"dist", ignore_errors=True); shutil.rmtree(R/"agents", ignore_errors=True)
(R/"agents").mkdir()
def agent(name, desc, text, tools):
    f = R/"agents"/f"{name}.hocon"
    f.write_text(json.dumps({"metadata":{"description":desc},"tools":[{"name":name,"instructions":text,"function":{"description":desc},"tools":tools}]}, indent=2))
    return f
def build(f, out, url, *extra):
    subprocess.run([sys.executable,"-m","nsdeploy",str(f),"--static-bundle","--out",str(out),"--site-url",url,*extra], check=True)
T = [(14,[0,1,2],["Pizza","Dessert"],11,23),(18,[0,2,4],["Biryani","Dessert"],12,23),(22,[0,1,2,4],["Ramen","Sushi"],17,23),(19,[0,2,3],["Burgers","Coffee"],10,22),(16,[0,1,2,3],["Tacos"],12,23)]
NAMES = {
"Qatar (QAR)": ("Al Wakrah, Qatar", ["Dhow Corner Pizza","Pearl Diver Biryani","Lantern Sushi Wakrah","Souq Breeze Café","Corniche Taco Cart"]),
"UAE (AED)": ("Dubai, UAE", ["Creekside Slice","Spice Abra","Neon Falcon Ramen","Dune Stack Café","Marina Taco Club"]),
"Saudi Arabia (SAR)": ("Riyadh, Saudi Arabia", ["Najd Oven","Qasr Biryani House","Oasis Ramen Bar","Desert Bloom Café","Sands Taqueria"]),
"India (₹)": ("Mumbai, India", ["Monsoon Pizza Co","Dum Darbar","Tokyo Tiffin","Cutting Chai Stack","Bandra Taco Stop"]),
"Pakistan (PKR)": ("Karachi, Pakistan", ["Clifton Crust","Degh Junction","Harbour Ramen","Burns Road Burger Café","Sea View Tacos"]),
"UK (£)": ("London, UK", ["Brick Lane Slice","Saffron Arches","Camden Noodle Yard","Kettle and Bun","Southbank Tacos"]),
"Europe (€)": ("Lisbon, Europe", ["Forno Azul","Rua das Especiarias","Koi da Baixa","Miradouro Café","Taco do Rio"])}
data = {"USA ($)": venues}
places = {"USA ($)": "New York, USA"}
for k, (place, ns) in NAMES.items():
    data[k] = [[n, *t] for n, t in zip(ns, T)]; places[k] = place
data = {k: [v[:6] + [round(v[1]*0.75)] for v in vs] for k, vs in data.items()}
urls = []
for k, vs in data.items():
    s = "desk_" + slug(k)
    facts = " ".join(f"{n}: USD {p} per head; diets: {', '.join(diets[i] for i in ds)}; food: {', '.join(food)}; open {a}:00 to {z}:00." for n,p,ds,food,a,z,sm in vs) + " Set menus per head in USD, offered when a group asks: " + ", ".join(f"{v[0]} {v[6]}" for v in vs) + "."
    f = agent(s, f"Sample venue desk for {places[k]}.", f"You are the desk for fictional sample venues in {places[k]}. {facts} Answer only from these facts. Never claim a booking.", [])
    build(f, R/"dist/venues"/s, f"{VEN}/{s}")
    urls.append(f"{VEN}/{s}/{s}")
ref = agent("referee", "Fair referee for group plans.", "You receive only anonymous group needs, including a country. First ask that country's venue desk which venues meet the diets and times. Then negotiate once: ask the desk for its set menu prices. Then call explainer with the facts. Offer the website action run_fair_scoring so the user can confirm the fair ranking. Never ask for names or budgets, never invent facts, and never claim a booking.", ["explainer"] + urls)
d = json.loads(ref.read_text()); d["tools"].append({"name":"explainer","instructions":"Explain in under 80 plain words which venues pass, what set menus were offered and what the group should confirm with the venue. Use only the facts you are given.","function":{"description":"Explains the referee's findings.","parameters":{"type":"object","properties":{"facts":{"type":"string"}},"required":["facts"]}},"tools":[]}); ref.write_text(json.dumps(d, indent=2))
build(ref, R/"dist/referee", SITE)
(R/"dist/venues/venues.json").write_text(json.dumps(data, ensure_ascii=False))

def swap(old, new):
    global page
    assert old in page, old
    page = page.replace(old, new)
swap(re.search(r"const V=\[.*?\]\];", page, re.S).group(0), f'let V=[];const VENUES="{VEN}",PLACES={json.dumps(places, ensure_ascii=False)};')
swap('return score()', 'return load()')
swap('([n,price,ds,food,a,z])=>{', '([n,price,ds,food,a,z,sm])=>{const pay=sm&&P.some(p=>price>p.budget)?sm:price;const worst=c=>Math.max(...P.map(p=>Math.min(100,Math.round(Math.max(0,c-p.budget)/Math.max(p.budget,1)*100)+(p.crave.size&&!food.some(f=>p.crave.has(f))?30:0))));')
swap('const over=Math.max(0,price-p.budget)', 'const over=Math.max(0,pay-p.budget)')
swap('return{n,price,food', 'return{n,price:pay,list:price,before:worst(price),food')
swap('<p>${money(v.price)} a head, ', '<p>${money(v.price)} a head${v.price<v.list?" on the set menu (listed "+money(v.list)+")":""}, ')
swap('${w?card(w,0):', '${w&&w.price<w.list?`<div class="box"><strong>Negotiation round:</strong> ${w.n} offered a set menu. The worst compromise went from ${w.before} to ${w.max}.</div>`:""}${w?card(w,0):')
swap('$("result").scrollIntoView', 'window.verdict=w?{winner:w.n,time:label(w.times[0]),pricePerHeadUSD:w.price,setMenu:w.price<w.list,worstCompromise:w.max}:{winner:null};$("result").scrollIntoView')
swap('$("result").innerHTML=`<h2>', '$("result").innerHTML=`<p>Sample venues in ${PLACES[cur]}</p><h2>')
swap('<section id="approve"></section>', '<section id="approve"></section><section id="agentbox"><h2>Ask the referee</h2><div class="box"><p>The anonymous request goes to the referee when you approve. First time: add your model key in AI model settings, then press Send.</p><button id="copy">Copy anonymous request</button><div id="agent-widget" style="margin-top:12px"></div></div></section>')
swap('The venue network is simulated in this page.', 'Venue data loads from a second website.')
swap('<script>', '<script>\nlet booted=false,msg="";\nfunction start(){return booted||(booted=(async()=>{const {boot}=await import("./runtime/index.js");const app=await boot("#agent-widget",{originUrl:new URL(".",location.href).href,sandboxWorkerUrl:"runtime/sandbox-worker.js"});app.actions.register({name:"run_fair_scoring",description:"Run the fair scoring rules on this page and return the anonymous verdict.",inputSchema:{type:"object",properties:{}},effect:"read",execute:async()=>window.verdict||{winner:null,note:"No verdict yet. Press Send to ref and Approve first."}});for(const [id,mark] of [["#ns-input","input"],["#ns-send","send"]])document.querySelector(id)?.setAttribute("data-agent-check",mark)})())}\nwindow.addEventListener("load",start);\nasync function load(){msg="Which venues fit this group? "+"country: "+cur+"\\n"+document.querySelector("#approve pre").textContent;try{const r=await fetch(VENUES+"/venues.json");if(!r.ok)throw 0;V=(await r.json())[cur]}catch{$("result").innerHTML=`<div class="box">Couldn’t load the venues site. Try approving again.</div>`;return}score();$("agentbox").hidden=false;$("copy").onclick=()=>navigator.clipboard.writeText(msg);await start();const i=document.querySelector("#ns-input"),go=document.querySelector("#ns-send");if(i&&go){i.value=msg.replaceAll(String.fromCharCode(10),"; ");i.dispatchEvent(new Event("input",{bubbles:true}));if(!go.disabled)go.click()}}')
swap('async function load(){msg=', 'async function load(){liveSearch({place:PLACES[cur],people:P,times:common(),currency:C[cur][0],rate:C[cur][1],money,label});msg=')
swap('</body>', '<script>window.liveSearch=()=>{}</script></body>')
(R/"dist/referee/live.js").write_text((R/"live.js").read_text())
(R/"dist/referee/index.html").write_text(page)
