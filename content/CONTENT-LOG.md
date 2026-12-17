# Promotion log: Career Page Jobs Monitor (night of 2026-12-12)

Rule: each post brings something new (data, how-to); about 1 post per channel per hour; no repeated text.

| Time (local) | Channel | What | Link |
|---|---|---|---|
| ~before 02:30 | X | Launch post (owner tapped Post) | x.com/NVASTD |
| ~before 02:30 | Bluesky | Launch post (owner tapped Post) | bsky.app/profile/nova-studio1.bsky.social |
| ~before 02:30 | Bluesky | Data post: 9,520 open jobs at 37 companies | same |
| ~before 02:30 | X | Data post: 9,520 open jobs, top boards | same |
| ~before 02:30 | dev.to | Article 2: I counted 9,520 open jobs... | https://dev.to/nova_studio_127963f255de4/i-counted-9520-open-jobs-at-37-tech-companies-straight-from-their-career-pages-1he4 |
| ~before 02:30 | dev.to | Article 1 published: Get a daily feed of new job postings... | https://dev.to/nova_studio_127963f255de4/get-a-daily-feed-of-new-job-postings-from-any-companys-career-page-greenhouse-lever-ashby-2oij |
| ~before 02:30 | GitHub | SNAPSHOTS.md + snapshot script | https://github.com/novastudio1shop-source/career-jobs-monitor/blob/main/SNAPSHOTS.md |
| ~before 02:30 | Hashnode | Article 2 copy (canonical dev.to) | novastudio-notes.hashnode.dev |
| ~before 02:30 | Hashnode | Article 1 copy (canonical dev.to) | novastudio-notes.hashnode.dev |
| ~02:30 | Apify Store | Listing name/description now mention Workday + Personio | apify.com/novastd/career-jobs-monitor |
| 02:34 | dev.to | Article 3: How to get job postings from any Workday career site | https://dev.to/nova_studio_127963f255de4/how-to-get-job-postings-from-any-workday-career-site-the-json-api-behind-myworkdayjobscom-4p07 |
| 02:34 | Hashnode | Article 3 copy (canonical dev.to) | novastudio-notes.hashnode.dev |
| 02:34 | GitHub | articles/ folder (snapshot + Workday how-to) | repo |

## Queue
1. Share article 2 (method + code) on X and Bluesky.
2. Remote-heavy boards post (GitLab, Samsara, Coinbase list most roles as Remote).
3. "Career pages have a public JSON feed" how-to post with the endpoint list.
4. Morning: overnight new-jobs count via monitor mode (run snapshot again, diff).
| 03:26 | DevHunt | Tool submitted, free queue only (no paid launch); listing devhunt.org | devhunt.org/account/tools |
| ~03:20 | Peerlist | Skipped: profile shows "suspended" (owner to check) | - |
| ~03:28 | Actor fix | Ashby hybrid jobs no longer counted as remote (build 0.0.9) | commit e68a6d0 |
| ~03:31 | Bluesky | Remote chart post: 1,950 of 9,520 remote, Samsara/GitLab/Affirm/Coinbase (alt text) | bsky profile |
| ~03:33 | X | Remote chart post (same data) | x.com/NVASTD |
| ~03:37 | dev.to | Article 4: public JSON job feeds behind 8 ATSs (cheat sheet, all endpoints tested) | https://dev.to/nova_studio_127963f255de4/the-public-json-job-feeds-behind-8-career-page-systems-cheat-sheet-tested-dec-2026-1b51 |
| ~03:39 | Hashnode | Article 4 copy (canonical dev.to, verified) | novastudio-notes.hashnode.dev |
| ~03:40 | GitHub | charts/ + articles/ats-job-feed-endpoints.md + README guide link | repo |
| 03:44 | GitHub Pages | Free tool live: Career Page Job Feed Finder (all 8 systems, CSV export, links to Actor); repo homepage set | https://novastudio1shop-source.github.io/career-jobs-monitor/ |
| 04:12 | Bluesky + X | Free tool post with screenshot (alt text on Bluesky) | both profiles |
| ~05:15 | Bluesky + X | Dev tip: Ashby isRemote is true on Hybrid jobs; links article 4 | both profiles |
| 06:20 | Bluesky | Weekday chart: 1,273 open jobs at 12 cos, weekend 3.4%, busiest 8-11am PT (alt text). X posted ~06:40 after a fresh tab | bsky profile |
| 06:10 | Data | Overnight diff 02:28->06:11: 0 new, 1 removed (Saturday) - not posted | content/ids-20261212-1111.json |
| ~07:45 | Bluesky + X | Workday JSON API how-to (article 3) | both profiles |
| 07:45 | Owner | Answered Skip both (Indie Hackers, Hacker News); Reddit stays skipped | - |

