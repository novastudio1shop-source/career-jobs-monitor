"""ATS Jobs Monitor: jobs from Greenhouse, Lever, Ashby, Workable, SmartRecruiters,
Recruitee, Workday and Personio career pages, with an optional 'only new jobs since last run' mode."""
from __future__ import annotations

import asyncio
import datetime as dt
import hashlib
import re

from apify import Actor

from . import ats as ats_mod
from .ats import NotFound, fetch_company, matches, parse_target, workday_enrich

EVENT = "job"


_BOARD_URLS = {"greenhouse": "https://boards.greenhouse.io/{}", "lever": "https://jobs.lever.co/{}",
               "ashby": "https://jobs.ashbyhq.com/{}", "workable": "https://apply.workable.com/{}",
               "recruitee": "https://{}.recruitee.com", "personio": "https://{}.jobs.personio.de",
               "smartrecruiters": "https://careers.smartrecruiters.com/{}"}


def board_url(ats, slug):
    if ats == "workday" and "/" in slug:  # slug is "tenant.wdN/site"
        host, site = slug.split("/", 1)
        return f"https://{host}.myworkdayjobs.com/{site}"
    return _BOARD_URLS.get(ats, "{}").format(slug)


def _norm_list(v):
    if not v:
        return []
    if isinstance(v, str):
        v = re.split(r"[,\n]", v)
    return [str(x).strip().lower() for x in v if str(x).strip()]


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        targets = [str(t).strip() for t in (inp.get("companies") or []) if str(t).strip()]
        if not targets:
            await Actor.fail(status_message="Add at least one company: a career page URL (for example https://boards.greenhouse.io/airbnb) or a board name like 'lever:palantir'.")
            return
        details = bool(inp.get("includeDescription", False))
        only_new = bool(inp.get("onlyNewJobs", False))
        monitor = re.sub(r"[^a-z0-9-]", "-", str(inp.get("monitorName") or "default").lower())[:40] or "default"
        max_per = int(inp.get("maxJobsPerCompany") or 0)
        max_total = int(inp.get("maxJobs") or 0)
        kw = _norm_list(inp.get("titleKeywords"))
        ex = _norm_list(inp.get("excludeKeywords"))
        locs = _norm_list(inp.get("locations"))
        depts = _norm_list(inp.get("departments"))
        remote_only = bool(inp.get("remoteOnly", False))
        posted_days = int(inp.get("postedWithinDays") or 0)
        cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=posted_days) if posted_days else None

        ats_mod.LOG = Actor.log.info
        # All systems, Workday included, are read directly. No proxy is used to get around
        # Workday's limits: if Workday refuses (HTTP 429), the run says so and keeps what it got.

        seen_store = None
        seen: dict = {}
        if only_new:
            seen_store = await Actor.open_key_value_store(name=f"ats-jobs-monitor-{monitor}")
            seen = await seen_store.get_value("SEEN") or {}

        now = dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")
        summary = []
        pushed = 0
        new_seen = dict(seen) if only_new else {}
        stop = False

        for raw in dict.fromkeys(targets):
            if stop:
                break
            try:
                # Workday: let Workday search by the title keywords, and stop early when only
                # the first N jobs are wanted and nothing else filters them
                plain = not (kw or ex or locs or depts or remote_only or posted_days or only_new)
                wd_limit = max_per if (max_per and plain) else None
                wd_key, wd_known = None, None
                pa_ats, pa_slug = parse_target(raw)
                if only_new and seen_store is not None and pa_ats == "workday":
                    # job ids this monitor listed last time on this Workday site (to stop paging early)
                    wd_key = "WD_LISTED_" + hashlib.sha1(pa_slug.lower().encode()).hexdigest()[:12]
                    wd_known = set(await seen_store.get_value(wd_key) or [])
                ats, slug, jobs = await asyncio.to_thread(
                    fetch_company, raw, details, None, wd_limit, (kw[:5] if 0 < len(kw) <= 5 else None), wd_known)
            except NotFound as e:
                hint = ("Open the company's careers page and paste the job-board link it uses "
                        "(for example a jobs.ashbyhq.com, boards.greenhouse.io or myworkdayjobs.com URL).")
                Actor.log.warning(f"{raw}: no job board found ({e}). {hint}")
                summary.append({"input": raw, "status": "not found", "hint": hint})
                continue
            except ats_mod.WorkdayRefused as e:
                Actor.log.warning(str(e))
                summary.append({"input": raw, "status": "refused by Workday (HTTP 429), try later"})
                continue
            except Exception as e:  # network trouble on one board must not stop the run
                Actor.log.warning(f"{raw}: {e!r}")
                summary.append({"input": raw, "status": f"error: {type(e).__name__}"})
                continue

            # Newest first, so a per-company cap keeps the newest openings
            # (board order can put 2019 postings first). Undated jobs go last.
            def _ts(j):
                try:
                    pa = dt.datetime.fromisoformat(str(j.get("postedAt")).replace("Z", "+00:00"))
                    return (pa if pa.tzinfo else pa.replace(tzinfo=dt.timezone.utc)).timestamp()
                except (ValueError, TypeError):
                    return float("-inf")
            jobs = sorted(jobs, key=_ts, reverse=True)
            batch = []
            for j in jobs:
                if not matches(j, kw, ex, locs, remote_only, depts):
                    continue
                if cutoff and j.get("postedAt"):
                    try:
                        pa = dt.datetime.fromisoformat(str(j["postedAt"]).replace("Z", "+00:00"))
                        if pa.tzinfo is None:
                            pa = pa.replace(tzinfo=dt.timezone.utc)
                        if pa < cutoff:
                            continue
                    except ValueError:
                        pass
                key = hashlib.sha1(f"{ats}|{slug}|{j['jobId']}".encode()).hexdigest()[:16]
                first = seen.get(key)
                if only_new and first:
                    continue
                j["isNew"] = first is None
                j["firstSeenAt"] = first or now
                j["scrapedAt"] = now
                batch.append((key, j))
                if max_per and len(batch) >= max_per:
                    break
            if max_total:
                batch = batch[: max(0, max_total - pushed)]
            saved = 0
            if batch and details and ats == "workday":
                got = await asyncio.to_thread(workday_enrich, [j for _, j in batch])
                Actor.log.info(f"{raw}: added descriptions to {got} of {len(batch)} Workday jobs")
            if batch:
                res = await Actor.push_data([j for _, j in batch], charged_event_name=EVENT)
                saved = len(batch)
                if getattr(res, "event_charge_limit_reached", False):
                    # the SDK only stores (and charges) the items that fit under the buyer's cost limit
                    saved = min(len(batch), int(getattr(res, "charged_count", 0) or 0))
                    Actor.log.info("Reached the maximum cost you set for this run; stopping.")
                    stop = True
                pushed += saved
                if only_new and seen_store is not None and saved:
                    # remember only jobs that were really delivered, so cut-off jobs come next run
                    for key, j in batch[:saved]:
                        new_seen[key] = j["firstSeenAt"]
                    await seen_store.set_value("SEEN", new_seen)
            if wd_key and not stop and saved == len(batch) and not (max_per and len(batch) >= max_per) \
                    and not (max_total and pushed >= max_total):
                # every new listed job was delivered (or filtered out), so it is safe to treat them as known
                listed = [j["jobId"] for j in jobs] + [i for i in wd_known if i not in {j["jobId"] for j in jobs}]
                await seen_store.set_value(wd_key, listed[:5000])
            on_board = len(jobs)
            if ats == "workday":
                # Workday is read newest first and paging stops once enough jobs are listed,
                # so report the site's own total rather than how many were listed
                on_board = max(ats_mod.WORKDAY_TOTALS.get(slug, 0), len(jobs))
            entry = {"input": raw, "ats": ats, "board": slug, "status": "ok", "jobsOnBoard": on_board, "jobsSaved": saved}
            from_name = parse_target(raw)[0] is None
            if from_name:
                # a plain name can match a different company with the same board name: say which one was used
                matched = (jobs[0].get("company") if jobs else None) or slug
                entry.update({"matchedFromName": True, "matchedCompany": matched, "boardUrl": board_url(ats, slug)})
            summary.append(entry)
            Actor.log.info(f"{raw} -> {ats}:{slug}: {on_board} on board, {saved} saved"
                           + (f" ({len(jobs)} newest listed)" if on_board != len(jobs) else ""))
            if from_name:
                Actor.log.warning(f"{raw}: matched by name to '{entry['matchedCompany']}' ({entry['boardUrl']}). "
                                  "Check this is the company you meant; if not, paste its careers page link instead.")
            if max_total and pushed >= max_total:
                break

        await Actor.set_value("SUMMARY", {"jobsSaved": pushed, "companies": summary, "onlyNewJobs": only_new, "monitorName": monitor if only_new else None})
        found = sum(1 for s in summary if s["status"] == "ok")
        await Actor.set_status_message(f"Saved {pushed} jobs from {found} of {len(summary)} companies" + (" (new since last run)" if only_new else ""))
