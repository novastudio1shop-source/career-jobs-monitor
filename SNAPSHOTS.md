# Tech hiring snapshots

Open roles pulled straight from company career pages (their applicant-tracking system's public job feed) with this repo's fetchers. Run it yourself: `python content/hiring_snapshot.py`.

Listings, not headcount; "new" = posted in the last 7 days according to each system.

## 2026-12-12: 9,520 open roles at 37 companies, 840 new this week

| Company | System | Open roles | New (7 days) |
|---|---|---:|---:|
| OpenAI | ashby | 905 | 80 |
| Databricks | greenhouse | 802 | 35 |
| Stripe | greenhouse | 734 | 51 |
| Anthropic | greenhouse | 718 | 91 |
| Cloudflare | greenhouse | 553 | 38 |
| MongoDB | greenhouse | 450 | 72 |
| Datadog | greenhouse | 405 | 42 |
| Elastic | greenhouse | 347 | 37 |
| Okta | greenhouse | 345 | 31 |
| Samsara | greenhouse | 314 | 10 |
| Palantir | lever | 309 | 3 |
| Brex | greenhouse | 285 | 39 |
| Roblox | greenhouse | 259 | 20 |
| Coinbase | greenhouse | 243 | 19 |
| GitLab | greenhouse | 229 | 28 |
| Affirm | greenhouse | 222 | 14 |
| Robinhood | greenhouse | 188 | 15 |
| Ramp | ashby | 185 | 12 |
| Reddit | greenhouse | 183 | 27 |
| Airbnb | greenhouse | 179 | 13 |
| Notion | ashby | 172 | 8 |
| Scale AI | greenhouse | 162 | 4 |
| Figma | greenhouse | 147 | 18 |
| Lyft | greenhouse | 147 | 16 |
| Perplexity | ashby | 146 | 10 |
| Pinterest | greenhouse | 131 | 15 |
| Asana | greenhouse | 116 | 19 |
| Instacart | greenhouse | 109 | 18 |
| Twilio | greenhouse | 109 | 18 |
| Dropbox | greenhouse | 91 | 20 |
| Supabase | ashby | 80 | 2 |
| Vercel | greenhouse | 77 | 2 |
| Duolingo | greenhouse | 62 | 6 |
| Replit | ashby | 36 | 2 |
| Linear | ashby | 30 | 1 |
| Discord | greenhouse | 28 | 2 |
| Squarespace | greenhouse | 22 | 2 |

Want this as a daily feed of only the new postings? Use the hosted version with monitor mode: https://apify.com/novastd/career-jobs-monitor

## Week of Dec 12 to Dec 15, 2026: what changed

Same 37 companies, compared job by job (by posting id) between Dec 12 07:28 UTC and Dec 16 04:05 UTC.

**Corrected Dec 17, 2026.** The first version counted every new posting id as a new job (397 new, 76 sales). Some new ids are older jobs that were re-listed, so the count now also requires the job's own posting date to fall inside the window. Re-checked on Dec 17 against the live feeds (content/recheck_window.py, data in content/recheck-20261212-0728_20261216-0405.json): of 397 new ids, 393 were still open; 341 were first posted in the window, 52 carry an older posting date, and 4 had closed (date unknown, not counted).

- **341 new postings** (first posted in the window), **507 posting ids taken down** (filled, paused, expired or re-listed: the feed doesn't say which).
- New postings by type (a title can match more than one): Engineering 127, Sales / account exec 62, AI / ML / research 44, Customer success / support 31, Marketing 15, Product / design 13.
- Most new sales roles: Datadog 8, Brex 7, Cloudflare 7, Anthropic 5, Airbnb 4, GitLab 4, Stripe 4.

| Company | New (posted in window) |
|---|---|
| OpenAI | 29 |
| Anthropic | 24 |
| Stripe | 21 |
| Databricks | 20 |
| Okta | 19 |
| Cloudflare | 17 |
| MongoDB | 16 |
| Robinhood | 16 |
| GitLab | 14 |
| Instacart | 13 |
| Pinterest | 13 |

## New postings, Dec 16 04:05 to Dec 17 13:31 UTC

Same 37 companies (content/daily_new.py; data in content/new-20261216-0405_20261217-1331.json). A job counts as new only if its id is new and its own posting date is inside the window.

- 165 new postings; 63 more new ids were re-listed older jobs and are left out. 225 posting ids taken down.
- New sales roles (account executive, SDR/BDR, business development, account manager): 27. Most: Stripe 6, Cloudflare 3, Datadog 3, Elastic 2, GitLab 2, Okta 2, Ramp 2. (Correction 2026-12-19: one of the 27, Ramp's "Senior Business Systems Analyst, Post-Sales", is not a sales role; with post-sales titles excluded it is 26, Ramp 1. The rule is stricter from Dec 19 on.)
- Most new postings overall: OpenAI 18, Anthropic 15, Elastic 15, Stripe 14, Databricks 13, Cloudflare 12, Airbnb 8, Datadog 8.
- By type (a title can count twice): engineering 52, sales 27, customer success and support 18, AI/ML/research 13, product and design 9, marketing 6.

## New postings, Dec 17 13:31 to Dec 18 10:00 UTC

Same 37 companies (content/daily_new.py; data in content/new-20261217-1331_20261218-1000.json). A job counts as new only if its id is new and its own posting date is inside the window.

- 143 new postings; 45 more newly appearing ids had an older posting date and are left out. 219 posting ids taken down.
- New sales roles: 25. Most: Cloudflare 5, OpenAI 3, Affirm 2, GitLab 2, Samsara 2, Vercel 2.
- Most new postings overall: OpenAI 22, Airbnb 10, Cloudflare 10, Samsara 8, Anthropic 6, Stripe 6, MongoDB 6, Perplexity 6.
- By type (a title can count twice): engineering 28, sales / account exec 25, product / design 11, marketing 10, ai / ml / research 9, customer success / support 8.

## New postings, Dec 18 10:00 to Dec 19 10:00 UTC

Same 37 companies (content/daily_new.py; data in content/new-20261218-1000_20261219-1000.json). A job counts as new only if its id is new and its own posting date is inside the window. Sales titles now exclude "post-sales".

- 151 new postings; 25 more newly appearing ids had an older posting date and are left out. 166 posting ids taken down.
- New sales roles: 13. Most: Elastic 4, Airbnb 2, MongoDB 2, Roblox 2; Databricks, GitLab, Perplexity 1 each.
- Most new postings overall: OpenAI 27, Elastic 14, Anthropic 13, Airbnb 12, Brex 9, GitLab 9, Roblox 9, Stripe 7.
- By type (a title can count twice): engineering 51, customer success / support 21, AI / ML / research 19, sales / account exec 13, product / design 6, marketing 4.

## New postings, Dec 19 10:00 to Dec 20 10:00 UTC (and the week Dec 16-20)

39 companies compared (HubSpot and Canva added to the list; data in content/new-20261219-1000_20261220-1000.json).

- A quiet Saturday: 2 new postings (Anthropic 1, Roblox 1), 0 sales roles; 3 older-dated ids left out; 12 posting ids taken down.
- Week Dec 16 04:05 to Dec 20 10:00 UTC (four windows above, sales titles counted with the stricter rule that excludes post-sales): 461 new postings, 64 sales roles. Most sales roles: Cloudflare 8, Elastic 7, Stripe 6, GitLab 5, OpenAI 4, Datadog 4, MongoDB 4, Databricks 3, Airbnb 3. 136 older-dated ids left out, 622 posting ids taken down.
