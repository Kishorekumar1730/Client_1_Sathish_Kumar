import pytest

from app.db.models import Category, Scheme
from app.schemas.user_profile import UserProfileBase
from app.services.ai_advisor import ai_advisor
from app.services.recommendation import DeterministicRecommendationEngine


@pytest.fixture
def seed_curated_schemes(db_session):
    """Seed test database with authentic government scheme test fixtures."""
    cat_edu = Category(name="Education", description="Scholarships and student aid")
    cat_agri = Category(name="Agriculture", description="Farmer and dairy schemes")
    cat_biz = Category(name="Business", description="MSME and startup loans")
    cat_wel = Category(name="Welfare", description="Pensions and social security")
    cat_house = Category(name="Housing", description="Affordable housing")
    db_session.add_all([cat_edu, cat_agri, cat_biz, cat_wel, cat_house])
    db_session.commit()

    schemes = [
        # 1. Central Sector Scholarship for Students
        Scheme(
            title="Central Sector Scheme of Scholarship for College and University Students",
            type="scheme", department="Department of Higher Education", category_id=cat_edu.id,
            state_applicability="All", district_applicability="All",
            description="Merit-cum-means scholarship for degree and postgraduate students.",
            benefits=["₹12,000 to ₹20,000 per annum for tuition and maintenance"],
            required_documents=["12th Marksheet", "Income Certificate"],
            application_type="online", official_url="https://scholarships.gov.in",
            official_application_url="https://scholarships.gov.in",
            official_information_url="https://www.education.gov.in",
            link_status="verified", is_direct_apply=True,
            eligibility_rules={
                "min_age": 17, "max_age": 25, "max_income": 450000,
                "target_category": "Student", "education_level": "Undergraduate"
            },
            is_active=True
        ),
        # 2. PM-KISAN Samman Nidhi
        Scheme(
            title="Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
            type="scheme", department="Ministry of Agriculture & Farmers Welfare", category_id=cat_agri.id,
            state_applicability="All", district_applicability="All",
            description="Direct income support of ₹6,000 per year in 3 equal installments.",
            benefits=["₹6,000 per year direct benefit transfer into Aadhaar-seeded bank account"],
            required_documents=["Land Record (Patta/ROR)", "Aadhaar Card", "Bank Account Details"],
            application_type="online", official_url="https://pmkisan.gov.in",
            official_application_url="https://pmkisan.gov.in",
            official_information_url="https://pmkisan.gov.in",
            link_status="verified", is_direct_apply=True,
            eligibility_rules={
                "min_age": 18, "target_category": "Farmer",
                "farmer_landholding": ["Marginal", "Small", "Medium"]
            },
            is_active=True
        ),
        # 3. NHFDC Disability Self-Employment Loan
        Scheme(
            title="National Handicapped Finance and Development Corporation Loan Scheme",
            type="loan", department="Department of Empowerment of Persons with Disabilities", category_id=cat_biz.id,
            state_applicability="All", district_applicability="All",
            description="Concessional financial assistance for self-employment ventures of PwD citizens.",
            benefits=["Concessional interest rate loan up to ₹25 Lakhs at 4-8% p.a."],
            required_documents=["Disability Certificate (UDID)", "Business Project Report"],
            application_type="online", official_url="https://www.nhfdc.nic.in",
            official_application_url="https://www.nhfdc.nic.in",
            link_status="verified", is_direct_apply=True,
            eligibility_rules={
                "min_age": 18, "max_age": 60, "target_category": "Person with a Disability",
                "min_disability_percentage": 40
            },
            is_active=True
        ),
        # 4. Indira Gandhi National Old Age Pension Scheme (IGNOAPS)
        Scheme(
            title="Indira Gandhi National Old Age Pension Scheme (IGNOAPS)",
            type="scheme", department="Ministry of Rural Development", category_id=cat_wel.id,
            state_applicability="All", district_applicability="All",
            description="Monthly social security pension for elder citizens living below the poverty line.",
            benefits=["Monthly pension of ₹200 to ₹500 depending on age tier"],
            required_documents=["Age Certificate / Voter ID", "BPL Ration Card"],
            application_type="offline", official_url="https://nsap.nic.in",
            link_status="info_only", is_direct_apply=False,
            eligibility_rules={
                "min_age": 60, "max_income": 120000, "target_category": "Senior Citizen"
            },
            is_active=True
        ),
        # 5. Stand-Up India for Women and SC/ST Entrepreneurs
        Scheme(
            title="Stand-Up India Scheme for Women and SC/ST Entrepreneurs",
            type="loan", department="Department of Financial Services", category_id=cat_biz.id,
            state_applicability="All", district_applicability="All",
            description="Bank loans between ₹10 Lakh and ₹1 Crore for greenfield enterprises.",
            benefits=["Composite loan between ₹10 Lakhs and ₹1 Crore"],
            required_documents=["Identity Proof", "Project Profile", "PAN Card"],
            application_type="online", official_url="https://www.standupmitra.in",
            official_application_url="https://www.standupmitra.in",
            link_status="verified", is_direct_apply=True,
            eligibility_rules={
                "min_age": 18, "target_category": "Woman Seeking Assistance", "business_stage": "New Proposed Business"
            },
            is_active=True
        ),
        # 6. PM Awas Yojana (Urban) Housing Assistance
        Scheme(
            title="Pradhan Mantri Awas Yojana - Urban (PMAY-U)",
            type="scheme", department="Ministry of Housing and Urban Affairs", category_id=cat_house.id,
            state_applicability="All", district_applicability="All",
            description="Interest subsidy and pucca house allotment for eligible urban families.",
            benefits=["Interest subsidy up to ₹2.67 Lakhs on housing loans"],
            required_documents=["Income Certificate", "Affidavit of No Pucca House"],
            application_type="online", official_url="https://pmaymis.gov.in",
            link_status="verified", is_direct_apply=True,
            eligibility_rules={
                "min_age": 21, "max_income": 600000, "residence_area": "Urban",
                "requires_no_pucca_house": True, "target_category": "Housing Seeker"
            },
            is_active=True
        ),
        # 7. Tamil Nadu State Specific Youth Scheme (State Restrictive)
        Scheme(
            title="Tamil Nadu Skill Development Corporation (TNSDC) Free Placement Training",
            type="scheme", department="Government of Tamil Nadu", category_id=cat_edu.id,
            state_applicability="Tamil Nadu", district_applicability="All",
            description="Free residential training and placement for youth of Tamil Nadu.",
            benefits=["Free training and stipend during course"],
            required_documents=["TN Domicile Certificate", "10th Marksheet"],
            application_type="online", official_url="https://www.naanmudhalvan.tn.gov.in",
            link_status="verified", is_direct_apply=True,
            eligibility_rules={
                "min_age": 18, "max_age": 35, "state": "Tamil Nadu"
            },
            is_active=True
        ),
        # 8. Expired / Inactive Scheme
        Scheme(
            title="Historical Legacy Emergency Credit Line Scheme",
            type="loan", department="Ministry of Finance", category_id=cat_biz.id,
            state_applicability="All", district_applicability="All",
            description="Emergency credit line expired in 2023.",
            benefits=["Historical emergency credit"], required_documents=[],
            application_type="online", official_url="https://emergency.gov.in",
            link_status="broken", is_direct_apply=False,
            eligibility_rules={"min_age": 18},
            is_active=False
        ),
    ]
    db_session.add_all(schemes)
    db_session.commit()
    return schemes


