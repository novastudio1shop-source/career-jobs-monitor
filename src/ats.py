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


# Proxy URLs (Apify Proxy sessions) set by main.py on the platform. Only sources that
# rate-limit shared cloud IPs (Workday) use them; everything else goes direct.
PROXIES: list[str] = []
_proxy_pos = [0]
LOG = lambda msg: None  # main.py points this at Actor.log.info
WORKDAY_TOTALS: dict[str, int] = {}  # site -> postings Workday reports (for the run summary)
STATS = {"retries": 0}


def _opener(use_proxy: bool):
    if use_proxy and PROXIES:
        p = PROXIES[_proxy_pos[0] % len(PROXIES)]
        return urllib.request.build_opener(urllib.request.ProxyHandler({"http": p, "https": p}))
    return urllib.request.build_opener()


def http_json(url: str, body: dict | None = None, use_proxy: bool = False):
    import time
    headers = {"User-Agent": UA, "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    tries = 8 if (use_proxy and PROXIES) else 5
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, headers=headers)
        try:
            with _opener(use_proxy).open(req, timeout=TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                raise NotFound(url) from e
            if (e.code in (429, 503) or (e.code == 502 and use_proxy and PROXIES)) and attempt < tries - 1:
                STATS["retries"] += 1
                if STATS["retries"] in (1, 10, 50, 200):
                    LOG(f"HTTP {e.code} from {urllib.parse.urlparse(url).hostname} (retry #{STATS['retries']}, proxy={'on' if use_proxy and PROXIES else 'off'})")
                if use_proxy and PROXIES:
                    _proxy_pos[0] += 1  # switch to another proxy IP
                    time.sleep(1 + attempt)
                    continue
                # no proxy: honor Retry-After, else back off 2, 4, 8, 16 s
                try:
                    wait = float(e.headers.get("Retry-After") or 0)
                except (TypeError, ValueError):
                    wait = 0
                time.sleep(min(max(wait, 2 ** (attempt + 1)), 30))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == 0:
                LOG(f"network error on {urllib.parse.urlparse(url).hostname}: {e!r}")
            if use_proxy and PROXIES and attempt < tries - 1:
                _proxy_pos[0] += 1
                continue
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
            # Ashby sets isRemote=true on Hybrid jobs too, so trust workplaceType when present.
            remote=(j.get("workplaceType") == "Remote") if j.get("workplaceType")
            else (bool(j.get("isRemote")) or _remote_guess(j.get("location"))),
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


# ------------------------------------------------------------------- Workday
_WD_REL = re.compile(r"(\d+)\+?\s*days?\s*ago", re.I)


def _wd_posted(text):
    """'Posted Today' / 'Posted Yesterday' / 'Posted 3 Days Ago' / 'Posted 30+ Days Ago' -> ISO date."""
    import datetime as dt
    if not text:
        return None
    t = text.lower()
    today = dt.datetime.now(dt.timezone.utc).date()
    if "today" in t:
        d = today
    elif "yesterday" in t:
        d = today - dt.timedelta(days=1)
    else:
        m = _WD_REL.search(t)
        if not m:
            return None
        d = today - dt.timedelta(days=int(m.group(1)))
    return d.isoformat() + "T00:00:00Z"


def _wd_split(slug: str):
    """'nvidia.wd5/NVIDIAExternalCareerSite' -> ('nvidia', 'wd5', 'NVIDIAExternalCareerSite')."""
    m = re.match(r"^([A-Za-z0-9-]+)\.(wd\d+)/([A-Za-z0-9_-]+)$", slug.strip())
    if not m:
        raise NotFound(f"workday board must look like tenant.wd5/SiteName, got '{slug}'")
    return m.group(1), m.group(2), m.group(3)


WORKDAY_SECONDS = 240  # time budget per Workday site; newest jobs come first, so a cut-off loses only old ones


class WorkdayRefused(Exception):
    """Workday answered 429/403 to our very first request (it limits traffic from cloud servers)."""


def workday(slug: str, details: bool, limit: int | None = None, search: list[str] | None = None,
            known: set | None = None):
    """List a Workday site's jobs (newest first). `search` uses Workday's own search
    (one query per keyword, merged) so big sites don't need all 2,000 postings fetched.
    `known`: job ids listed on an earlier monitor run. Workday lists newest first, so after
    3 pages in a row with nothing new we stop paging (saves proxy traffic and run time)."""
    import time
    tenant, wd, site = _wd_split(slug)
    host = f"https://{tenant}.{wd}.myworkdayjobs.com"
    api = f"{host}/wday/cxs/{tenant}/{site}"
    cap = min(limit or 2000, 2000)
    deadline = time.monotonic() + WORKDAY_SECONDS
    seen_paths: dict[str, dict] = {}
    for q in (search or [""]):
        offset, total, got, old_pages = 0, None, 0, 0
        while got < cap:
            if time.monotonic() > deadline:
                LOG(f"workday {slug}: time budget reached after {len(seen_paths)} jobs; the rest (older ones) comes next run")
                break
            try:
                data = http_json(api + "/jobs", {"limit": 20, "offset": offset, "searchText": q, "appliedFacets": {}})
            except urllib.error.HTTPError as e:
                if offset == 0 and not seen_paths and e.code in (400, 401, 403, 422, 500):
                    raise NotFound(slug) from e
                if e.code in (429, 403):
                    if not seen_paths:
                        raise WorkdayRefused(f"workday {slug}: Workday refused requests from this server (HTTP {e.code}). "
                                             "Nothing was charged for this site; try again later.") from e
                    LOG(f"workday {slug}: Workday refused more requests (HTTP {e.code}) after {len(seen_paths)} jobs; "
                        "keeping those, the rest comes next run")
                    break
                raise
            page = data.get("jobPostings") or []
            if total is None:
                total = data.get("total") or 0  # Workday only fills 'total' on the first page
                if not q:
                    WORKDAY_TOTALS[slug] = total
                LOG(f"workday {slug}: {total} postings" + (f" matching '{q}'" if q else ""))
            for p in page:
                seen_paths.setdefault(p.get("externalPath") or p.get("title"), p)
            if known:
                ids = [(p.get("externalPath") or "").rsplit("/", 1)[-1] for p in page]
                old_pages = old_pages + 1 if ids and all(i in known for i in ids) else 0
                if old_pages >= 3:
                    LOG(f"workday {slug}: reached jobs listed on the last run after {offset + 20} postings; stopping early")
                    break
            got += len(page)
            offset += 20
            if offset % 400 == 0:
                LOG(f"workday {slug}: {offset} listed so far")
            if not page or offset >= total:
                break
            time.sleep(0.5)  # be gentle with Workday
        if time.monotonic() > deadline:
            break
    postings = list(seen_paths.values())[:cap if not search else None]

    out = []
    for p in postings:
        path = p.get("externalPath") or ""
        # the last path segment (e.g. 'Senior-Engineer_JR2024421') is unique per posting;
        # bulletFields is not always the requisition id on every Workday site
        jid = path.rsplit("/", 1)[-1] or ((p.get("bulletFields") or [None])[0]) or p.get("title")
        loc = p.get("locationsText")
        out.append(_job(
            tenant, "workday", slug, jid, p.get("title"),
            location=loc, remote=_remote_guess(loc, p.get("title")),
            postedAt=_wd_posted(p.get("postedOn")),
            url=f"{host}/{site}{path}" if path else host,
        ))
    return out


def workday_enrich(jobs: list[dict]) -> int:
    """Add description, exact posting date, country and time type to Workday jobs.

    Workday rate-limits detail requests, so this runs only for the jobs that are
    actually being saved (after filters and 'only new' mode). Returns how many got details.
    """
    from concurrent.futures import ThreadPoolExecutor

    def one(j):
        tenant, wd, site = _wd_split(j["boardSlug"])
        host = f"https://{tenant}.{wd}.myworkdayjobs.com"
        prefix = f"{host}/{site}"
        url = j.get("url") or ""
        if not url.startswith(prefix + "/job/"):
            return False
        try:
            d = http_json(f"{host}/wday/cxs/{tenant}/{site}{url[len(prefix):]}").get("jobPostingInfo") or {}
        except Exception:
            return False
        if not d:
            return False
        j["descriptionText"] = strip_html(d.get("jobDescription")) or None
        if d.get("startDate"):
            j["postedAt"] = d["startDate"] + "T00:00:00Z"
        j["country"] = ((d.get("jobRequisitionLocation") or {}).get("country") or {}).get("alpha2Code") or j.get("country")
        j["employmentType"] = d.get("timeType") or j.get("employmentType")
        if d.get("remoteType") and "remote" in str(d["remoteType"]).lower():
            j["remote"] = True
        return True

    with ThreadPoolExecutor(2) as ex:
        return sum(ex.map(one, jobs))


# ------------------------------------------------------------------- Personio
def personio(slug: str, details: bool):
    import xml.etree.ElementTree as ET
    raw = None
    for tld in ("de", "com"):
        url = f"https://{urllib.parse.quote(slug)}.jobs.personio.{tld}/xml"
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/xml"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                raw = r.read()
                base = f"https://{slug}.jobs.personio.{tld}"
                break
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                continue
            raise
    if raw is None:
        raise NotFound(slug)
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as e:
        raise NotFound(slug) from e
    if root.tag != "workzag-jobs":
        raise NotFound(slug)
    out = []
    for p in root.findall("position"):
        g = lambda k: (p.findtext(k) or "").strip() or None
        offices = [g("office")] + [(o.text or "").strip() for o in p.findall("additionalOffices/office")]
        loc = ", ".join(o for o in offices if o) or None
        desc = None
        if details:
            parts = []
            for jd in p.findall("jobDescriptions/jobDescription"):
                name, val = (jd.findtext("name") or "").strip(), strip_html(jd.findtext("value"))
                if val:
                    parts.append((name + "\n" if name else "") + val)
            desc = "\n\n".join(parts) or None
        jid = g("id")
        out.append(_job(
            g("subcompany") or slug, "personio", slug, jid, g("name"),
            department=g("department"), team=g("recruitingCategory"), location=loc,
            remote=_remote_guess(loc, g("name")),
            employmentType=", ".join(x for x in [g("employmentType"), g("schedule")] if x) or None,
            postedAt=g("createdAt"),
            url=f"{base}/job/{jid}", applyUrl=g("applyUrl") or f"{base}/job/{jid}",
            description=desc,
        ))
    return out


FETCHERS: dict[str, Callable] = {
    "greenhouse": greenhouse,
    "lever": lever,
    "ashby": ashby,
    "workable": workable,
    "smartrecruiters": smartrecruiters,
    "recruitee": recruitee,
    "workday": workday,
    "personio": personio,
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
    ("personio", re.compile(r"([A-Za-z0-9_-]+)\.jobs\.personio\.(?:de|com)")),
]

# Workday needs tenant + data center + site name, e.g.
# https://nvidia.wd5.myworkdayjobs.com/en-US/NVIDIAExternalCareerSite
_WD_URL = re.compile(r"([A-Za-z0-9-]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([A-Za-z0-9_-]+)")
_WD_SITE_URL = re.compile(r"(wd\d+)\.myworkdaysite\.com/(?:[a-z]{2}-[A-Z]{2}/)?recruiting/([A-Za-z0-9-]+)/([A-Za-z0-9_-]+)")


def parse_target(raw: str):
    """Return (ats or None, slug). Accepts URLs, 'ats:slug' or a bare slug."""
    s = raw.strip()
    if not s:
        return None, ""
    m = re.match(r"^(greenhouse|lever|ashby|workable|smartrecruiters|recruitee|workday|personio)\s*[:/]\s*(.+)$", s, re.I)
    if m:
        return m.group(1).lower(), m.group(2).strip().strip("/")
    mw = re.search(r"([A-Za-z0-9-]+)\.(wd\d+)\.myworkdayjobs\.com/wday/cxs/[A-Za-z0-9-]+/([A-Za-z0-9_-]+)", s)
    if mw:
        return "workday", f"{mw.group(1).lower()}.{mw.group(2)}/{mw.group(3)}"
    mw = _WD_URL.search(s)
    if mw and mw.group(3).lower() not in ("wday",):
        return "workday", f"{mw.group(1).lower()}.{mw.group(2)}/{mw.group(3)}"
    mw = _WD_SITE_URL.search(s)
    if mw:
        return "workday", f"{mw.group(2).lower()}.{mw.group(1)}/{mw.group(3)}"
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


# Well-known companies whose plain name finds a different, smaller company first.
# Checked by hand: board name and job links belong to the company named on the left.
KNOWN_BOARDS = {
    "gong": ("greenhouse", "gongio"),  # plain "gong" hits an unrelated "GONG" board on Recruitee
    "postman": ("workday", "postman.wd108/careers"),  # linked from postman.com/company/careers
}

DETECT_ORDER = ["greenhouse", "lever", "ashby", "workable", "recruitee", "personio", "smartrecruiters"]


def fetch_company(raw: str, details: bool, ats_hint: str | None = None,
                  workday_limit: int | None = None, workday_search: list[str] | None = None,
                  workday_known: set | None = None):
    """Return (ats, slug, jobs). Raises NotFound if no board is found."""
    ats, slug = parse_target(raw)
    if ats_hint and not ats:
        ats = ats_hint
    if not ats and slug.strip().lower() in KNOWN_BOARDS:
        ats, slug = KNOWN_BOARDS[slug.strip().lower()]
    if ats == "workday":
        return ats, slug, workday(slug, details, limit=workday_limit, search=workday_search, known=workday_known)
    if ats:
        return ats, slug, FETCHERS[ats](slug, details)
    # A plain name can exist on several systems (e.g. "ramp": a 1-job "RAMP" board on Greenhouse
    # and Ramp's real board on Ashby). Check every system and keep the board with the most jobs.
    tried, found = [], []
    for name in DETECT_ORDER:
        for cand in dict.fromkeys([slug, slug.lower(), slug.replace(" ", ""), slug.replace(" ", "-").lower()]):
            try:
                jobs = FETCHERS[name](cand, details)
            except Exception:
                tried.append(f"{name}:{cand}")
                continue
            if jobs:
                found.append((len(jobs), -DETECT_ORDER.index(name), name, cand, jobs))
                break
            tried.append(f"{name}:{cand} (empty)")
    if found:
        _, _, name, cand, jobs = max(found, key=lambda f: (f[0], f[1]))
        return name, cand, jobs
    # Second pass: common board-name variants (e.g. HubSpot's Greenhouse board is "hubspotjobs").
    base = slug.replace(" ", "").lower()
    for name in ("greenhouse", "lever", "ashby"):
        for cand in (base + "jobs", base + "careers", base + "hq", base + "inc", base + "io"):
            try:
                jobs = FETCHERS[name](cand, details)
            except Exception:
                continue
            if jobs:
                return name, cand, jobs
    raise NotFound(f"no public job board found for '{raw}' (tried {', '.join(tried[:12])}; "
                   f"also {base}jobs/careers/hq/inc/io on greenhouse, lever, ashby)")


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
