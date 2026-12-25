# ref

**The group chat can’t decide. Ref can.**

ref is an agentic website that finds a fair plan for a group. Friends enter a budget, diet, cravings and free times. Venues that break a diet or time limit are removed, and ref picks the one where the worst-off person gives up the least. Then it shows who compromises, by how much, and why the other venues lost.

Built for the [Open Agentic Web Challenge](https://cognizant-agenticweb.devpost.com/).

> Prototype: the venues, prices and exchange rates are sample data. ref does not make bookings.

## Features

- 2 to 8 friends with editable names
- Currency and sample venues change by country (Qatar uses Al Wakrah)
- Multiple diets, cravings and time slots across 14 days
- Approval step before any venue data is loaded
- Ranked verdict with every option and the reason it lost

## How it works

1. Approve sends only anonymous needs to the `referee` agent.
2. The referee contacts a venue desk on a second origin (Cloudflare) and asks for set menus.
3. A second agent, `explainer`, sums up the findings.
4. The `run_fair_scoring` website action returns the verdict computed by rules in the browser.

The rules also run without a model key. Demo venues are made up.

## Run it locally

You need Git, Python 3.12+ and a recent Node.js. Commands are for macOS or Linux (use WSL on Windows). Start in the folder that contains your copy of this repo, named `ref`.

```bash
git clone https://github.com/cognizant-ai-lab/nsdeploy
cd nsdeploy
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
(cd runtime-build && npm ci && npm run build)
cd ../ref
PYTHONPATH=../nsdeploy python make.py
python serve.py
```

Open <http://127.0.0.1:8121>.

## Try it

1. Press **Send to ref**. Sample friends are already filled in.
2. Press **Approve and load venues** and read the verdict.
3. To use the agent, open **AI model settings** in the panel below the results, add your own API key, then paste the anonymous request.

The ranking works without a key. The agent chat needs one.

## Live site

<https://archiep867-sys.github.io/ref/>

GitHub Pages serves the `docs/` folder (Settings > Pages > Deploy from a branch > `main` > `/docs`). To rebuild it:

```bash
SITE_URL=https://archiep867-sys.github.io/ref VENUES_URL=https://archiep867-sys.github.io/ref/venues PYTHONPATH=../nsdeploy python make.py
rm -rf docs && mv dist/referee docs && mv dist/venues docs/venues && touch docs/.nojekyll
```

## Project files

| File | Purpose |
| --- | --- |
| `page.html` | The screens and scoring code |
| `make.py` | Writes the agent files and builds both sites |
| `agents/` | Generated agent definitions (HOCON) |
| `serve.py` | Local preview server |
| `docs/` | The built site |