def test_persona_student_scholarship(db_session, seed_curated_schemes):
    """Persona 1: College student meeting all mandatory criteria should be ELIGIBLE."""
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(
        full_name="Pooja Sharma",
        age=20,
        gender="Female",
        state="Tamil Nadu",
        district="Chennai",
        annual_income=200000,
        social_category="General",
        occupation="Student",
        categories=["Student"],
        education_level="Undergraduate (Degree)"
    )
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)

    scholarship_rec = next((r for r in results if "Central Sector Scheme" in r.scheme.title), None)
    assert scholarship_rec is not None
    assert scholarship_rec.classification_code == "ELIGIBLE"
    assert "Eligible" in scholarship_rec.eligibility_classification
    assert len(scholarship_rec.criteria_satisfied) >= 2


def test_persona_farmer_agriculture(db_session, seed_curated_schemes):
    """Persona 2: Small farmer should be ELIGIBLE for PM-KISAN."""
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(
        full_name="Ramesh Kumar",
        age=42,
        gender="Male",
        state="Uttar Pradesh",
        district="Varanasi",
        annual_income=120000,
        categories=["Farmer"],
        farmer_details={"landholdingCategory": "Small Farmer (1-2 hectares)", "activity": ["Crop Farming"]}
    )
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)
    pmkisan_rec = next((r for r in results if "PM-KISAN" in r.scheme.title), None)
    assert pmkisan_rec is not None
    assert pmkisan_rec.classification_code == "ELIGIBLE"
    assert any("Farmer" in c for c in pmkisan_rec.criteria_satisfied)


