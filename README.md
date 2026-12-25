# ref

**The group chat can’t decide. Ref can.**

ref is an agentic website that helps a group pick a fair plan. Friends enter a budget, diet, cravings and free times. ref picks the venue where the worst-off person gives up the least, and shows who compromises and why other venues lost.

**Live site:** https://archiep867-sys.github.io/ref/

> Prototype: all venues, prices and set menus are made up, and exchange rates are approximate. ref does not make bookings.

## Features

- 2 to 8 friends with editable names
- Currency and demo venues change by country
- Multiple diets, cravings and time slots across 14 days
- Approval step before anything is sent
- A set-menu round when someone is over budget
- Every option ranked, with reasons

## How it works

1. Names and budgets stay in the browser. The agent request holds only the country, party size, times, diets and cravings.
2. Rules in the browser remove venues that fail diet or time limits.
3. Each person gets a compromise score from 0 to 100: percent over budget, plus 30 if no craving matches. The lowest worst score wins.
4. The `referee` agent can consult venue desks on a second origin, use the `explainer` agent, and propose the `run_fair_scoring` website action.

The rules pick the winner, not the language model. The ranking works without a model key. The agent chat needs your own key.

## Try it

1. Press **Send to ref**, then **Approve and load venues**.
2. To use the agent, add your model key under **Ask the referee > AI model settings**, then press **Send**.

## Project layout

| Path | Contents |
| --- | --- |
| `docs/` | The website, referee network and browser runtime (GitHub Pages) |
| `venues-site/` | Venue desk networks and data |
| `places-worker/` | Cloudflare Worker that serves `venues-site/` |
| `page.html` | Screens and scoring rules |
| `make.py`, `build.sh` | Agent definitions and build |

Built with [nsDeploy](https://github.com/cognizant-ai-lab/nsdeploy) for the Open Agentic Web Challenge.
