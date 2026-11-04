from app.db.models import Scheme
from app.schemas.user_profile import UserProfileBase
from app.services.recommendation import DeterministicRecommendationEngine


def test_engine_filters_inactive_schemes(db_session):
    # Setup test data
    scheme_active = Scheme(
        title="Active Scheme", type="Loan", department="Finance", category_id=1,
        state_applicability="TN", district_applicability="All", description="",
        benefits=[], required_documents=[], application_type="online", official_url="",
        is_direct_apply=False, eligibility_rules={"min_age": 18, "max_age": 60, "min_income": 0, "max_income": 500000},
        is_active=True
    )
    scheme_inactive = Scheme(
        title="Inactive Scheme", type="Loan", department="Finance", category_id=1,
        state_applicability="TN", district_applicability="All", description="",
        benefits=[], required_documents=[], application_type="online", official_url="",
        is_direct_apply=False, eligibility_rules={"min_age": 18, "max_age": 60, "min_income": 0, "max_income": 500000},
        is_active=False
    )
    db_session.add(scheme_active)
    db_session.add(scheme_inactive)
    db_session.commit()

    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(full_name="Test", age=25, gender="Male", state="TN", district="Chennai", annual_income=100000, social_category="General", occupation="Salaried", loan_amount=10000)

    results = engine.get_recommendations(db_session, profile)

    assert len(results) == 1
    assert results[0].scheme.title == "Active Scheme"
    assert "Recommended" in results[0].status

def test_engine_filters_by_age_and_income(db_session):
    scheme = Scheme(
        title="Youth Scheme", type="Grant", department="Education", category_id=1,
        state_applicability="All", district_applicability="All", description="",
        benefits=[], required_documents=[], application_type="online", official_url="",
        is_direct_apply=False, eligibility_rules={"min_age": 18, "max_age": 25, "min_income": 0, "max_income": 200000},
        is_active=True
    )
    db_session.add(scheme)
    db_session.commit()

    engine = DeterministicRecommendationEngine()

    # Passing profile
    profile_pass = UserProfileBase(full_name="Test", age=20, gender="Male", state="TN", district="Chennai", annual_income=100000, social_category="General", occupation="Student", loan_amount=0)
    results_pass = engine.get_recommendations(db_session, profile_pass)
    assert len(results_pass) == 1

    # Failing profile due to age
    profile_fail_age = UserProfileBase(full_name="Test", age=30, gender="Male", state="TN", district="Chennai", annual_income=100000, social_category="General", occupation="Student", loan_amount=0)
    results_fail_age = engine.get_recommendations(db_session, profile_fail_age)
    assert len(results_fail_age) == 0

    # Failing profile due to income
    profile_fail_income = UserProfileBase(full_name="Test", age=20, gender="Male", state="TN", district="Chennai", annual_income=500000, social_category="General", occupation="Student", loan_amount=0)
    results_fail_income = engine.get_recommendations(db_session, profile_fail_income)
    assert len(results_fail_income) == 0

def test_engine_empty_database(db_session):
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(full_name="Citizen", age=30)
    results = engine.get_recommendations(db_session, profile)
    assert results == []

def test_recommendation_api_with_null_optional_fields(client, db_session):
    scheme = Scheme(
        title="Inclusive Scheme", type="scheme", department="Welfare", category_id=1,
        state_applicability="All", district_applicability="All", description="Help for all",
        benefits=["Direct Benefit Transfer of ₹5,000"], required_documents=[],
        application_type="online", official_url="https://welfare.gov.in",
        is_direct_apply=True, eligibility_rules={"min_age": 18, "max_age": 60},
        link_status="verified", official_information_url="https://welfare.gov.in/info",
        official_application_url="https://welfare.gov.in/apply",
        is_active=True
    )
    db_session.add(scheme)
    db_session.commit()

    # Payload with nulls on optional fields
    payload = {
        "fullName": "Citizen Null",
        "age": 25,
        "annualIncome": None,
        "loanAmountRequested": None,
        "socialCategory": None,
        "gender": None
    }
    response = client.post("/api/v1/recommendations/", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["total_matches"] >= 1
    item = data["results"][0]
    assert item["title"] == "Inclusive Scheme"
    assert item["key_benefit"] == "Direct Benefit Transfer of ₹5,000"
    assert item["link_status"] == "verified"
    assert item["official_application_url"] == "https://welfare.gov.in/apply"

def test_recommendation_api_invalid_age(client):
    # Invalid age below 0
    response = client.post("/api/v1/recommendations/", json={"age": -5})
    assert response.status_code == 400

    # Invalid age above 120
    response = client.post("/api/v1/recommendations/", json={"age": 150})
    assert response.status_code == 400

def test_recommendation_api_no_matches_returns_empty_list(client, db_session):
    scheme = Scheme(
        title="Strict Scheme", type="scheme", department="Finance", category_id=1,
        state_applicability="Punjab", district_applicability="All", description="Strict Punjab only",
        benefits=["Grants"], required_documents=[], application_type="online",
        official_url="", is_direct_apply=False,
        eligibility_rules={"min_age": 21, "max_age": 25, "max_income": 50000},
        is_active=True
    )
    db_session.add(scheme)
    db_session.commit()

    # Profile from Tamil Nadu with high income and age 40
    payload = {
        "fullName": "Southern Applicant",
        "age": 40,
        "state": "Tamil Nadu",
        "annualIncome": 500000
    }
    response = client.post("/api/v1/recommendations/", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["total_matches"] == 0
    assert data["results"] == []
