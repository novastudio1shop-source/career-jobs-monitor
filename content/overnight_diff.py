"""Compare two ids-*.json snapshots: which companies added / removed job postings in between.
Usage: python content/overnight_diff.py content/ids-OLD.json content/ids-NEW.json
"""
import json, sys

old, new = (json.load(open(p)) for p in sys.argv[1:3])
rows = []
for comp in sorted(set(old) & set(new)):
    a, b = set(old[comp]), set(new[comp])
    rows.append((comp, len(b - a), len(a - b), len(b)))
rows.sort(key=lambda r: -r[1])
added = sum(r[1] for r in rows); removed = sum(r[2] for r in rows)
print(f"companies compared: {len(rows)}  new postings: {added}  taken down: {removed}")
for comp, add, rem, now in rows:
    if add or rem:
        print(f"{comp:15} +{add:<4} -{rem:<4} now {now}")
json.dump({"added": added, "removed": removed, "rows": rows}, open("content/overnight-diff.json", "w"))
