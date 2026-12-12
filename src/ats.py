"""Fetch and normalize jobs from public ATS job-board APIs.

Pure standard library so it can be tested without the Apify SDK.
Every source here is the ATS's own public job-board API, the same one
company career pages use to show their openings.
"""
from __future__ import annotations

import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Callable

UA = "Mozilla/5.0 (compatible; ats-jobs-monitor/1.0)"
TIMEOUT = 40


class NotFound(Exception):
    pass


def http_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            raise NotFound(url) from e
        raise


_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"[ \t\r\f\v]+")


def strip_html(s: str | None) -> str:
    if not s:
        return ""
    s = html.unescape(s)  # greenhouse double-escapes
    s = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</h\d>|</div>", "\n", s)
    s = _TAG.sub("", s)
    s = html.unescape(s)
    s = _WS.sub(" ", s)
    s = re.sub(r"\n\s*\n+", "\n\n", s)
    return s.strip()


def _remote_guess(*parts) -> bool:
    text = " ".join(p for p in parts if isinstance(p, str)).lower()
    return "remote" in text


def _pretty(name: str) -> str:
    if name and name == name.lower() and " " not in name:
        return re.sub(r"[-_]+", " ", name).title()
    return name


def _iso(v):
    if not v or not isinstance(v, str):
        return v or None
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2})\s*UTC$", v.strip())
    if m:
        return f"{m.group(1)}T{m.group(2)}Z"
    return v


def _job(company, ats, slug, jid, title, **kw):
    company = _pretty(company)
    d = {
        "company": company,
        "ats": ats,
        "boardSlug": slug,
        "jobId": str(jid),
        "title": (title or "").strip(),
        "department": kw.get("department") or None,
        "team": kw.get("team") or None,
        "location": kw.get("location") or None,
        "country": kw.get("country") or None,
        "remote": bool(kw.get("remote")),
        "employmentType": kw.get("employmentType") or None,
        "postedAt": _iso(kw.get("postedAt")),
        "updatedAt": kw.get("updatedAt") or None,
        "salary": kw.get("salary") or None,
        "url": kw.get("url") or None,
        "applyUrl": kw.get("applyUrl") or kw.get("url") or None,
        "descriptionText": kw.get("description") or None,
    }
    return d


# ---------------------------------------------------------------- Greenhouse
def greenhouse(slug: str, details: bool):
    base = f"https://boards-api.greenhouse.io/v1/boards/{urllib.parse.quote(slug)}"
    try:
        company = http_json(base).get("name") or slug
    except NotFound:
        raise
    except Exception:
        company = slug
    data = http_json(base + "/jobs" + ("?content=true" if details else ""))
    out = []
    for j in data.get("jobs", []):
        loc = (j.get("location") or {}).get("name")
        depts = ", ".join(d.get("name", "") for d in j.get("departments") or []) or None
        out.append(_job(
            company, "greenhouse", slug, j.get("id"), j.get("title"),
            department=depts, location=loc, remote=_remote_guess(loc, j.get("title")),
            postedAt=j.get("first_published"), updatedAt=j.get("updated_at"),
            url=j.get("absolute_url"),
            description=strip_html(j.get("content")) if details else None,
        ))
    return out


# --------------------------------------------------------------------- Lever
def lever(slug: str, details: bool):
    out = []
    us_empty = False
    for region in ("api.lever.co", "api.eu.lever.co"):
        try:
            data = http_json(f"https://{region}/v0/postings/{urllib.parse.quote(slug)}?mode=json")
        except NotFound:
            continue
        if not isinstance(data, list):
            continue
        if not data and region == "api.lever.co":
            # an empty US board can mean the company is on the EU instance
            us_empty = True
            continue
        for j in data:
            c = j.get("categories") or {}
            sal = j.get("salaryRange")
            if sal and sal.get("min") is not None:
                sal = f"{sal.get('min')}-{sal.get('max')} {sal.get('currency') or ''} {sal.get('interval') or ''}".strip()
            else:
                sal = None
            desc = None
            if details:
                parts = [j.get("descriptionPlain") or ""]
                for l in j.get("lists") or []:
                    parts.append((l.get("text") or "") + "\n" + strip_html(l.get("content")))
                parts.append(j.get("additionalPlain") or "")
                desc = "\n\n".join(p.strip() for p in parts if p and p.strip())
            created = j.get("createdAt")
            out.append(_job(
                slug, "lever", slug, j.get("id"), j.get("text"),
                department=c.get("department"), team=c.get("team"), location=c.get("location"),
                country=j.get("country"),
                remote=(j.get("workplaceType") == "remote") or _remote_guess(c.get("location")),
                employmentType=c.get("commitment"),
                postedAt=_ms_to_iso(created), salary=sal,
                url=j.get("hostedUrl"), applyUrl=j.get("applyUrl"), description=desc,
            ))
        return out
    if us_empty:
        return []
    raise NotFound(slug)


