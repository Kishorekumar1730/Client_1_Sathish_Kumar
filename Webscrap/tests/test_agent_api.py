"""API tests for GovSchemes Agent discovery and dry-run processing endpoints."""

from fastapi import status

from app.db.models import Scheme


def test_api_list_sources(client):
    """Verify GET /api/v1/agent/sources returns all default registered sources."""
    response = client.get("/api/v1/agent/sources")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) >= 8
    domains = [s["domain"] for s in data]
    assert "myscheme.gov.in" in domains
    assert "jansamarth.in" in domains


def test_api_sources_summary(client):
    """Verify GET /api/v1/agent/sources/summary returns valid summary counts."""
    response = client.get("/api/v1/agent/sources/summary")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total_sources"] >= 8
    assert data["active_sources"] >= 8
    assert len(data["approved_domains"]) >= 8


def test_api_get_source_detail_and_404(client):
    """Verify GET /api/v1/agent/sources/{id} returns details or 404 for unknown source."""
    resp = client.get("/api/v1/agent/sources/myscheme")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["source_id"] == "myscheme"

    resp_404 = client.get("/api/v1/agent/sources/unknown_portal_123")
    assert resp_404.status_code == status.HTTP_404_NOT_FOUND


def test_api_toggle_source(client):
    """Verify POST /api/v1/agent/sources/{id}/toggle toggles source state."""
    resp = client.post("/api/v1/agent/sources/pmaymis/toggle?enable=false")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["is_enabled"] is False

    # Restore
    resp_restore = client.post("/api/v1/agent/sources/pmaymis/toggle?enable=true")
    assert resp_restore.status_code == status.HTTP_200_OK
    assert resp_restore.json()["is_enabled"] is True


def test_api_dry_run_endpoint_and_strict_zero_db_writes(client, db_session):
    """Verify POST /api/v1/agent/dry-run runs full pipeline and performs ZERO database writes."""
    initial_count = db_session.query(Scheme).count()

    payload = {
        "url": "https://myscheme.gov.in/schemes/pm-kisan",
        "force_mock_llm": True,
        "html_content_override": """
        <html>
        <head><title>PM Kisan Direct Benefit</title></head>
        <body>
            <h1>Pradhan Mantri Kisan Samman Nidhi</h1>
            <p>Annual financial support of Rs. 6000 per family for agricultural inputs.</p>
            <ul>
                <li>Rs 6,000 per year in 3 installments</li>
                <li>Direct Benefit Transfer into bank accounts</li>
            </ul>
        </body>
        </html>
        """,
    }

    response = client.post("/api/v1/agent/dry-run", json=payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    assert data["source_url"] == "https://myscheme.gov.in/schemes/pm-kisan"
    assert data["page_title"] == "PM Kisan Direct Benefit"
    assert data["extracted_candidates_count"] >= 1
    assert data["llm_provider_used"] == "mock"
    assert "NONE" in data["database_operations_performed"]

    # Verify candidate structure
    candidate = data["candidate_schemes"][0]
    assert candidate["scheme"]["title"] == "PM Kisan Direct Benefit"
    assert candidate["validation"]["validation_status"] in ("valid", "warning")
    assert candidate["duplicate_check"]["classification"] in ("unique_candidate", "exact_duplicate")

    # STRICT CHECK: Zero database records inserted
    final_count = db_session.query(Scheme).count()
    assert final_count == initial_count, "Dry-run violated strict constraint: database record count changed!"


def test_api_review_queue_endpoints(client):
    """Verify review queue listing, stats, and item resolution endpoints."""
    # List review queue
    res = client.get("/api/v1/agent/review-queue")
    assert res.status_code == status.HTTP_200_OK
    assert isinstance(res.json(), list)

    # Get review queue stats
    res_stats = client.get("/api/v1/agent/review-queue/stats")
    assert res_stats.status_code == status.HTTP_200_OK
    assert "total_items" in res_stats.json()


def test_api_scheduler_and_run_endpoints(client):
    """Verify scheduler status, manual trigger, and latest run summary."""
    # Scheduler status
    res = client.get("/api/v1/agent/scheduler/status")
    assert res.status_code == status.HTTP_200_OK
    data = res.json()
    assert data["scheduler_active"] is True
    assert "critical_feeds_daily" in data["configured_cadences"]

    # Trigger job
    res_trig = client.post("/api/v1/agent/scheduler/trigger?trigger_name=unit_test_trigger")
    assert res_trig.status_code == status.HTTP_200_OK
    assert res_trig.json()["zero_mutation_guaranteed"] is True

    # Latest run summary
    res_run = client.get("/api/v1/agent/runs/latest")
    assert res_run.status_code == status.HTTP_200_OK
    run_data = res_run.json()
    assert run_data is not None
    assert "run_id" in run_data
    assert run_data["records_inserted"] == 0


def test_api_database_contract_endpoint(client):
    """Verify GET /api/v1/agent/database-contract returns 30-column alignment report."""
    res = client.get("/api/v1/agent/database-contract")
    assert res.status_code == status.HTTP_200_OK
    data = res.json()
    assert data["schemes_columns_count"] == 30
    assert data["categories_columns_count"] == 6
    assert len(data["missing_columns"]) == 0
    assert "ENFORCED" in data["zero_mutation_guarantee"]
