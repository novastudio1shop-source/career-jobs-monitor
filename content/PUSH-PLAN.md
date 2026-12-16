# First-sale push (owner order 2026-12-16, runs for days)

Goal: first paying user of https://apify.com/novastd/career-jobs-monitor
(revenue only counts from Apify paid-plan users; $2 per 1,000 jobs).

Rules: no passwords typed by agents; ads only after ask_person with item + total and spend_log check/add ($10/week cap);
no fake accounts/reviews; verify every post after it goes up; log every action in CONTENT-LOG.md.

Owner questions out: cc4b42eb7f (sign in X + Bluesky), 984302ece5 (new TikTok/YouTube/LinkedIn accounts), c37325352b (Apify Discord, SaaSHub, AlternativeTo, Product Hunt sign-ups; ads not worth it).

## Tasks
- [x] dev.to article 5 (hiring signals, Dec 12-15 data)
- [x] Hashnode copy of article 5 (canonical = dev.to)
- [x] Demo videos -> videos/ (4 files + covers + CAPTIONS.md, frame-checked); GIF on Apify README (build 0.0.15)
- [x] Channel + ads research: free directories, communities, newsletters; cheapest ad that reaches Apify / sales-ops buyers (agent)
- [x] Store listing SEO: SEO title/description set (API verified), categories assigned, README "Use it in Clay" (tested), build 0.0.14; GitHub repo description/topics/homepage updated
- [ ] X + Bluesky: chart post "76 sales roles" (after owner signs in)
- [ ] Weekday data posts Thu/Fri (re-run hiring_snapshot.py, overnight_diff.py)
- [ ] Upload demo video(s) where accounts exist
- [ ] Ads decision (ask owner with item + total)
- [ ] Review ~Dec 20: change direction if still 0 users

## Ruled out (2026-12-16)
- Ads: LinkedIn min $100 lifetime, X needs Premium, EthicalAds $1k: $10 buys nothing useful. Keep it.
- lorien/awesome-web-scraping: repos younger than 60 days and web services are not accepted.
- awesome-job-boards lists: for job seekers, not a fit.
- GitHub issues: no open questions where the tool is a real answer.

## Drafts ready
- X/Bluesky: "Who's hiring this week? I tracked the career pages of 37 tech companies from Dec 12 to Dec 15. 397 new jobs posted, 507 taken down. 76 of the new ones are sales roles: Cloudflare and Datadog posted 9 each. Hiring = a buying signal. Track your accounts: https://apify.com/novastd/career-jobs-monitor" + charts/new-jobs-dec12-15.png
- LinkedIn (if account): same data, longer: why hiring is a buying signal, how to track your account list in Clay or a daily Apify schedule; link the dev.to article; tag Apify.
