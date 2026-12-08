What broke:
- `normalize_city` matched `CITY_ALIASES` case-sensitively, missing `"Bangalore"` etc.
- `min_years` returned `nums[-1]` instead of `min(...)`, dropping `"0-2 yrs"` and `"1-3 years"` posts.
- `dedupe` keyed on raw `(company, title, city)`, missing case/alias duplicates, and `fresher_feed` deduped before fresher filtering (hiding valid fresher posts behind senior posts).
What changed:
- Fixed `normalize_city`, `min_years`, `dedupe`, and `fresher_feed` (filter fresher before dedupe) in `jobfeed/feed.py`, and added `search()` sorted newest first.
- Added FastAPI `app.py` (`/jobs`, `/health`) with file-relative `jobs.json` loading, `requirements.txt`, and `tests/test_search_and_api.py`.
Thrown away:
- Nothing removed; all original signatures, tests, and `data/jobs.json` are preserved.
