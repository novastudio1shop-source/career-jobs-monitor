"""Pull open jobs for a list of well-known companies with the Actor's own fetchers and
write snapshot stats (for honest, data-based posts). Usage: python content/hiring_snapshot.py"""
import json, sys, os, collections, datetime as dt, re
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.getcwd())
from src.ats import fetch_company

COMPANIES = ["greenhouse:anthropic","ashby:openai","greenhouse:stripe","greenhouse:airbnb","greenhouse:databricks",
 "greenhouse:figma","ashby:notion","ashby:ramp","greenhouse:discord","greenhouse:reddit","greenhouse:robinhood",
 "greenhouse:coinbase","greenhouse:dropbox","greenhouse:pinterest","greenhouse:instacart","greenhouse:gitlab",
 "greenhouse:cloudflare","greenhouse:datadog","greenhouse:mongodb","greenhouse:twilio","lever:palantir",
 "greenhouse:scaleai","ashby:linear","ashby:vercel","greenhouse:asana","greenhouse:duolingo","greenhouse:lyft",
 "greenhouse:affirm","greenhouse:brex","ashby:deel","ashby:perplexity","ashby:cursor","greenhouse:elastic",
 "greenhouse:okta","greenhouse:samsara","greenhouse:roblox","greenhouse:squarespace","ashby:replit","lever:spotify",
 "ashby:supabase","greenhouse:vercel","greenhouse:grammarly","smartrecruiters:canva","ashby:mistral","greenhouse:hubspotjobs"]

def one(c):
    try:
        a, s, jobs = fetch_company(c, False)
        return c, a, jobs
    except Exception as e:
        return c, None, []

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, COMPANIES))

now = dt.datetime.now(dt.timezone.utc)
rows, total = [], 0
words = collections.Counter()
all_remote = 0; new7 = 0
for c, a, jobs in res:
    if not jobs: continue
    comp = jobs[0]["company"]
    rem = sum(1 for j in jobs if j["remote"])
    n7 = 0
    for j in jobs:
        try:
            pa = dt.datetime.fromisoformat(str(j["postedAt"]).replace("Z","+00:00"))
            if pa.tzinfo is None: pa = pa.replace(tzinfo=dt.timezone.utc)
            if (now - pa).days < 7: n7 += 1
        except Exception: pass
        t = j["title"].lower()
        for k in ["engineer","sales","account executive","product manager","designer","data scientist","machine learning","research","recruiter","marketing","security","manager","intern","solutions"]:
            if k in t: words[k] += 1
    rows.append({"company": comp, "system": a, "open": len(jobs), "remote": rem, "new7d": n7})
    total += len(jobs); all_remote += rem; new7 += n7
rows.sort(key=lambda r: -r["open"])
out = {"date": now.date().isoformat(), "companies": len(rows), "totalOpen": total, "remote": all_remote, "new7d": new7,
       "rows": rows, "roleWords": words.most_common()}
snap = f"content/snapshot-{now.date().isoformat()}.json"
if os.path.exists(snap):  # never overwrite a published snapshot; keep re-runs side by side
    snap = f"content/snapshot-{now.date().isoformat()}-rerun-{now.strftime('%H%M')}.json"
json.dump(out, open(snap, "w"), indent=1)
print("snapshot saved:", snap)
# job ids per company, so a later run can count exactly which jobs are new
ids = {jobs[0]["company"]: sorted(j["jobId"] for j in jobs) for c, a, jobs in res if jobs}
stamp = now.strftime("%Y%m%d-%H%M")
json.dump(ids, open(f"content/ids-{stamp}.json", "w"))
print("ids saved:", f"content/ids-{stamp}.json")
print(json.dumps({k: out[k] for k in ["date","companies","totalOpen","remote","new7d"]}))
for r in rows[:15]: print(r)
print(out["roleWords"])
print("missing:", [c for c,a,j in res if not j])
