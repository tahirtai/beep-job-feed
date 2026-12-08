from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)

app = FastAPI(title="Beep Job Feed")

HOMEPAGE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Beep Job Feed — Fresher Job Discovery API</title>
  <style>
    :root {
      --bg: #f8fafc;
      --surface: #ffffff;
      --text: #0f172a;
      --muted: #475569;
      --border: #e2e8f0;
      --accent: #2563eb;
      --accent-soft: #eff6ff;
      --accent-border: #bfdbfe;
      --ok-bg: #ecfdf5;
      --ok-text: #065f46;
      --ok-dot: #10b981;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      background-color: var(--bg);
      color: var(--text);
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }

    .container {
      max-width: 960px;
      margin: 0 auto;
      padding: 0 1.25rem;
    }

    header {
      background: var(--surface);
      border-bottom: 1px solid var(--border);
    }

    .header-inner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      padding: 1rem 0;
      flex-wrap: wrap;
    }

    .brand {
      display: inline-flex;
      align-items: center;
      gap: 0.625rem;
      font-weight: 700;
      font-size: 1.05rem;
      color: var(--text);
      text-decoration: none;
    }

    .brand-mark {
      width: 28px;
      height: 28px;
      border-radius: 7px;
      background: var(--accent);
      color: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 0.9rem;
      font-weight: 700;
    }

    .status-badge {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      padding: 0.3rem 0.75rem;
      border-radius: 9999px;
      background: var(--ok-bg);
      color: var(--ok-text);
      font-size: 0.82rem;
      font-weight: 600;
    }

    .status-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--ok-dot);
    }

    main {
      padding: 2.5rem 0 3.5rem;
    }

    .hero {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 2.25rem 2rem;
      margin-bottom: 1.5rem;
    }

    .hero h1 {
      font-size: clamp(1.75rem, 3.5vw, 2.35rem);
      line-height: 1.2;
      letter-spacing: -0.02em;
      margin-bottom: 0.75rem;
    }

    .hero p {
      color: var(--muted);
      font-size: 1.05rem;
      max-width: 640px;
      margin-bottom: 1.35rem;
    }

    .tech-badges {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
    }

    .tech-badge {
      background: var(--accent-soft);
      color: var(--accent);
      border: 1px solid var(--accent-border);
      border-radius: 6px;
      padding: 0.28rem 0.7rem;
      font-size: 0.82rem;
      font-weight: 600;
    }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 1rem;
      margin-bottom: 1.5rem;
    }

    .stat-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.25rem 1.5rem;
    }

    .stat-label {
      font-size: 0.82rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      font-weight: 600;
      margin-bottom: 0.25rem;
    }

    .stat-value {
      font-size: 1.35rem;
      font-weight: 700;
      color: var(--text);
    }

    .stat-sub {
      font-size: 0.88rem;
      color: var(--muted);
      margin-top: 0.2rem;
    }

    .section-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.75rem;
      margin-bottom: 1.5rem;
    }

    .section-card h2 {
      font-size: 1.2rem;
      margin-bottom: 0.35rem;
      letter-spacing: -0.01em;
    }

    .section-lead {
      color: var(--muted);
      font-size: 0.95rem;
      margin-bottom: 1.25rem;
    }

    .features-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.85rem;
    }

    .feature-item {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.9rem 1rem;
    }

    .feature-item h3 {
      font-size: 0.95rem;
      font-weight: 600;
      margin-bottom: 0.2rem;
    }

    .feature-item p {
      font-size: 0.86rem;
      color: var(--muted);
    }

    .endpoints-list {
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
      margin-bottom: 1.35rem;
    }

    .endpoint-link {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      padding: 0.9rem 1rem;
      border: 1px solid var(--border);
      border-radius: 10px;
      text-decoration: none;
      color: var(--text);
      background: var(--bg);
      transition: border-color 0.15s ease, background-color 0.15s ease;
    }

    .endpoint-link:hover {
      border-color: var(--accent);
      background: var(--accent-soft);
    }

    .endpoint-path {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-weight: 600;
      font-size: 0.92rem;
      color: var(--accent);
    }

    .endpoint-desc {
      font-size: 0.9rem;
      color: var(--muted);
    }

    .try-box {
      background: #0f172a;
      color: #f8fafc;
      border-radius: 10px;
      padding: 1.15rem 1.25rem;
    }

    .try-box h3 {
      font-size: 0.95rem;
      font-weight: 600;
      margin-bottom: 0.35rem;
    }

    .try-box p {
      font-size: 0.86rem;
      color: #cbd5e1;
      margin-bottom: 0.7rem;
    }

    .example-link {
      display: inline-block;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.88rem;
      color: #93c5fd;
      background: rgba(255, 255, 255, 0.08);
      padding: 0.45rem 0.75rem;
      border-radius: 6px;
      text-decoration: none;
      word-break: break-all;
    }

    .example-link:hover {
      background: rgba(255, 255, 255, 0.14);
      text-decoration: underline;
    }

    footer {
      border-top: 1px solid var(--border);
      padding: 1.25rem 0 2rem;
      text-align: center;
      color: var(--muted);
      font-size: 0.85rem;
    }

    @media (max-width: 680px) {
      .hero {
        padding: 1.5rem 1.25rem;
      }

      .section-card {
        padding: 1.25rem;
      }

      .stats-grid,
      .features-grid {
        grid-template-columns: 1fr;
      }

      .endpoint-link {
        flex-direction: column;
        align-items: flex-start;
        gap: 0.25rem;
      }
    }
  </style>
