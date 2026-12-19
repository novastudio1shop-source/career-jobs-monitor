"""Which job postings went up / came down since an earlier ids-*.json snapshot, with role types.
Fetches the same companies as hiring_snapshot.py once, saves a new ids-*.json, and writes
content/new-<old stamp>_<new stamp>.json. Usage (from the repo root):
  python content/daily_new.py content/ids-OLD.json
Role types are keyword rules on the title (same rules as the Dec 12-15 post); a title can match several.
A job only counts as new if its id is new AND its posting date (postedAt) is inside the window; ids that are new
but carry an older posting date (re-listed or re-opened jobs) are counted separately as "newIdOldDate"."""
import json, sys, os, re, collections, datetime as dt
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.getcwd())
from src.ats import fetch_company
sys.argv_saved = sys.argv[:]
sys.argv = [sys.argv[0]]  # hiring_snapshot.py has no args; only borrow its company list
import importlib.util
src = open("content/hiring_snapshot.py", encoding="utf-8").read()
COMPANIES = eval(re.search(r"COMPANIES = (\[.*?\])", src, re.S).group(1))
sys.argv = sys.argv_saved

CATS = {"Sales / account exec": r"\b(account executive|(?<!post-)sales|sdr|bdr|business development|account manager)\b",
        "Engineering": r"\b(engineer|developer|sre|devops|architect)\b",
        "AI / ML / research": r"\b(machine learning|ml|ai|research)\b",
        "Customer success / support": r"\b(customer success|support|solutions)\b",
        "Marketing": r"\bmarketing\b",
        "Product / design": r"\b(product manager|designer|design)\b"}

old_path = sys.argv[1]
old = json.load(open(old_path))

def one(c):
    try:
        a, s, jobs = fetch_company(c, False)
        return c, a, jobs
    except Exception:
        return c, None, []

with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(one, COMPANIES))
now = dt.datetime.now(dt.timezone.utc)
stamp = now.strftime("%Y%m%d-%H%M")
ids = {jobs[0]["company"]: sorted(j["jobId"] for j in jobs) for c, a, jobs in res if jobs}
json.dump(ids, open(f"content/ids-{stamp}.json", "w"))

def _dt(v):
    try:
        d = dt.datetime.fromisoformat(str(v).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except (ValueError, TypeError):
        return None
oldstamp = re.search(r"ids-(\d{8}-\d{4})", old_path).group(1)
win_start = dt.datetime.strptime(oldstamp, "%Y%m%d-%H%M").replace(tzinfo=dt.timezone.utc)
new, removed, per, relisted = [], 0, [], []
failed = [c for c, a, jobs in res if not jobs]
for c, a, jobs in res:
    if not jobs:
        continue
    comp = jobs[0]["company"]
    if comp not in old:
        continue
    o, n = set(old[comp]), {j["jobId"] for j in jobs}
    add, old_dated = [], 0
    for j in jobs:
        if j["jobId"] in o:
            continue
        pa = _dt(j.get("postedAt"))
        if pa is not None and win_start <= pa <= now:
            add.append((comp, j["title"], j.get("url"), j.get("postedAt")))
        else:
            old_dated += 1
            relisted.append((comp, j["title"], j.get("postedAt")))
    new += add
    removed += len(o - n)
    per.append({"company": comp, "new": len(add), "removed": len(o - n), "open": len(n)})
cc, salesby = collections.Counter(), collections.Counter()
for comp, t, _, _ in new:
    tl = t.lower()
    for k, rx in CATS.items():
        if re.search(rx, tl):
            cc[k] += 1
    if re.search(CATS["Sales / account exec"], tl):
        salesby[comp] += 1
out = {"from": oldstamp, "to": stamp, "companiesCompared": len(per), "failed": failed,
       "added": len(new), "newIdOldDate": len(relisted), "removed": removed, "cats": cc.most_common(), "salesBy": salesby.most_common(),
       "perCompany": sorted(per, key=lambda r: -r["new"]), "new": new, "relisted": relisted}
path = f"content/new-{oldstamp}_{stamp}.json"
json.dump(out, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("saved", path, "and", f"content/ids-{stamp}.json")
print({k: out[k] for k in ["from", "to", "companiesCompared", "failed", "added", "newIdOldDate", "removed"]})
print("types", out["cats"]); print("sales by company", out["salesBy"][:10])
print("most new overall", [(r["company"], r["new"]) for r in out["perCompany"][:8]])
