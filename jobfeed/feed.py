"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    if not city:
        return ""
    c = " ".join(str(city).strip().split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = str(experience).lower()
    if "fresher" in e or re.search(r"\bintern(ship|s)?\b", e):
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        company = " ".join(str(j.get("company") or "").strip().lower().split())
        title = " ".join(str(j.get("title") or "").strip().lower().split())
        city = normalize_city(j.get("city") or "").lower()
        k = (company, title, city)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    eligible = [j for j in jobs if is_fresher(j)]
    return [dict(j, city=normalize_city(j.get("city") or "")) for j in dedupe(eligible)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter, deduplicate, normalize cities, and sort jobs newest first."""
    candidates = [j for j in jobs if is_fresher(j)] if fresher_only else list(jobs)
    results = [dict(j, city=normalize_city(j.get("city") or "")) for j in dedupe(candidates)]

    if city and str(city).strip():
        target_city = normalize_city(city)
        results = [j for j in results if j["city"] == target_city]

    if role_contains and str(role_contains).strip():
        needle = str(role_contains).strip().lower()
        results = [j for j in results if needle in str(j.get("title") or "").lower()]

    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)