def _ms_to_iso(ms):
    if not isinstance(ms, (int, float)):
        return None
    import datetime as dt
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).isoformat().replace("+00:00", "Z")


# --------------------------------------------------------------------- Ashby
def ashby(slug: str, details: bool):
    data = http_json(f"https://api.ashbyhq.com/posting-api/job-board/{urllib.parse.quote(slug)}?includeCompensation=true")
    if data is None or "jobs" not in data:
        raise NotFound(slug)
    out = []
    for j in data.get("jobs", []):
        if j.get("isListed") is False:
            continue
        comp = j.get("compensation") or {}
        sal = comp.get("compensationTierSummary") or comp.get("scrapeableCompensationSalarySummary")
        addr = ((j.get("address") or {}).get("postalAddress") or {})
        out.append(_job(
            slug, "ashby", slug, j.get("id"), j.get("title"),
            department=j.get("department"), team=j.get("team"), location=j.get("location"),
            country=addr.get("addressCountry"),
            remote=bool(j.get("isRemote")) or j.get("workplaceType") == "Remote",
            employmentType=j.get("employmentType"), postedAt=j.get("publishedAt"),
            salary=sal, url=j.get("jobUrl"), applyUrl=j.get("applyUrl"),
            description=(j.get("descriptionPlain") or strip_html(j.get("descriptionHtml"))) if details else None,
        ))
    return out


# ------------------------------------------------------------------ Workable
def workable(slug: str, details: bool):
    data = http_json(f"https://apply.workable.com/api/v1/widget/accounts/{urllib.parse.quote(slug)}?details={'true' if details else 'false'}")
    company = data.get("name") or slug
    out = []
    for j in data.get("jobs", []):
        loc = ", ".join(x for x in [j.get("city"), j.get("state"), j.get("country")] if x) or None
        out.append(_job(
            company, "workable", slug, j.get("shortcode"), j.get("title"),
            department=j.get("department"), location=loc, country=j.get("country"),
            remote=bool(j.get("telecommuting")), employmentType=j.get("employment_type"),
            postedAt=j.get("published_on") or j.get("created_at"),
            url=j.get("url") or j.get("shortlink"), applyUrl=j.get("application_url"),
            description=strip_html(j.get("description")) if details else None,
        ))
    return out


# ------------------------------------------------------------ SmartRecruiters
def smartrecruiters(slug: str, details: bool, limit: int | None = None):
    out, offset = [], 0
    while True:
        data = http_json(f"https://api.smartrecruiters.com/v1/companies/{urllib.parse.quote(slug)}/postings?limit=100&offset={offset}")
        content = data.get("content") or []
        if offset == 0 and not content and not data.get("totalFound"):
            raise NotFound(slug)
        for j in content:
            loc = j.get("location") or {}
            locs = loc.get("fullLocation") or ", ".join(x for x in [loc.get("city"), loc.get("region"), loc.get("country")] if x)
            desc = None
            if details and j.get("ref"):
                try:
                    d = http_json(j["ref"])
                    sec = (d.get("jobAd") or {}).get("sections") or {}
                    desc = "\n\n".join(strip_html((sec.get(k) or {}).get("text")) for k in ("companyDescription", "jobDescription", "qualifications", "additionalInformation") if (sec.get(k) or {}).get("text"))
                except Exception:
                    desc = None
            out.append(_job(
                (j.get("company") or {}).get("name") or slug, "smartrecruiters", slug, j.get("id"), j.get("name"),
                department=(j.get("department") or {}).get("label"), location=locs or None,
                country=(loc.get("country") or "").upper() or None,
                remote=bool(loc.get("remote")), employmentType=(j.get("typeOfEmployment") or {}).get("label"),
                postedAt=j.get("releasedDate"),
                url=f"https://jobs.smartrecruiters.com/{slug}/{j.get('id')}",
                description=desc,
            ))
            if limit and len(out) >= limit:
                return out
        offset += len(content)
        if not content or offset >= (data.get("totalFound") or 0):
            return out


# ------------------------------------------------------------------ Recruitee
def recruitee(slug: str, details: bool):
    data = http_json(f"https://{urllib.parse.quote(slug)}.recruitee.com/api/offers/")
    out = []
    for j in data.get("offers", []):
        sal = j.get("salary") or {}
        sal_s = None
        if sal.get("min") or sal.get("max"):
            sal_s = f"{sal.get('min') or ''}-{sal.get('max') or ''} {sal.get('currency') or ''} {sal.get('period') or ''}".strip()
        out.append(_job(
            j.get("company_name") or slug, "recruitee", slug, j.get("id"), j.get("title"),
            department=j.get("department"), location=j.get("location"), country=j.get("country"),
            remote=bool(j.get("remote")), employmentType=j.get("employment_type_code"),
            postedAt=j.get("published_at") or j.get("created_at"), salary=sal_s,
            url=j.get("careers_url"), applyUrl=j.get("careers_apply_url"),
            description=(strip_html(j.get("description")) + "\n\n" + strip_html(j.get("requirements"))).strip() if details else None,
        ))
    return out


