"""Run the whole Actor twice in monitor mode against a fake Workday site (no network).
Usage: python tests/sim_workday_monitor.py <n_new_jobs>"""
import asyncio, os, sys, time
sys.path.insert(0, os.getcwd())
import src.ats as A
import src.main as m
n_new = int(sys.argv[1])
posts = [{"title": f"New {i}", "externalPath": f"/job/X/New-{i}_N{i}", "postedOn": "Posted Today"} for i in range(n_new)]
posts += [{"title": f"Old {i}", "externalPath": f"/job/X/Old-{i}_O{i}", "postedOn": "Posted 5 Days Ago"} for i in range(280)]
calls = []
def fake(url, body=None, use_proxy=False):
    calls.append(body["offset"])
    page = posts[body["offset"]: body["offset"] + 20]
    return {"total": len(posts), "jobPostings": page} if body["offset"] == 0 else {"jobPostings": page}
A.http_json = fake
time.sleep = lambda s: None
asyncio.run(m.main())
print("PAGES", len(calls))
