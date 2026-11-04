from app.db.models import Category, Scheme


def create_sample_category(db_session, name="Education"):
    cat = Category(name=name, description=f"{name} category")
    db_session.add(cat)
    db_session.commit()
    db_session.refresh(cat)
    return cat

def test_scheme_listing_and_filtering(client, db_session):
    cat = create_sample_category(db_session, "Education")

    # 1 Scheme
    s1 = Scheme(
        title="National Merit Scholarship",
        type="scheme",
        department="Ministry of Education",
        category_id=cat.id,
        state_applicability="All India",
        description="Merit scholarship for university students",
        benefits=["Financial grant of Rs 20,000"],
        required_documents=["Aadhaar", "Marksheet"],
        application_type="online",
        official_url="https://scholarships.gov.in",
        is_direct_apply=True,
        eligibility_rules={"min_age": 17, "max_age": 25},
        is_active=True
    )

    # 1 Loan
    l1 = Scheme(
        title="Student Higher Education Loan Subsidy",
        type="loan",
        department="Ministry of Finance",
        category_id=cat.id,
        state_applicability="All India",
        description="Interest subvention on education loans",
        benefits=["Full interest subsidy during moratorium"],
        required_documents=["Aadhaar", "Admission letter"],
        application_type="online",
        official_url="https://vidyalakshmi.co.in",
        max_loan_amount=750000.0,
        is_direct_apply=True,
        eligibility_rules={"min_age": 18, "max_age": 30},
        is_active=True
    )

    # 1 Inactive Scheme
    s_inactive = Scheme(
        title="Old Discontinued Scholarship",
        type="scheme",
        department="Ministry of Education",
        category_id=cat.id,
        state_applicability="All India",
        description="Discontinued scholarship",
        benefits=[],
        required_documents=[],
        application_type="online",
        is_active=False
    )

    db_session.add_all([s1, l1, s_inactive])
    db_session.commit()

    # Test GET /schemes/ without filter (defaults to active only)
    res = client.get("/api/v1/schemes/")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 2  # s1 and l1 (inactive excluded)

    # Test GET /schemes/?type=scheme
    res_schemes = client.get("/api/v1/schemes/?type=scheme")
    assert res_schemes.status_code == 200
    data_schemes = res_schemes.json()
    assert len(data_schemes) == 1
    assert data_schemes[0]["title"] == "National Merit Scholarship"
    assert data_schemes[0]["type"] == "scheme"

    # Test GET /schemes/?type=loan
    res_loans = client.get("/api/v1/schemes/?type=loan")
    assert res_loans.status_code == 200
    data_loans = res_loans.json()
    assert len(data_loans) == 1
    assert data_loans[0]["title"] == "Student Higher Education Loan Subsidy"
    assert data_loans[0]["max_loan_amount"] == 750000.0

    # Test Dedicated /loans/ endpoint
    res_dedicated_loans = client.get("/api/v1/loans/")
    assert res_dedicated_loans.status_code == 200
    data_dedicated = res_dedicated_loans.json()
    assert len(data_dedicated) == 1
    assert data_dedicated[0]["title"] == "Student Higher Education Loan Subsidy"

    # Test Search filter
    res_search = client.get("/api/v1/schemes/?search=Merit")
    assert res_search.status_code == 200
    assert len(res_search.json()) == 1

def test_scheme_and_loan_detail_endpoints(client, db_session):
    cat = create_sample_category(db_session, "Business")

    loan = Scheme(
        title="Micro Business Loan",
        type="loan",
        department="Ministry of MSME",
        category_id=cat.id,
        state_applicability="All India",
        description="Collateral free credit for small units",
        benefits=["Collateral free"],
        required_documents=["Aadhaar", "GST"],
        application_type="online",
        max_loan_amount=500000.0,
        is_active=True
    )

    inactive_scheme = Scheme(
        title="Inactive Welfare Fund",
        type="scheme",
        department="Social Welfare",
        category_id=cat.id,
        state_applicability="All India",
        description="Old fund",
        benefits=[],
        required_documents=[],
        is_active=False
    )

    db_session.add_all([loan, inactive_scheme])
    db_session.commit()

    # Dedicated /loans/{id}
    res_loan = client.get(f"/api/v1/loans/{loan.id}")
    assert res_loan.status_code == 200
    assert res_loan.json()["title"] == "Micro Business Loan"
    assert res_loan.json()["max_loan_amount"] == 500000.0

    # Inactive scheme lookup via /schemes/{id} must return 404
    res_inactive = client.get(f"/api/v1/schemes/{inactive_scheme.id}")
    assert res_inactive.status_code == 404
    assert res_inactive.json()["detail"] == "Scheme not found"

    # Nonexistent ID must return 404
    res_notfound = client.get("/api/v1/schemes/99999")
    assert res_notfound.status_code == 404

    res_loan_notfound = client.get("/api/v1/loans/99999")
    assert res_loan_notfound.status_code == 404
