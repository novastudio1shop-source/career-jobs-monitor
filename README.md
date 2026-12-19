# Career Page Jobs & Hiring Monitor

**See which companies are hiring, and what they just posted.** Give it a list of companies; get every open job from their own career pages, and on later runs only the new ones.

Works with career pages on **Workday, Greenhouse, Lever, Ashby, Workable, SmartRecruiters, Recruitee and Personio**. Every job comes out as the same clean row, whichever system the company uses. Turn on **monitor mode** and each run returns only jobs it hasn't returned before (new postings, plus the occasional older job that appears in a company's feed for the first time), so a daily or weekly schedule gives you a feed of new openings and you only pay for new jobs.

![How it works: your list of companies in, one clean row per job out, daily monitor mode, new jobs sent to Slack, Sheets or webhooks](https://raw.githubusercontent.com/novastudio1shop-source/career-jobs-monitor/main/assets/how-it-works.gif)

## Quick start for sales teams

1. **Companies:** paste your target accounts' careers pages (or just their names, like `datadog`).
2. **Job title must contain:** the roles that signal a buying need, for example `account executive`, `sales`, `business development`, `sdr`, `bdr`.
3. **Monitor mode:** on, with a **monitor name** for this account list, and **Max jobs per company** set to `0`. Run it once, then add a daily schedule.

```json
{
  "companies": ["datadog", "cloudflare", "greenhouse:stripe"],
  "titleKeywords": ["account executive", "sales", "business development", "sdr", "bdr"],
  "onlyNewJobs": true,
  "monitorName": "my-accounts",
  "maxJobsPerCompany": 0
}
```

Tested on Dec 16, 2026: these three companies had 570 matching open jobs. Our test monitor collected them over three runs (60 and 60 while the form still had a limit of 20 per company, then 450 with the limit at 0), about $1.14 in total; the next run a few minutes later returned 0. With the limit at 0 from the start, the first run returns them all at once, and later runs return only jobs that weren't there before.

## What you can use it for

- **Sales and lead generation (hiring signals):** watch your target accounts. A company that opens 10 sales roles or its first data team is growing and buying. Schedule a daily run in monitor mode and send new jobs to Slack, a Google Sheet, Clay or your CRM.
- **Job alerts and job boards:** feed new openings from a list of companies into your site, newsletter, Slack or Google Sheet.
- **Recruiting:** see what roles competitors are hiring for, and where.
- **Market research:** count openings by company, team, location or remote status over time.
- **Job hunting:** watch the 50 companies you want to work for and get only the new roles.

## Supported career pages

| System | Example input |
|---|---|
| Workday | `https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite` (paste the career site URL), `workday:nvidia.wd5/NVIDIAExternalCareerSite` |
| Greenhouse | `https://boards.greenhouse.io/airbnb`, `https://job-boards.greenhouse.io/anthropic`, `greenhouse:stripe` |
| Lever (US and EU) | `https://jobs.lever.co/palantir`, `lever:palantir` |
| Ashby | `https://jobs.ashbyhq.com/ramp`, `ashby:openai` |
| Workable | `https://apply.workable.com/huggingface`, `workable:huggingface` |
| SmartRecruiters | `https://careers.smartrecruiters.com/BoschGroup`, `smartrecruiters:BoschGroup` |
| Recruitee | `https://bunq.recruitee.com`, `recruitee:bunq` |
| Personio | `https://westwing.jobs.personio.de`, `personio:westwing` |

Don't know which system a company uses? Just type the company name (for example `notion` or `stripe`) and the Actor checks every system for a board with that name and uses the one with the most open jobs (so `ramp` finds Ramp on Ashby, not a one-job "RAMP" board elsewhere). (Workday sites can't be guessed from a name: paste the `myworkdayjobs.com` URL from the company's careers page.) A name can match a different company that uses the same board name (for example `bolt` finds Bolt Group Oy on Personio). The run log and the `SUMMARY` record name the company and board link each name was matched to: check them, and for big or ambiguous names paste the careers page link instead. (A few well-known names that hit the wrong board first are mapped by hand: `gong` goes to Gong.io's Greenhouse board, not an unrelated "GONG" board on Recruitee, and `postman` goes to the Workday site linked from Postman's careers page.)

## Input

- **Companies:** career page URLs, `system:board` names, or plain company names, one per line.
- **Filters (optional):** title must contain, skip titles containing, location, department or team, remote only, posted within N days.
- **Monitor mode:** only jobs that are new since the last run. Use a different **monitor name** for each watch list.
- **Include full description:** adds the plain-text job description.
- **Limits:** max jobs per company (each company's newest postings are kept first) and max jobs in total (filled company by company, in input order).

## Output

One row per job:

```json
{
  "company": "Airbnb",
  "ats": "greenhouse",
  "boardSlug": "airbnb",
  "jobId": "8394382",
  "title": "Engineering Manager, External Search & AI Optimization",
  "department": null,
  "team": null,
  "location": "Remote - USA",
  "country": null,
  "remote": true,
  "employmentType": null,
  "postedAt": "2026-11-16T19:52:32-05:00",
  "updatedAt": "2026-12-09T15:52:56-05:00",
  "salary": null,
  "url": "https://careers.airbnb.com/positions/8394382?gh_jid=8394382",
  "applyUrl": "https://careers.airbnb.com/positions/8394382?gh_jid=8394382",
  "descriptionText": null,
  "isNew": true,
  "firstSeenAt": "2026-12-12T05:27:54Z",
  "scrapedAt": "2026-12-12T05:27:54Z"
}
```

Salary is filled in when the company publishes it (common on Ashby, Lever and Recruitee). Workday sites return up to the 2,000 newest postings each and take about 1 to 3 minutes for a big site (add title keywords to make it faster: they use Workday's own search); with the full description on, Workday adds the exact posting date and country (without it, the date comes from Workday's "Posted 3 Days Ago" label). A `SUMMARY` record in the run's key-value store lists each company, the system found, jobs on the board and jobs saved.

Export as JSON, CSV, Excel, or connect to Google Sheets, Slack, Zapier, Make or n8n through Apify integrations.

**See a real output before you run it:** [sample-output.csv](https://github.com/novastudio1shop-source/career-jobs-monitor/blob/main/samples/sample-output.csv) or [sample-output.json](https://github.com/novastudio1shop-source/career-jobs-monitor/blob/main/samples/sample-output.json): 15 sales jobs from Airbnb, Datadog and Salesforce (Workday), saved on Dec 17, 2026 with title keywords `account executive`, `sales` and 5 jobs per company.

## How monitor mode works

The Actor remembers which jobs it has already returned in a key-value store in your own Apify account, named after the monitor name. On the next run it saves only jobs it hasn't seen before. The first run returns everything currently open. To start over, use a new monitor name.

Jobs with an older posting date sometimes appear in a company's feed for the first time (for example a paused job that is opened again), and monitor mode returns them as new: on Dec 16-17, 2026, about 1 in 4 newly appearing job ids at 37 tech companies had an older posting date. If you only want freshly posted jobs, add **Posted within N days** to the monitor: the date filter runs first, so those older jobs are skipped. Set the number longer than the gap between your runs, for example 14 for a weekly schedule (7 or more for a daily one). Tested Dec 17, 2026 on Samsara (title contains "account", `"postedWithinDays": 7`): the 2 jobs posted in the last 7 days came back.

**Tip:** create a schedule (Daily, 8:00) with monitor mode on and connect the dataset to Slack or email. You get a short list of new openings each morning.

## Use it in Clay

Clay can run Apify Actors from a table ([Clay's guide](https://docs.clay.com/en/articles/9672260-run-apify-actor-with-apify)).

- **Hiring signals per account:** in a table with a careers-page URL (or company name) column, choose **Add enrichment → Apify → Run Apify Actor**, pick `novastd/career-jobs-monitor`, and put that column into the `companies` list of the input JSON. For example, to see recent sales hiring:

  ```json
  {
    "companies": ["https://boards.greenhouse.io/airbnb"],
    "titleKeywords": ["account executive", "sales", "business development"],
    "postedWithinDays": 14,
    "maxJobsPerCompany": 50
  }
  ```

- **A daily feed of new jobs:** schedule the Actor in Apify with monitor mode on, then bring the results into Clay with the Apify source ([Pull data from Apify actor](https://docs.clay.com/en/articles/9672319-pull-data-from-apify-actor-with-apify)).

Runs started from Clay use your own Apify account and the same price per job.

## Pricing

You pay per job saved. Runs that find no new jobs in monitor mode cost almost nothing. Set a maximum cost per run in the run options if you want a hard limit.

## Is this allowed?

The Actor reads each company's public job-board feed, the same one their career page uses to list openings. It does not log in and collects no personal data, only job postings.

**Workday:** Workday limits traffic from cloud servers, and Apify's servers are cloud servers. The Actor reads Workday sites directly and slowly, and does not use proxies or any other trick to get around that limit. If Workday refuses, the Actor waits and retries a few times, keeps the jobs it already listed, and otherwise marks the site "refused by Workday" in the run summary (no jobs saved, nothing charged for it). Try again later.

## Guides

- [Free browser tool: list every job from one career page](https://novastudio1shop-source.github.io/career-jobs-monitor/)
- [The public JSON job feeds behind 8 career-page systems (cheat sheet)](https://dev.to/nova_studio_127963f255de4/the-public-json-job-feeds-behind-8-career-page-systems-cheat-sheet-tested-dec-2026-1b51)
- [How to get job postings from any Workday career site](https://dev.to/nova_studio_127963f255de4/how-to-get-job-postings-from-any-workday-career-site-the-json-api-behind-myworkdayjobscom-4p07)
- [Get a daily feed of new job postings from any company's career page](https://dev.to/nova_studio_127963f255de4/get-a-daily-feed-of-new-job-postings-from-any-companys-career-page-greenhouse-lever-ashby-2oij)
- [I counted 9,520 open jobs at 37 tech companies straight from their career pages](https://dev.to/nova_studio_127963f255de4/i-counted-9520-open-jobs-at-37-tech-companies-straight-from-their-career-pages-1he4)

## Questions or a missing job-board system?

Open an issue on the Actor's Issues tab. Requests for more systems are welcome.
