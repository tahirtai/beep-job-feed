# job-feed-starter (Beep Engineering Backend Track)

A small Python job feed and FastAPI service that cleans `data/jobs.json` (325 fictional posts) into a deduplicated, normalized job feed.

## Setup

```bash
pip install -r requirements.txt
```

## Run Tests

```bash
python -m pytest -q
```

## Run the API

```bash
uvicorn app:app --reload
```

Endpoints:
- `GET /health` — service health check (`{"status": "ok"}`)
- `GET /jobs?city=Pune&q=analyst&fresher_only=true` — returns matching jobs sorted newest first by `posted_on`
