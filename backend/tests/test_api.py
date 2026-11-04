from app.core.security import get_password_hash
from app.db.models import AdminUser, Scheme


def test_login_success(client, db_session):
    # Setup test admin
    admin = AdminUser(
        email="testadmin@govschemes.com",
        hashed_password=get_password_hash("securepassword123"),
        is_active=True,
        full_name="Test Admin"
    )
    db_session.add(admin)
    db_session.commit()

    response = client.post(
        "/api/v1/auth/login",
        data={"username": "testadmin@govschemes.com", "password": "securepassword123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_failure(client, db_session):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "wrong@govschemes.com", "password": "wrongpassword"}
    )
    assert response.status_code == 400

def test_recommendation_api(client, db_session):
    scheme = Scheme(
        title="API Scheme", type="Loan", department="Finance", category_id=1,
        state_applicability="All", district_applicability="All", description="",
        benefits=[], required_documents=[], application_type="online", official_url="",
        is_direct_apply=False, eligibility_rules={"min_age": 18, "max_age": 60, "min_income": 0, "max_income": 500000},
        is_active=True
    )
    db_session.add(scheme)
    db_session.commit()

    payload = {
        "full_name": "Test Citizen",
        "age": 25,
        "gender": "Male",
        "state": "TN",
        "district": "Chennai",
        "annual_income": 100000,
        "social_category": "General",
        "occupation": "Salaried",
        "loan_amount": 10000
    }
    response = client.post("/api/v1/recommendations/", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["total_matches"] == 1
    assert data["results"][0]["title"] == "API Scheme"

def test_enquiry_submission(client, db_session):
    scheme = Scheme(
        title="Test Scheme", type="Loan", department="Finance", category_id=1,
        state_applicability="All", district_applicability="All", description="",
        benefits=[], required_documents=[], application_type="online", official_url="",
        is_direct_apply=False, eligibility_rules={}, is_active=True
    )
    db_session.add(scheme)
    db_session.commit()

    payload = {
        "scheme_id": f"scheme-{scheme.id}",
        "full_name": "Test Citizen",
        "phone": "9876543210",
        "email": "test@citizen.com",
        "location": "Chennai",
        "requested_amount": 50000,
        "additional_notes": "None"
    }
    response = client.post("/api/v1/enquiries/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "success"
    assert "enquiry_id" in data
