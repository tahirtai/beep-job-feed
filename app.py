from pathlib import Path

from fastapi import FastAPI

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)

app = FastAPI(title="Beep Job Feed")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
