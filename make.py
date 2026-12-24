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
for n, price, ds, food, a, z in venues:
    s = slug(n)
    f = agent(s, f"{n} venue desk (sample data).", f"You are the desk of {n}, a fictional sample venue. Facts: USD {price} per head; diets: {', '.join(diets[i] for i in ds)}; food: {', '.join(food)}; open {a}:00 to {z}:00. Answer only from these facts. Never claim a booking.", [])
    build(f, R/"dist/venues"/s, f"{VEN}/{s}")
urls = [f"{VEN}/{slug(v[0])}/{slug(v[0])}" for v in venues]
ref = agent("referee", "Fair referee for group plans.", "You receive only anonymous group needs. Ask each venue network whether it meets the diets and times. Reject venues that fail either. Explain plainly why each was kept or rejected. Never ask for names or budgets, and never invent facts.", urls)
build(ref, R/"dist/referee", SITE)
(R/"dist/venues/venues.json").write_text(raw)

def swap(old, new):
    global page
    assert old in page, old
    page = page.replace(old, new)
swap(re.search(r"const V=\[.*?\]\];", page, re.S).group(0), f'let V=[];const VENUES="{VEN}";')
swap('return score()', 'return load()')
swap('<section id="approve"></section>', '<section id="approve"></section><section id="agentbox" hidden><h2>Cross-check with the referee agent</h2><div class="box"><p>Add your model key in AI model settings, then paste the anonymous request.</p><button id="copy">Copy anonymous request</button><div id="agent-widget" style="margin-top:12px"></div></div></section>')
swap('The venue network is simulated in this page.', 'Venue data loads from a second website.')
swap('<script>', '<script>\nlet booted=false,msg="";\nasync function load(){msg="Which venues fit this group? "+document.querySelector("#approve pre").textContent;try{const r=await fetch(VENUES+"/venues.json");if(!r.ok)throw 0;V=await r.json()}catch{$("result").innerHTML=`<div class="box">Couldn’t load the venues site. Try approving again.</div>`;return}score();$("agentbox").hidden=false;$("copy").onclick=()=>navigator.clipboard.writeText(msg);if(!booted){booted=true;const {boot}=await import("./runtime/index.js");await boot("#agent-widget",{originUrl:new URL(".",location.href).href,sandboxWorkerUrl:"runtime/sandbox-worker.js"})}}')
(R/"dist/referee/index.html").write_text(page)
