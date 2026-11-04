"""Tests for read-only SchemeRepository and ORM synthetic properties."""

from app.db.models import Category, Scheme
from app.repositories.scheme_repository import SchemeRepository


def test_scheme_repository_read_methods(db_session):
    """Verify repository queries and synthetic properties on Scheme."""
    repo = SchemeRepository(db_session)

    # Initial counts
    assert repo.count_schemes() == 0
    assert repo.count_categories() == 0

    # Insert test Category
    cat = Category(
        name="Housing",
        description="Affordable housing programs",
        is_active=True,
    )
    db_session.add(cat)
    db_session.flush()

    assert repo.count_categories() == 1
    categories = repo.get_categories()
    assert len(categories) == 1
    assert categories[0].name == "Housing"

    # Insert test Scheme
    scheme = Scheme(
        title="Pradhan Mantri Awas Yojana (Urban)",
        description="Housing for all urban beneficiaries",
        category_id=cat.id,
        type="scheme",
        benefits=["Up to 2.67 Lakh interest subsidy on housing loans", "Direct cash transfer"],
        is_active=True,
    )
    db_session.add(scheme)
    db_session.flush()

    # Verify counts and queries
    assert repo.count_schemes() == 1
    assert repo.count_schemes(only_active=True) == 1

    fetched = repo.get_schemes()
    assert len(fetched) == 1
    assert fetched[0].title == "Pradhan Mantri Awas Yojana (Urban)"

    by_id = repo.get_scheme_by_id(scheme.id)
    assert by_id is not None
    assert by_id.title == "Pradhan Mantri Awas Yojana (Urban)"

    # Verify synthetic properties (Section 10.2 in architectural specification)
    assert by_id.category == "Housing"
    assert by_id.key_benefit == "Up to 2.67 Lakh interest subsidy on housing loans"
