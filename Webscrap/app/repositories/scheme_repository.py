"""Read-only scheme and category repository following enterprise database safety rules."""


from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.db.models import Category, Scheme

logger = get_logger(__name__)


class SchemeRepository:
    """Read-only data access layer for schemes and categories."""

    def __init__(self, db: Session):
        self.db = db

    def count_schemes(self, only_active: bool = False) -> int:
        """Count total schemes safely."""
        query = self.db.query(func.count(Scheme.id))
        if only_active:
            query = query.filter(Scheme.is_active.is_(True))
        return query.scalar() or 0

    def count_categories(self, only_active: bool = False) -> int:
        """Count total categories safely."""
        query = self.db.query(func.count(Category.id))
        if only_active:
            query = query.filter(Category.is_active.is_(True))
        return query.scalar() or 0

    def get_categories(self) -> list[Category]:
        """Fetch categories for lookup/classification."""
        return self.db.query(Category).order_by(Category.id).all()

    def get_schemes(self, limit: int = 10, offset: int = 0) -> list[Scheme]:
        """Fetch a paginated list of schemes."""
        return self.db.query(Scheme).order_by(Scheme.id).offset(offset).limit(limit).all()

    def get_scheme_by_id(self, scheme_id: int) -> Scheme | None:
        """Fetch a single scheme by primary key."""
        return self.db.query(Scheme).filter(Scheme.id == scheme_id).first()