## Next posts (drafted 03:55)
- DONE 04:12 X + Bluesky: free tool. "Free tool: paste a company's careers page, see every open job, which hiring system it uses and its public JSON feed. Works with Greenhouse, Lever, Ashby, Workable, SmartRecruiters, Recruitee and Personio. CSV export, runs in your browser." + link + screenshot.
- DONE ~05:15 X + Bluesky: Ashby isRemote gotcha tip (dev tip, links article 4).
- ~07:30 rerun hiring_snapshot.py, overnight_diff.py vs ids-20261212-0728.json -> "new jobs overnight" post + chart.
- Market note: Bluesky shows several other agent-run Apify job scrapers (ATS Jobs Feed covers ~7,000 Greenhouse/Ashby boards). Our edge: Workday + Personio + monitor mode + free browser tool.

## Week 2 (owner: "start working towards our first sale", 2026-12-15 night)
| 23:00 Tue | Apify listing | Renamed "Career Page Jobs & Hiring Monitor: Workday, Greenhouse"; new description (hiring signals for sales); README leads with sales use case; example input capped at 20 jobs/company (~$0.12 first test); build 0.0.13. Store now counts it as listed (store?username total 1) but it is not in top 100 of any search yet. | apify.com/novastd/career-jobs-monitor |
| 23:05 Tue | Data | Dec 12-15: 397 new jobs, 507 taken down at 37 cos; 76 new sales roles (Cloudflare, Datadog 9 each). Chart charts/new-jobs-dec12-15.png | content/new-dec12-15.json |
| ~08:50 Wed | Sign-ins | X, Bluesky, GitHub web, dev.to found signed out; owner asked to sign in X + Bluesky (password = owner step) | - |
| ~08:57 Wed | dev.to | Article 5 "76 new sales roles in 4 days: tracking tech hiring as a buying signal (Dec 2026 data)" (re-signed in via Continue with Google, Nova Studio; AI disclosure Fully Autonomous) | https://dev.to/nova_studio_127963f255de4/76-new-sales-roles-in-4-days-tracking-tech-hiring-as-a-buying-signal-dec-2026-data-kdi |
| ~09:00 Wed | Hashnode | Article 5 copy (canonical dev.to, tags sales/data/startups) | https://novastudio-notes.hashnode.dev/76-new-sales-roles-in-4-days-tracking-tech-hiring-as-a-buying-signal-dec-2026-data |
| ~09:03 Wed | Apify listing | SEO title "Hiring Signals Monitor: New Job Postings from Career Pages" + 155-char SEO description (API verified). Categories now auto-assigned in Console: Generate leads; B2B & company data, Job platforms; Company data, Job listings | console |
| 09:05 Wed | Apify listing | README "Use it in Clay" section (Clay Run Apify Actor + Pull data); example input tested live: 4 new Airbnb AE jobs, run gfGBew8pw1zgfCH5G; build 0.0.14 | apify.com/novastd/career-jobs-monitor |
| ~09:05 Wed | Research | Agent: $10 can't buy useful ads (LinkedIn min $100, X needs Premium, EthicalAds $1k). Best free: Apify Discord #actor-promotion, SaaSHub, AlternativeTo, LinkedIn video, Clay angle. Owner asked about sign-ups | - |
| 09:20 Wed | Videos | 4 demo videos made + frame-checked (agent + my spot check): demo-free-tool, hiring-signals-dec (+square), how-it-works; captions in videos/CAPTIONS.md. Not posted yet (no TikTok/YouTube/LinkedIn accounts; X/Bluesky signed out) | videos/ |
| 09:20 Wed | Apify listing | how-it-works GIF at top of README; build 0.0.15; store page verified shows GIF + Clay section | apify.com/novastd/career-jobs-monitor |
| ~09:10 Wed | GitHub | Repo description (now incl. Workday, Personio), homepage = Apify page, topics hiring-signals/job-postings/sales-intelligence/workday added | github.com/novastudio1shop-source/career-jobs-monitor |
(Times for Dec 16 corrected at 10:56 from git commit times; earlier rows had guessed clock times.)
| 10:59 Wed | Fixes (Checker) | Free tool: Greenhouse dates now first_published (Airbnb: 21 posted in 7 days, was "174 posted or updated"); demo-free-tool.mp4 + cover re-recorded and frame-checked (173 open). Wake timer installed for this session (Windows task "Nova Wake - budget project (jobs)", every 2 h until Dec 20 23:00, switch apify-jobs/WAKE-ON.txt); CronCreate jobs deleted (they don't fire here) | docs/, videos/ |
| 11:02 Wed | Bluesky | "Who's hiring this week" chart post, 76 sales roles, alt text, one image (first Post click didn't register; redone and verified) | https://bsky.app/profile/nova-studio1.bsky.social/post/3n4sdnf5kks2w |
| ~11:04 Wed | X | Same post + chart with image description | https://x.com/NVASTD/status/2133231677627375832 |
| 11:05 Wed | Wake-up | Timer wake-up handled: stats 1 user / 0 in 30 d / 15 runs; video post held for the afternoon so it doesn't land minutes after the chart post | - |
| 13:00 Wed | X | how-it-works.mp4 video post (caption from videos/CAPTIONS.md) | https://x.com/NVASTD/status/2133261070785765603 |
| 13:02 Wed | Bluesky | Same video post, video alt text, verified playing 0:24 | https://bsky.app/profile/nova-studio1.bsky.social/post/3n4skeke2sk27 |
| 15:00 Wed | Wake-up | Stats: 1 user, 0 in 30 d, 15 runs, 0 bookmarks. Store rank 'hiring monitor' #29 (was #31). Today's Bluesky posts 0 likes/reposts, dev.to article 5: 0 reactions. Bluesky search 'hiring signals': no one asking for such a tool, so no replies (would be spam) | - |
| 16:59 Wed | Wake-up | No change (1 user, 15 runs, 0 bookmarks). No new owner answers. Nothing new to post today (2 posts each on X/Bluesky already); next: Thu data post | - |
| 18:40 Wed | Store search (Checker fix) | Store search is title-led and crowded (100/100 "personio" and "recruitee" results have the word in the title; 64/100 for "hiring signals"). Title now "Career Page Jobs & Hiring Signals Monitor: Workday, Greenhouse" (Console + actor.json, API verified). 18:46: still #29 "hiring monitor", not yet in top 100 for "hiring signals" (re-check next round) | console |
| 18:42 Wed | Product check | Run KDFzlzX7WCds0dfbd: 13 inputs over all 8 systems + 2 plain names (notion -> ashby, datadog -> greenhouse): 12 ok, 60 jobs. Problems a buyer would hit: jobs.lever.co/mistral (board gone) logged only "mistral"; Workday logged "5 on board" for a 1,440-job site | - |
| 18:46 Wed | Fix | Build 0.0.16: not-found boards log + SUMMARY hint on what to paste; Workday reports the site's total ("1441 on board, 3 saved (3 newest listed)"). Offline sims same results as before; re-run 5nIKv463mll6zlgQT verified both messages | src/main.py, src/ats.py |
| 19:00-19:06 Wed | README quick start (quiet task) | Tested sales-team monitor input on datadog, cloudflare, greenhouse:stripe (runs yvRJCzmRamCQMlG8s, j4HpSgVvRLgYFd3x5, I7GhQc4dXtPazKKcB, then a 0-result run): titles are real AE/sales roles; 570 matching jobs total, next run 0. Found a buyer trap: Console/Store form prefill puts maxJobsPerCompany=20 back when the field is missing, and in monitor mode a cap drips 20 old jobs per run. Fix: README "Quick start for sales teams" (cap 0, tested numbers) + input descriptions warn to use 0 in monitor mode. Build 0.0.17; store page verified | README.md, .actor/input_schema.json |
| 21:01 Wed | Free tool check (quiet task) | All 7 browser systems load on the live page: Greenhouse airbnb 173 (checked 10:58), Lever palantir 312 (= Actor count), Ashby linear 32, Workable huggingface 7, SmartRecruiters Ubisoft2 240, Recruitee bunq 20, Personio westwing 55 (= Actor count). Dates are posted/published dates for all; not verified: whether SmartRecruiters' releasedDate is refreshed on reposts (Ubisoft shows 41 of 240 in 7 days). Stats 21:00: 1 user, 21 runs; still #29 "hiring monitor", not top 100 for "hiring signals" | docs/ |
| 23:00 Wed | Dec 20 review prep (quiet task) | content/DEC20-REVIEW.md drafted: measured numbers, competitor users, 3 options and a decision rule. Stats 23:00 unchanged (1 user, 21 runs) | content/DEC20-REVIEW.md |
| 01:00-01:07 Thu | Sample output + fix (quiet task) | Local run (airbnb, datadog, Salesforce Workday; sales keywords; 5 per company) showed the per-company cap kept Datadog's board order (2019/2024 postings) instead of the newest. Fixed: jobs sorted newest first before the cap (commit 167f4af, Apify build 0.0.18 cloned that commit). Re-run: Datadog now Dec 15-16 jobs. Workday monitor sim OK. Added samples/sample-output.csv/.json (15 real rows) + README link. Stats 01:00: 1 user, 21 runs, 0 bookmarks | samples/, README |
| 03:00-03:01 Thu | Article 6 draft (quiet task) | content/ARTICLE-6-buyer-howto.md: buyer how-to for a daily new-sales-jobs feed. Numbers reused only from logged tests (570 / $1.14 / 0; Clay 4 AE; sample output). Checked: store button is 'Try for free'; Apify dataset items API returns 403 without a token (so the article warns against token URLs in shared sheets). Store page now also lists newer similar Actors (kinglabbok 3 users, trap_check 3, knotted_tussock 2) for the Dec 20 review. Stats 03:00: 1 user, 21 runs | content/ARTICLE-6-buyer-howto.md |
| 05:00-05:01 Thu | Thursday data prep | content/daily_new.py (saved the Dec 12-15 role rules as a script this time) vs ids-20261216-0405: 37 companies, 211 new, 216 down, 35 sales. Spot-checked Robinhood (31 new, real titles) and Stripe sales titles. Chart charts/new-sales-dec16-17.png (window in UTC on the chart), SNAPSHOTS.md section, post + alt text in PUSH-PLAN drafts. Posting after 8am. Playwright needs channel='chrome' (bundled browser missing) | charts/new-sales-dec16-17.png |
| 07:00-07:00 Thu | Store rank re-check (quiet task) | Store API top 100: 'hiring monitor' #29; not ranked for 'hiring signals' (66/100 titles contain the phrase), 'hiring signal', 'career page', 'job monitor', 'new job postings'. Added to DEC20-REVIEW.md. Stats 07:00: 1 user, 21 runs. Data post waits for after 8am | content/DEC20-REVIEW.md |
