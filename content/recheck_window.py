"""Re-check an earlier 'new postings' count by posting date: ids new between two ids-*.json files,
looked up in a fresh fetch. Usage: python content/recheck_window.py content/ids-OLD.json content/ids-NEW.json"""
import json, sys, os, re, collections, datetime as dt
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.getcwd())
from src.ats import fetch_company
src = open("content/hiring_snapshot.py", encoding="utf-8").read()
COMPANIES = eval(re.search(r"COMPANIES = (\[.*?\])", src, re.S).group(1))
SALES = r"\b(account executive|sales|sdr|bdr|business development|account manager)\b"
o_p, n_p = sys.argv[1:3]
old, newids = json.load(open(o_p)), json.load(open(n_p))
st = lambda p: dt.datetime.strptime(re.search(r"ids-(\d{8}-\d{4})", p).group(1), "%Y%m%d-%H%M").replace(tzinfo=dt.timezone.utc)
a, b = st(o_p), st(n_p)
def one(c):
    try: return fetch_company(c, False)[2]
    except Exception: return []
with ThreadPoolExecutor(8) as ex: res = list(ex.map(one, COMPANIES))
look = {}
for jobs in res:
    for j in jobs: look[(j["company"], j["jobId"])] = j
def pd(v):
    try:
        d = dt.datetime.fromisoformat(str(v).replace("Z", "+00:00")); return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except Exception: return None
inwin, outwin, gone = [], [], 0
for comp in set(old) & set(newids):
    for jid in set(newids[comp]) - set(old[comp]):
        j = look.get((comp, jid))
        if not j: gone += 1; continue
        d = pd(j.get("postedAt"))
        (inwin if d and a <= d <= b else outwin).append((comp, j["title"], j.get("postedAt")))
s_in = collections.Counter(c for c, t, _ in inwin if re.search(SALES, t.lower()))
print(f"window {a} -> {b}")
print("new ids still open:", len(inwin) + len(outwin), "posted in window:", len(inwin), "older date:", len(outwin), "closed since (date unknown):", gone)
print("sales in window:", sum(s_in.values()), s_in.most_common(8))
print("sales older-dated:", sum(1 for c, t, _ in outwin if re.search(SALES, t.lower())))
CATS = {"Engineering": r"\b(engineer|developer|sre|devops|architect)\b", "Sales": SALES,
        "AI/ML/research": r"\b(machine learning|ml|ai|research)\b", "Customer success/support": r"\b(customer success|support|solutions)\b",
        "Marketing": r"\bmarketing\b", "Product/design": r"\b(product manager|designer|design)\b"}
print("by company:", collections.Counter(c for c, _, _ in inwin).most_common(8))
print("by type:", [(k, sum(1 for _, t, _ in inwin if re.search(rx, t.lower()))) for k, rx in CATS.items()])
json.dump({"window": [str(a), str(b)], "inWindow": inwin, "olderDate": outwin, "closedUnknown": gone},
          open(f"content/recheck-{os.path.basename(o_p)[4:-5]}_{os.path.basename(n_p)[4:-5]}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