def test_persona_pwd_concession_loan(db_session, seed_curated_schemes):
    """Persona 3: PwD citizen seeking self-employment assistance."""
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(
        full_name="Deepak V",
        age=28,
        categories=["Person with a Disability", "Entrepreneur / MSME"],
        disability_details={"isApplicable": True, "certifiedPercentage": 50}
    )
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)
    pwd_rec = next((r for r in results if "National Handicapped" in r.scheme.title), None)
    assert pwd_rec is not None
    assert pwd_rec.classification_code == "ELIGIBLE"


def test_persona_senior_citizen_pension(db_session, seed_curated_schemes):
    """Persona 4: Senior citizen (age 65) with low income should qualify for IGNOAPS."""
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(
        full_name="Kuppuswamy",
        age=65,
        annual_income=60000,
        categories=["Senior Citizen"],
        state="Tamil Nadu",
        district="Madurai"
    )
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)
    pension_rec = next((r for r in results if "Indira Gandhi National Old Age" in r.scheme.title), None)
    assert pension_rec is not None
    assert pension_rec.classification_code == "ELIGIBLE"


def test_persona_woman_entrepreneur(db_session, seed_curated_schemes):
    """Persona 5: Woman entrepreneur seeking greenfield business finance."""
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(
        full_name="Ananya Sen",
        age=32,
        gender="Female",
        categories=["Woman Seeking Assistance", "Entrepreneur / MSME"],
        business_details={"stage": "New Proposed Business", "sector": "Manufacturing"}
    )
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)
    standup_rec = next((r for r in results if "Stand-Up India" in r.scheme.title), None)
    assert standup_rec is not None
    assert standup_rec.classification_code == "ELIGIBLE"


def test_persona_housing_pucca_house_conflict(db_session, seed_curated_schemes):
    """Persona 6: Housing seeker who already owns a pucca house must NOT be ELIGIBLE for PMAY."""
    engine = DeterministicRecommendationEngine()

    # User owns pucca house -> fails mandatory condition
    profile_has_house = UserProfileBase(
        age=35,
        annual_income=300000,
        residence_area="Urban",
        categories=["Housing Seeker"],
        housing_details={"ownsPuccaHouse": True}
    )
    results_fail = engine.get_recommendations(db_session, profile_has_house, include_not_eligible=True)
    pmay_fail = next((r for r in results_fail if "PMAY" in r.scheme.title), None)
    assert pmay_fail is not None
    assert pmay_fail.classification_code == "NOT_ELIGIBLE"
    assert any("pucca house" in u.lower() for u in pmay_fail.criteria_unmet)

    # User does NOT own pucca house -> ELIGIBLE
    profile_no_house = UserProfileBase(
        age=35,
        annual_income=300000,
        residence_area="Urban",
        categories=["Housing Seeker"],
        housing_details={"ownsPuccaHouse": False}
    )
    results_pass = engine.get_recommendations(db_session, profile_no_house, include_not_eligible=True)
    pmay_pass = next((r for r in results_pass if "PMAY" in r.scheme.title), None)
    assert pmay_pass is not None
    assert pmay_pass.classification_code == "ELIGIBLE"


