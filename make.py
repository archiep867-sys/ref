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
urls = []
for k, vs in data.items():
    s = "desk_" + slug(k)
    facts = " ".join(f"{n}: USD {p} per head; diets: {', '.join(diets[i] for i in ds)}; food: {', '.join(food)}; open {a}:00 to {z}:00." for n,p,ds,food,a,z in vs)
    f = agent(s, f"Sample venue desk for {places[k]}.", f"You are the desk for fictional sample venues in {places[k]}. {facts} Answer only from these facts. Never claim a booking.", [])
    build(f, R/"dist/venues"/s, f"{VEN}/{s}")
    urls.append(f"{VEN}/{s}/{s}")
ref = agent("referee", "Fair referee for group plans.", "You receive only anonymous group needs, including a country. Ask only that country's venue desk. Reject venues that fail the diets or times. Explain plainly why each was kept or rejected. Never ask for names or budgets, and never invent facts.", urls)
build(ref, R/"dist/referee", SITE)
(R/"dist/venues/venues.json").write_text(json.dumps(data, ensure_ascii=False))

def swap(old, new):
    global page
    assert old in page, old
    page = page.replace(old, new)
swap(re.search(r"const V=\[.*?\]\];", page, re.S).group(0), f'let V=[];const VENUES="{VEN}",PLACES={json.dumps(places, ensure_ascii=False)};')
swap('return score()', 'return load()')
swap('$("result").innerHTML=`<h2>', '$("result").innerHTML=`<p>Sample venues in ${PLACES[cur]}</p><h2>')
swap('<section id="approve"></section>', '<section id="approve"></section><section id="agentbox" hidden><h2>Cross-check with the referee agent</h2><div class="box"><p>Add your model key in AI model settings, then paste the anonymous request.</p><button id="copy">Copy anonymous request</button><div id="agent-widget" style="margin-top:12px"></div></div></section>')
swap('The venue network is simulated in this page.', 'Venue data loads from a second website.')
swap('<script>', '<script>\nlet booted=false,msg="";\nasync function load(){msg="Which venues fit this group? "+"country: "+cur+"\\n"+document.querySelector("#approve pre").textContent;try{const r=await fetch(VENUES+"/venues.json");if(!r.ok)throw 0;V=(await r.json())[cur]}catch{$("result").innerHTML=`<div class="box">Couldn’t load the venues site. Try approving again.</div>`;return}score();$("agentbox").hidden=false;$("copy").onclick=()=>navigator.clipboard.writeText(msg);if(!booted){booted=true;const {boot}=await import("./runtime/index.js");await boot("#agent-widget",{originUrl:new URL(".",location.href).href,sandboxWorkerUrl:"runtime/sandbox-worker.js"})}}')
swap('async function load(){msg=', 'async function load(){if($("live").checked)return liveSearch({place:PLACES[cur],people:P,times:common(),currency:C[cur][0],rate:C[cur][1],money,label});msg=')
swap('</body>', '<script src="live.js"></script></body>')
(R/"dist/referee/live.js").write_text((R/"live.js").read_text())
(R/"dist/referee/index.html").write_text(page)
