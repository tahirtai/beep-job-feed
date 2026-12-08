import copy
import importlib
from pathlib import Path

from fastapi.testclient import TestClient

import app as app_module
from jobfeed.feed import dedupe, fresher_feed, is_fresher, load, min_years, normalize_city, search


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def test_normalize_city_aliases_and_whitespace():
    assert normalize_city("bangalore") == "Bengaluru"
    assert normalize_city("  BANGALORE ") == "Bengaluru"
    assert normalize_city("Gurgaon") == "Gurugram"
    assert normalize_city("delhi") == "New Delhi"
    assert normalize_city("Navi   Mumbai") == "Mumbai"
    assert normalize_city("new delhi") == "New Delhi"
    assert normalize_city("") == ""


def test_experience_parsing_variants():
    assert min_years("Fresher") == 0
    assert min_years("Freshers welcome") == 0
    assert min_years("Internship") == 0
    assert min_years("0 to 1 year") == 0
    assert min_years("0-2 yrs") == 0
    assert min_years("1-3 years") == 1
    assert min_years("2+ years") == 2
    assert min_years("Internal lead 3-5 years") == 3
    assert min_years("") is None
    assert min_years(None) is None
    assert is_fresher({"experience": "0-2 yrs"}) is True
    assert is_fresher({"experience": "1-3 years"}) is True
    assert is_fresher({"experience": "2+ years"}) is False
    assert is_fresher({"experience": "Internal lead 3-5 years"}) is False


def test_dedupe_case_city_alias_and_url_rules():
    jobs = [
        {"company": "Acme Labs", "title": "Data Analyst", "city": "Delhi", "url": "https://x/1"},
        {"company": "ACME LABS", "title": "data analyst", "city": "New Delhi", "url": "https://x/1?utm_source=feed&ref=home"},
        {"company": "Beta Corp", "title": "Backend Engineer", "city": "Pune", "url": "https://x/1"},
    ]
    res = dedupe(jobs)
    assert len(res) == 2
    assert res[0]["company"] == "Acme Labs"
    assert res[1]["company"] == "Beta Corp"


def test_fresher_filtered_before_dedupe():
    jobs = [
        {
            "id": "EXP1",
            "company": "Lotus Health",
            "title": "Associate Product Manager",
            "city": "Pune",
            "experience": "2+ years",
            "posted_on": "2026-11-08",
            "url": "https://jobs.example.com/58",
        },
        {
            "id": "FR1",
            "company": "Lotus Health",
            "title": "Associate Product Manager",
            "city": "PUNE",
            "experience": "Fresher",
            "posted_on": "2026-11-20",
            "url": "https://jobs.example.com/125",
        },
    ]
    feed = fresher_feed(jobs)
    assert len(feed) == 1
    assert feed[0]["id"] == "FR1"
    assert feed[0]["city"] == "Pune"

    searched = search(jobs)
    assert len(searched) == 1
    assert searched[0]["id"] == "FR1"


def test_fresher_filtered_before_dedupe_on_real_dataset():
    jobs = load(DATA_FILE)
    results = search(jobs, city="Pune", role_contains="Associate Product Manager")
    ids = {j["id"] for j in results}
    # J058 (2+ years) appears before J125 (Fresher) for Lotus Health / APM / Pune
    assert "J125" in ids
    assert "J058" not in ids


def test_search_filters_sorting_and_fresher_only():
    jobs = [
        {"id": "1", "company": "A", "title": "Data Analyst", "city": "bangalore", "experience": "0-2 yrs", "posted_on": "2026-11-05"},
        {"id": "2", "company": "B", "title": "Senior Data Analyst", "city": "Bengaluru", "experience": "3-5 years", "posted_on": "2026-11-25"},
        {"id": "3", "company": "C", "title": "Junior Analyst", "city": "PUNE", "experience": "Fresher", "posted_on": "2026-11-18"},
        {"id": "4", "company": "D", "title": "Data Analyst", "city": "Bangalore", "experience": "1-3 years", "posted_on": "2026-11-20"},
    ]

    blr_analysts = search(jobs, city="Bangalore", role_contains="analyst")
    assert [j["id"] for j in blr_analysts] == ["4", "1"]
    assert all(j["city"] == "Bengaluru" for j in blr_analysts)

    all_blr_analysts = search(jobs, city="bangalore", role_contains="ANALYST", fresher_only=False)
    assert [j["id"] for j in all_blr_analysts] == ["2", "4", "1"]


def test_empty_input_and_immutability():
    assert dedupe([]) == []
    assert fresher_feed([]) == []
    assert search([]) == []

    original = [
        {"id": "1", "company": "Acme", "title": "Analyst", "city": "bangalore", "experience": "Fresher", "posted_on": "2026-11-01"},
        {"id": "2", "company": "Beta", "title": "Analyst", "city": "pune", "experience": "0-1 years", "posted_on": "2026-11-10"},
    ]
    snapshot = copy.deepcopy(original)

    _ = dedupe(original)
    _ = fresher_feed(original)
    res = search(original)

    assert original == snapshot
    assert [j["id"] for j in res] == ["2", "1"]
    assert res[0]["city"] == "Pune"
    assert res[1]["city"] == "Bengaluru"


def test_api_endpoints_and_query_params():
    client = TestClient(app_module.app)

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json() == {"status": "ok"}

    pune_analysts = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert pune_analysts.status_code == 200
    data = pune_analysts.json()
    assert len(data) > 0
    assert all(j["city"] == "Pune" for j in data)
    assert all("analyst" in j["title"].lower() for j in data)
    assert all(is_fresher(j) for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)

    fresher_default = client.get("/jobs", params={"city": "bangalore"}).json()
    with_experienced = client.get("/jobs", params={"city": "bangalore", "fresher_only": False}).json()
    assert len(with_experienced) > len(fresher_default)
    assert all(j["city"] == "Bengaluru" for j in with_experienced)


def test_dataset_path_works_from_different_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    reloaded = importlib.reload(app_module)
    assert reloaded.DATA_PATH == DATA_FILE
    assert len(reloaded.JOBS) == 325

    client = TestClient(reloaded.app)
    res = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert res.status_code == 200
    assert len(res.json()) > 0
