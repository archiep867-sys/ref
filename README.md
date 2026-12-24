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

1. Each friend fills in the form.
2. ref shows the anonymous request: party size, shared times, diets and cravings. Names and budgets are not included.
3. After you approve, venue data loads from a separate set of agent sites.
4. Scoring code in the browser removes venues that fail diet or time limits.
5. Each person gets a compromise score from 0 to 100: the percentage over budget, plus 30 if no craving matches, capped at 100. The lowest worst score wins, and the lowest total breaks ties.
6. Optionally, you can ask the `referee` agent to cross-check the venues through their agent networks.

The code picks the winner, not the language model.

| Site | Contents |
| --- | --- |
| `docs/` | The screens, the referee agent network and the browser runtime |
| `docs/venues` | Country-wise sample venue agent networks and `venues.json` |

The agents are built with [nsDeploy](https://github.com/cognizant-ai-lab/nsdeploy) and run in the browser.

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
