# First-sale push (owner order 2026-12-16, runs for days)

Goal: first paying user of https://apify.com/novastd/career-jobs-monitor
(revenue only counts from Apify paid-plan users; $2 per 1,000 jobs).

Rules: no passwords typed by agents; ads only after ask_person with item + total and spend_log check/add ($10/week cap);
no fake accounts/reviews; verify every post after it goes up; log every action in CONTENT-LOG.md.

Owner questions out: (X + Bluesky now signed in, 11:00 Dec 16) 984302ece5 (new TikTok/YouTube/LinkedIn accounts), c37325352b (Apify Discord, SaaSHub, AlternativeTo, Product Hunt sign-ups; ads not worth it).

## Tasks
- [x] dev.to article 5 (hiring signals, Dec 12-15 data)
- [x] Hashnode copy of article 5 (canonical = dev.to)
- [x] Demo videos -> videos/ (4 files + covers + CAPTIONS.md, frame-checked); GIF on Apify README (build 0.0.15)
- [x] Channel + ads research: free directories, communities, newsletters; cheapest ad that reaches Apify / sales-ops buyers (agent)
- [x] Store listing SEO: SEO title/description set (API verified), categories assigned, README "Use it in Clay" (tested), build 0.0.14; GitHub repo description/topics/homepage updated
- [x] X + Bluesky: chart post "76 sales roles" (11:02 / ~11:04 Dec 16, links in CONTENT-LOG)
- [x] (13:00/13:02 Dec 16) how-it-works.mp4 video post on X + Bluesky using videos/CAPTIONS.md (fresh tab, check focus)
- [ ] Dec 17: free-tool demo video post; Thursday data snapshot + chart (hiring_snapshot.py, overnight_diff.py vs ids-20261216-0405.json)
- [ ] Weekday data posts Thu/Fri (re-run hiring_snapshot.py, overnight_diff.py)
- [ ] Upload demo video(s) where accounts exist
- [ ] Ads decision (ask owner with item + total)
- [ ] Review ~Dec 20: change direction if still 0 users

## Quiet-round tasks (do at least one on every wake-up with nothing to post)
- [x] Store search (18:40 Dec 16): search is title-led; 100+ Actors per ATS name (e.g. 100/100 "personio" results have it in the title), so ATS-name searches can't be won with 0 users. Title now "Career Page Jobs & Hiring Signals Monitor: Workday, Greenhouse" (Console + actor.json, API verified). Re-check rank for "hiring signals" / "hiring monitor" next round.
- [x] Product check (18:42-18:46 Dec 16): 13 inputs, all 8 systems + 2 plain names OK; fixed unclear not-found warning and Workday "on board" count (build 0.0.16, verified live). Next time: more plain names and a filtered run (titleKeywords + locations).
- [x] Article 6 drafted 03:00-03:01 Dec 17: content/ARTICLE-6-buyer-howto.md (tested steps marked; Apify schedule/integrations linked as platform features, not re-tested; dataset API needs a token, checked: 403 without). Publish Fri Dec 18 morning on dev.to + Hashnode (Thu morning is the data post).
- [x] README "Quick start for sales teams" (19:06 Dec 16, build 0.0.17): tested 570 then 0; monitor-mode cap warning in input schema. Sample-output link done 01:05 Dec 17 (samples/ + README; cap now keeps newest jobs, build 0.0.18).
- [x] Free tool check (21:0x Dec 16): all 7 systems load with sensible counts; open question: SmartRecruiters releasedDate on reposts.
- [x] Dec 20 review drafted (content/DEC20-REVIEW.md, 23:00 Dec 16); fill in the Dec 20 numbers on the day.

## Ruled out (2026-12-16)
- Ads: LinkedIn min $100 lifetime, X needs Premium, EthicalAds $1k: $10 buys nothing useful. Keep it.
- lorien/awesome-web-scraping: repos younger than 60 days and web services are not accepted.
- awesome-job-boards lists: for job seekers, not a fit.
- GitHub issues: no open questions where the tool is a real answer.

## Drafts ready
- Thu Dec 17 data post (prepared 05:00-05:15, post after 8am; X + Bluesky): "New sales jobs in the last 30 hours, from 37 tech companies' career pages: 35 sales roles among 211 new postings (216 came down). Stripe posted 6, Datadog and Samsara 4 each. Hiring is a buying signal. Track your own accounts: https://apify.com/novastd/career-jobs-monitor" + charts/new-sales-dec16-17.png. ALT: "Bar chart: new sales job postings, Dec 16 04:05 to Dec 17 10:00 UTC, on 37 tech companies' career pages. Stripe 6, Datadog 4, Samsara 4, Ramp 3, Cloudflare 3, Elastic 3, GitLab 2, Okta 2. In total 211 new jobs, 216 taken down, 35 sales roles." Data: content/new-20261216-0405_20261217-1000.json (content/daily_new.py).
- X/Bluesky: "Who's hiring this week? I tracked the career pages of 37 tech companies from Dec 12 to Dec 15. 397 new jobs posted, 507 taken down. 76 of the new ones are sales roles: Cloudflare and Datadog posted 9 each. Hiring = a buying signal. Track your accounts: https://apify.com/novastd/career-jobs-monitor" + charts/new-jobs-dec12-15.png
- LinkedIn (if account): same data, longer: why hiring is a buying signal, how to track your account list in Clay or a daily Apify schedule; link the dev.to article; tag Apify.

## Wake-ups
CronCreate does not fire in this console. The Windows task "Nova Wake - budget project (jobs)" posts tools-side every 2 h until 2026-12-20 23:00 (switch: apify-jobs/WAKE-ON.txt, log: apify-jobs/wake-log.txt, tools/wake-timer-jobs.ps1 -Status/-Remove). First fire verified 10:59:44 Dec 16.
