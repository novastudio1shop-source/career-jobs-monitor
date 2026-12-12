"""Offline check: Workday monitor runs stop paging once they reach jobs listed last time."""
import sys, os
sys.path.insert(0, os.getcwd())
import src.ats as A

def make_site(n_new, n_old=280):
    posts = [{"title": f"New {i}", "externalPath": f"/job/X/New-{i}_N{i}", "postedOn": "Posted Today"} for i in range(n_new)]
    posts += [{"title": f"Old {i}", "externalPath": f"/job/X/Old-{i}_O{i}", "postedOn": "Posted 5 Days Ago"} for i in range(n_old)]
    calls = []
    def fake(url, body=None, use_proxy=False):
        calls.append(body["offset"])
        page = posts[body["offset"]: body["offset"] + 20]
        return {"total": len(posts), "jobPostings": page} if body["offset"] == 0 else {"jobPostings": page}
    return posts, calls, fake

A.time = __import__("time")
# run 1: nothing known -> lists everything
posts, calls, fake = make_site(0); A.http_json = fake
import time; time.sleep = lambda s: None
jobs = A.workday("acme.wd1/Ext", False)
print("run1 listed", len(jobs), "pages", len(calls))
known = {j["jobId"] for j in jobs}
# run 2: 7 new jobs on top
posts, calls, fake = make_site(7); A.http_json = fake
jobs2 = A.workday("acme.wd1/Ext", False, known=known)
new = [j for j in jobs2 if j["jobId"] not in known]
print("run2 listed", len(jobs2), "pages", len(calls), "new found", len(new))
assert len(new) == 7 and len(calls) <= 4
# run 3: 45 new (more than 2 pages) -> still finds all
posts, calls, fake = make_site(45); A.http_json = fake
jobs3 = A.workday("acme.wd1/Ext", False, known=known)
print("run3 pages", len(calls), "new found", len([j for j in jobs3 if j["jobId"] not in known]))
assert len([j for j in jobs3 if j["jobId"] not in known]) == 45
print("OK")