FETCHERS: dict[str, Callable] = {
    "greenhouse": greenhouse,
    "lever": lever,
    "ashby": ashby,
    "workable": workable,
    "smartrecruiters": smartrecruiters,
    "recruitee": recruitee,
}

# URL patterns -> (ats, slug group)
URL_PATTERNS = [
    ("greenhouse", re.compile(r"(?:boards|job-boards)(?:\.eu)?\.greenhouse\.io/(?:embed/job_board\?for=)?([A-Za-z0-9_-]+)")),
    ("greenhouse", re.compile(r"boards-api\.greenhouse\.io/v1/boards/([A-Za-z0-9_-]+)")),
    ("greenhouse", re.compile(r"[?&]for=([A-Za-z0-9_-]+)")),
    ("lever", re.compile(r"jobs(?:\.eu)?\.lever\.co/([A-Za-z0-9_.-]+)")),
    ("ashby", re.compile(r"jobs\.ashbyhq\.com/([A-Za-z0-9_.%-]+)")),
    ("workable", re.compile(r"apply\.workable\.com/([A-Za-z0-9_-]+)")),
    ("workable", re.compile(r"([A-Za-z0-9_-]+)\.workable\.com")),
    ("smartrecruiters", re.compile(r"(?:jobs|careers)\.smartrecruiters\.com/([A-Za-z0-9_-]+)")),
    ("recruitee", re.compile(r"([A-Za-z0-9_-]+)\.recruitee\.com")),
]


def parse_target(raw: str):
    """Return (ats or None, slug). Accepts URLs, 'ats:slug' or a bare slug."""
    s = raw.strip()
    if not s:
        return None, ""
    m = re.match(r"^(greenhouse|lever|ashby|workable|smartrecruiters|recruitee)\s*[:/]\s*(.+)$", s, re.I)
    if m:
        return m.group(1).lower(), m.group(2).strip().strip("/")
    for ats, pat in URL_PATTERNS:
        mm = pat.search(s)
        if mm and mm.group(1).lower() not in ("www", "apply", "jobs", "careers", "api"):
            return ats, urllib.parse.unquote(mm.group(1))
    if "/" in s or "." in s:
        # a company website or unknown URL: use the main domain word as slug guess
        host = urllib.parse.urlparse(s if "://" in s else "https://" + s).hostname or s
        parts = [p for p in host.split(".") if p not in ("www", "careers", "jobs", "com", "io", "co", "ai", "org", "net")]
        return None, (parts[0] if parts else host)
    return None, s


DETECT_ORDER = ["greenhouse", "lever", "ashby", "workable", "recruitee", "smartrecruiters"]


def fetch_company(raw: str, details: bool, ats_hint: str | None = None):
    """Return (ats, slug, jobs). Raises NotFound if no board is found."""
    ats, slug = parse_target(raw)
    if ats_hint and not ats:
        ats = ats_hint
    if ats:
        return ats, slug, FETCHERS[ats](slug, details)
    tried = []
    for name in DETECT_ORDER:
        for cand in dict.fromkeys([slug, slug.lower(), slug.replace(" ", ""), slug.replace(" ", "-").lower()]):
            try:
                jobs = FETCHERS[name](cand, details)
            except NotFound:
                tried.append(f"{name}:{cand}")
                continue
            except Exception:
                tried.append(f"{name}:{cand}")
                continue
            if jobs:
                return name, cand, jobs
            tried.append(f"{name}:{cand} (empty)")
    raise NotFound(f"no public job board found for '{raw}' (tried {', '.join(tried[:12])})")


def matches(job: dict, keywords, exclude, locations, remote_only, departments) -> bool:
    title = (job.get("title") or "").lower()
    if keywords and not any(k in title for k in keywords):
        return False
    if exclude and any(k in title for k in exclude):
        return False
    if remote_only and not job.get("remote"):
        return False
    if locations:
        hay = " ".join(str(job.get(k) or "") for k in ("location", "country")).lower()
        if not any(l in hay for l in locations) and not (job.get("remote") and "remote" in locations):
            return False
    if departments:
        hay = " ".join(str(job.get(k) or "") for k in ("department", "team")).lower()
        if not any(d in hay for d in departments):
            return False
    return True
