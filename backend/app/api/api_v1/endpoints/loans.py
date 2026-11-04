
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.api import deps
from app.db.models import Category, Scheme
from app.schemas.scheme import SchemeResponse

router = APIRouter()

@router.get("/", response_model=list[SchemeResponse])
@router.get("", response_model=list[SchemeResponse], include_in_schema=False)
def get_loans(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    include_inactive: bool = False,
    category: str | None = Query(None, description="Filter by category name"),
    link_status: str | None = Query(None, description="Filter by link status"),
    search: str | None = Query(None, description="Search keyword in title, description, department"),
    state: str | None = Query(None, description="Filter by state applicability"),
    min_amount: float | None = Query(None, description="Minimum loan amount"),
    max_amount: float | None = Query(None, description="Maximum loan amount")
):
    """
    Retrieve all government loan programs pre-filtered where type = 'loan'.
    """
    query = db.query(Scheme).options(joinedload(Scheme.category_ref)).filter(Scheme.type.ilike("loan"))

    if not include_inactive:
        query = query.filter(Scheme.is_active)

    if category and category.lower() != "all":
        query = query.join(Scheme.category_ref).filter(Category.name.ilike(category))

    if state and state.lower() != "all":
        state_term = f"%{state}%"
        query = query.filter(
            or_(
                Scheme.state_applicability.ilike("all"),
                Scheme.state_applicability.ilike("central"),
                Scheme.state_applicability.ilike("all india"),
                Scheme.state_applicability.ilike(state_term)
            )
        )

    if link_status and link_status.lower() != "all":
        query = query.filter(Scheme.link_status.ilike(link_status))

    if min_amount is not None:
        query = query.filter(Scheme.max_loan_amount >= min_amount)

    if max_amount is not None:
        query = query.filter(Scheme.max_loan_amount <= max_amount)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Scheme.title.ilike(search_term),
                Scheme.description.ilike(search_term),
                Scheme.department.ilike(search_term)
            )
        )

    loans = query.order_by(Scheme.id).offset(skip).limit(limit).all()
    return loans

@router.get("/{loan_id}", response_model=SchemeResponse)
def get_loan(
    loan_id: int,
    db: Session = Depends(deps.get_db),
    include_inactive: bool = False
):
    """
    Retrieve specific government loan details by ID.
    """
    query = db.query(Scheme).options(joinedload(Scheme.category_ref)).filter(
        Scheme.id == loan_id,
        Scheme.type.ilike("loan")
    )
    if not include_inactive:
        query = query.filter(Scheme.is_active)

    loan = query.first()
    if not loan:
        raise HTTPException(status_code=404, detail="Government loan program not found")
    return loan