</head>
<body>
  <header>
    <div class="container header-inner">
      <a class="brand" href="/">
        <span class="brand-mark">B</span>
        <span>Beep Job Feed</span>
      </a>
      <span class="status-badge">
        <span class="status-dot" aria-hidden="true"></span>
        API Operational
      </span>
    </div>
  </header>

  <main class="container">
    <section class="hero">
      <h1>Beep Job Feed</h1>
      <p>A Python-powered job feed with smarter filtering and fresher-focused job discovery.</p>
      <div class="tech-badges">
        <span class="tech-badge">Python</span>
        <span class="tech-badge">FastAPI</span>
        <span class="tech-badge">Pytest</span>
      </div>
    </section>

    <section class="stats-grid" aria-label="Project statistics">
      <div class="stat-card">
        <div class="stat-label">Original Dataset</div>
        <div class="stat-value">325 fictional job posts</div>
        <div class="stat-sub">Loaded from <code>data/jobs.json</code></div>
      </div>
      <div class="stat-card">
        <div class="stat-label">Test Suite</div>
        <div class="stat-value">12 tests (12/12 passing)</div>
        <div class="stat-sub">Verified with <code>py -m pytest -q</code></div>
      </div>
    </section>

    <section class="section-card">
      <h2>Project Overview</h2>
      <p class="section-lead">Core feed cleaning, normalization, and search capabilities implemented for the Beep Engineering assignment.</p>
      <div class="features-grid">
        <div class="feature-item">
          <h3>City normalization and alias handling</h3>
          <p>Maps city aliases such as Bangalore, Gurgaon, Delhi, and Navi Mumbai case-insensitively to canonical names.</p>
        </div>
        <div class="feature-item">
          <h3>Fresher-friendly job filtering</h3>
          <p>Filters eligible fresher roles (0–1 years) before deduplication so valid listings are never hidden behind senior posts.</p>
        </div>
        <div class="feature-item">
          <h3>Minimum experience detection</h3>
          <p>Parses ranges like <code>0-2 yrs</code> and <code>1-3 years</code> using the lowest accepted year count, plus Fresher and Internship tags.</p>
        </div>
        <div class="feature-item">
          <h3>Duplicate job removal</h3>
          <p>Deduplicates entries by normalized company, title, and city while ignoring tracking query parameters.</p>
        </div>
        <div class="feature-item">
          <h3>City-based job filtering</h3>
          <p>Supports optional city filtering using normalized city names and aliases.</p>
        </div>
        <div class="feature-item">
          <h3>Role-based job searching</h3>
          <p>Matches job titles with case-insensitive substring search via the <code>q</code> query parameter.</p>
        </div>
        <div class="feature-item">
          <h3>Newest-first job sorting</h3>
          <p>Orders matching job posts in descending order by their <code>posted_on</code> date.</p>
        </div>
        <div class="feature-item">
          <h3>REST API endpoints</h3>
          <p>Exposes JSON endpoints backed directly by <code>jobfeed.feed.search()</code> without mutating source data.</p>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>API Endpoints</h2>
      <p class="section-lead">Explore live JSON endpoints and interactive OpenAPI documentation.</p>
      <div class="endpoints-list">
        <a class="endpoint-link" href="/health">
          <span class="endpoint-path">/health</span>
          <span class="endpoint-desc">Health check.</span>
        </a>
        <a class="endpoint-link" href="/jobs">
          <span class="endpoint-path">/jobs</span>
          <span class="endpoint-desc">Fresher-friendly jobs.</span>
        </a>
        <a class="endpoint-link" href="/docs">
          <span class="endpoint-path">/docs</span>
          <span class="endpoint-desc">Interactive Swagger documentation.</span>
        </a>
      </div>

      <div class="try-box">
        <h3>Try the Job Search API</h3>
        <p>Filter fresher-friendly jobs by normalized city and role keyword, returned sorted newest first:</p>
        <a class="example-link" href="/jobs?city=Pune&q=analyst&fresher_only=true">/jobs?city=Pune&amp;q=analyst&amp;fresher_only=true</a>
      </div>
    </section>
  </main>

  <footer>
    <div class="container">Beep Engineering Hiring Assignment &mdash; Backend Track</div>
  </footer>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HOMEPAGE_HTML


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