def test_persona_incomplete_information_becomes_potentially_eligible(db_session, seed_curated_schemes):
    """Persona 7: Missing required answers must produce POTENTIALLY_ELIGIBLE, never assumed satisfied."""
    engine = DeterministicRecommendationEngine()
    # Missing annual income for a means-tested scholarship
    profile = UserProfileBase(
        full_name="Incomplete Applicant",
        age=20,
        annual_income=None,  # Unknown
        categories=["Student"],
        education_level="Undergraduate (Degree)"
    )
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)
    rec = next((r for r in results if "Central Sector Scheme" in r.scheme.title), None)
    assert rec is not None
    assert rec.classification_code == "POTENTIALLY_ELIGIBLE"
    assert len(rec.missing_information) > 0
    assert any("income" in m.lower() for m in rec.missing_information)


def test_persona_age_boundary_failure(db_session, seed_curated_schemes):
    """Persona 8: User failing age criteria (age 45 for youth scholarship) must be NOT_ELIGIBLE."""
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(
        age=45,
        annual_income=150000,
        categories=["Student"]
    )
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)
    rec = next((r for r in results if "Central Sector Scheme" in r.scheme.title), None)
    assert rec is not None
    assert rec.classification_code == "NOT_ELIGIBLE"
    assert any("Age" in u for u in rec.criteria_unmet)


def test_persona_state_restriction(db_session, seed_curated_schemes):
    """Persona 9: Punjab resident evaluating Tamil Nadu-specific scheme must be NOT_ELIGIBLE."""
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(
        age=22,
        state="Punjab",
        district="Amritsar",
        categories=["Student"]
    )
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)
    tn_rec = next((r for r in results if "Tamil Nadu Skill Development" in r.scheme.title), None)
    assert tn_rec is not None
    assert tn_rec.classification_code == "NOT_ELIGIBLE"
    assert any("Tamil Nadu" in u for u in tn_rec.criteria_unmet)


def test_inactive_expired_schemes_are_excluded(db_session, seed_curated_schemes):
    """Persona 10: Inactive or expired schemes must never be returned in active recommendations."""
    engine = DeterministicRecommendationEngine()
    profile = UserProfileBase(age=30, categories=["Entrepreneur / MSME"])
    results = engine.get_recommendations(db_session, profile, include_not_eligible=True)
    expired_rec = next((r for r in results if "Historical Legacy" in r.scheme.title), None)
    assert expired_rec is None


def test_ai_advisor_plain_language_synthesis():
    """Verify AIAdvisorService generates grounded, evidence-backed explanations without hallucination."""
    user = UserProfileBase(full_name="Pooja", age=21, categories=["Student"])

    class MockResult:
        def __init__(self, code, satisfied, unmet, missing):
            self.classification_code = code
            self.criteria_satisfied = satisfied
            self.criteria_unmet = unmet
            self.missing_information = missing
            self.important_restrictions = []

    res1 = MockResult("ELIGIBLE", ["Age 21 is within 17-25", "Income ₹1.5L is within ₹2.5L ceiling"], [], [])
    res2 = MockResult("POTENTIALLY_ELIGIBLE", ["Category match"], [], ["Income certificate required"])

    summary = ai_advisor.generate_overall_summary(user, [res1, res2])
    assert "2 verified government programs" in summary
    assert "directly eligible for 1 program" in summary
    assert "Student" in summary

    explanation = ai_advisor.generate_scheme_explanation(
        scheme=None,
        user=user,
        result=res1
    )
    assert "meet the recorded eligibility standards" in explanation


def test_research_sources_catalog_endpoint(client):
    """Verify research sources catalog API endpoint returns verified government portals."""
    response = client.get("/api/v1/schemes/research/sources")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["total_sources"] >= 8
    portal_names = [s.get("name") or s.get("source_name") for s in data["sources"]]
    assert any("National Portal of India" in name for name in portal_names)
    assert any("myScheme" in name for name in portal_names)
    assert any("JanSamarth" in name for name in portal_names)


def test_research_summary_endpoint(client, db_session, seed_curated_schemes):
    """Verify research summary API endpoint reports knowledge base freshness and integrity guards."""
    response = client.get("/api/v1/schemes/research/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "operational"
    assert data["verified_records_in_db"] >= 7
    assert data["safeguards"]["human_review_required"] is True
    assert data["safeguards"]["no_unsupported_ai_overwrites"] is True
