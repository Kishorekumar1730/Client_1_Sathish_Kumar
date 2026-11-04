"""Comprehensive integration tests verifying the AI Agent service mounted in the main backend."""

import pytest
from fastapi.testclient import TestClient

from app.db.models import Scheme
from main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_integrated_agent_sources_endpoints(client):
    """Verify /api/v1/agent/sources and /summary endpoints are active and correct."""
    res = client.get("/api/v1/agent/sources")
    assert res.status_code == 200
    sources = res.json()
    assert len(sources) >= 8
    source_ids = [s["source_id"] for s in sources]
    assert "myscheme" in source_ids
    assert "pmkisan" in source_ids
    assert "jansamarth" in source_ids

    res_summary = client.get("/api/v1/agent/sources/summary")
    assert res_summary.status_code == 200
    summary = res_summary.json()
    assert summary["total_sources"] >= 8
    assert summary["active_sources"] >= 8


def test_integrated_agent_database_contract(client):
    """Verify /api/v1/agent/database-contract confirms 30-column alignment and Zero Mutation guarantee."""
    res = client.get("/api/v1/agent/database-contract")
    assert res.status_code == 200
    data = res.json()
    assert data["schemes_columns_count"] == 30
    assert data["categories_columns_count"] == 6
    assert len(data["missing_columns"]) == 0
    assert "ENFORCED" in data["zero_mutation_guarantee"]


def test_integrated_agent_dry_run_zero_db_mutation(client, db_session):
    """Verify POST /api/v1/agent/dry-run runs full pipeline with strict zero DB writes."""
    initial_scheme_count = db_session.query(Scheme).count()

    payload = {
        "url": "https://myscheme.gov.in/schemes/pm-surya-ghar",
        "force_mock_llm": True,
        "html_content_override": """
        <html>
        <head><title>PM Surya Ghar Muft Bijli Yojana</title></head>
        <body>
            <h1>PM Surya Ghar Muft Bijli Yojana</h1>
            <p>Government solar rooftop subsidy scheme providing financial assistance up to Rs 78,000.</p>
            <ul>
                <li>Free electricity up to 300 units monthly</li>
                <li>Subsidy of INR 30,000 to INR 78,000 for residential households</li>
            </ul>
        </body>
        </html>
        """,
    }

    res = client.post("/api/v1/agent/dry-run", json=payload)
    assert res.status_code == 200
    report = res.json()

    assert report["source_url"] == "https://myscheme.gov.in/schemes/pm-surya-ghar"
    assert report["extracted_candidates_count"] >= 1
    assert "NONE" in report["database_operations_performed"]
    assert report["run_summary"] is not None
    assert report["run_summary"]["records_inserted"] == 0

    # Strict check: No mutations in database
    post_count = db_session.query(Scheme).count()
    assert post_count == initial_scheme_count, "Zero-mutation guarantee violated: database count changed!"


def test_integrated_review_queue_and_runs(client):
    """Verify review queue and historical run summary retrieval."""
    res_q = client.get("/api/v1/agent/review-queue")
    assert res_q.status_code == 200
    assert isinstance(res_q.json(), list)

    res_stats = client.get("/api/v1/agent/review-queue/stats")
    assert res_stats.status_code == 200
    assert "pending_items" in res_stats.json()

    res_run = client.get("/api/v1/agent/runs/latest")
    assert res_run.status_code == 200

    res_sched = client.get("/api/v1/agent/scheduler/status")
    assert res_sched.status_code == 200
    assert res_sched.json()["scheduler_active"] is True
