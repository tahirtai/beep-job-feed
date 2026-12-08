# job-feed-starter (Beep Engineering Backend Track)

A small Python job feed and FastAPI service that processes `data/jobs.json` (325 fictional posts) into a deduplicated, normalized job feed.

## Setup

```powershell
py -m pip install -r requirements.txt
```

## Run Tests

```powershell
py -m pytest -q
```

## Run the API

```powershell
py -m uvicorn app:app --reload
```

The API runs locally at `http://127.0.0.1:8000`.

## API Endpoints

- `GET /health` — Service health check (`{"status": "ok"}`)
- `GET /jobs` — Returns fresher-friendly jobs by default.
- `GET /jobs?city=Pune` — Filters jobs by city.
- `GET /jobs?q=analyst` — Searches jobs by role.
- `GET /jobs?city=Pune&q=analyst&fresher_only=true` — Filters jobs by city and role, returning fresher-friendly jobs.

Interactive API documentation: `http://127.0.0.1:8000/docs`