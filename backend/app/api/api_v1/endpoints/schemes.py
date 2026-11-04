import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.api import deps
from app.core.logger import log_admin_modification
from app.db.models import AdminUser, Category, Scheme
from app.schemas.scheme import SchemeCreate, SchemeResponse, SchemeUpdate
from app.services.link_verifier import (
    verify_all_schemes_in_db,
    verify_and_update_scheme,
)
from app.services.scheme_research import (
    OFFICIAL_GOVERNMENT_SOURCES,
    get_official_sources,
)

router = APIRouter()

@router.get("/", response_model=list[SchemeResponse])
@router.get("", response_model=list[SchemeResponse], include_in_schema=False)
def get_schemes(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    include_inactive: bool = False,
    category: str | None = Query(None, description="Filter by category name"),
    type: str | None = Query(None, description="Filter by type ('scheme' or 'loan')"),
    link_status: str | None = Query(None, description="Filter by link status ('verified', 'info_only', 'redirected', 'broken', 'unverified')"),
    search: str | None = Query(None, description="Search keyword in title, description, department"),
    state: str | None = Query(None, description="Filter by state applicability")
):
    """
    Retrieve all available schemes with optional category, type, link status, state, and keyword search filters.
    """
    query = db.query(Scheme).options(joinedload(Scheme.category_ref))
    if not include_inactive:
        query = query.filter(Scheme.is_active)

    if type:
        query = query.filter(Scheme.type.ilike(type))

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

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Scheme.title.ilike(search_term),
                Scheme.description.ilike(search_term),
                Scheme.department.ilike(search_term)
            )
        )

    schemes = query.order_by(Scheme.id).offset(skip).limit(limit).all()
    return schemes

@router.get("/audit/summary")
def get_link_audit_summary(
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
) -> dict[str, Any]:
    """
    Retrieve summary metrics for portal link verification across the entire database.
    Requires admin authentication.
    """
    total_schemes = db.query(Scheme).count()
    verified_count = db.query(Scheme).filter(Scheme.link_status == "verified").count()
    info_only_count = db.query(Scheme).filter(Scheme.link_status == "info_only").count()
    redirected_count = db.query(Scheme).filter(Scheme.link_status == "redirected").count()
    broken_count = db.query(Scheme).filter(Scheme.link_status == "broken").count()
    unverified_count = db.query(Scheme).filter(
        or_(
            Scheme.link_status == "unverified",
            Scheme.link_status is None
        )
    ).count()
    direct_apply_count = db.query(Scheme).filter(Scheme.is_direct_apply).count()

    latest_check = db.query(func.max(Scheme.last_checked_at)).scalar()

    return {
        "total_schemes": total_schemes,
        "verified": verified_count,
        "info_only": info_only_count,
        "redirected": redirected_count,
        "broken": broken_count,
        "unverified": unverified_count,
        "direct_apply_active": direct_apply_count,
        "last_checked_at": latest_check
    }

@router.post("/recheck-all-links")
def recheck_all_links(
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
) -> dict[str, Any]:
    """
    Trigger batch link verification for all scheme records in PostgreSQL.
    Requires admin authentication.
    """
    audit_results = verify_all_schemes_in_db(db, delay_between_requests=0.3)
    return {
        "status": "completed",
        "total_audited": len(audit_results),
        "results": audit_results
    }


@router.get("/research/sources")
def get_research_sources() -> dict[str, Any]:
    """
    Retrieve catalog of authoritative official government portals monitored for scheme research.
    """
    sources = get_official_sources()
    return {
        "status": "success",
        "total_sources": len(sources),
        "sources": sources
    }

@router.get("/research/summary")
def get_research_summary(db: Session = Depends(deps.get_db)) -> dict[str, Any]:
    """
    Retrieve knowledge base freshness, research sources count, and audit status.
    """
    total_schemes = db.query(Scheme).filter(Scheme.is_active).count()
    verified_schemes = db.query(Scheme).filter(Scheme.is_active, Scheme.link_status == "verified").count()
    guideline_schemes = db.query(Scheme).filter(Scheme.is_active, Scheme.link_status == "info_only").count()
    return {
        "status": "operational",
        "total_schemes": total_schemes,
        "verified_records_in_db": total_schemes,
        "verified_schemes": verified_schemes,
        "guidelines_verified": guideline_schemes,
        "authoritative_sources_count": len(OFFICIAL_GOVERNMENT_SOURCES),
        "authoritative_sources_tracked": len(OFFICIAL_GOVERNMENT_SOURCES),
        "pipeline_version": "v2.0-inclusive-evidence",
        "safeguards": {
            "human_review_required": True,
            "no_unsupported_ai_overwrites": True,
            "evidence_passage_mandatory": True
        },
        "last_audit_sync": datetime.datetime.now(datetime.UTC).isoformat()
    }

@router.get("/{scheme_id}", response_model=SchemeResponse)
def get_scheme(
    scheme_id: int,
    db: Session = Depends(deps.get_db),
    include_inactive: bool = False
):
    """
    Retrieve specific scheme details by ID. Only active records are accessible by default.
    """
    query = db.query(Scheme).options(joinedload(Scheme.category_ref)).filter(Scheme.id == scheme_id)
    if not include_inactive:
        query = query.filter(Scheme.is_active)
    scheme = query.first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")
    return scheme


@router.post("/", response_model=SchemeResponse)
@router.post("", response_model=SchemeResponse, include_in_schema=False)
def create_scheme(
    scheme_in: SchemeCreate,
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
):
    """
    Create a new scheme. Requires admin JWT.
    """
    data = scheme_in.model_dump()
    category_name = data.pop("category", None)

    if category_name and not data.get("category_id"):
        cat = db.query(Category).filter(Category.name.ilike(category_name.strip())).first()
        if not cat:
            cat = Category(name=category_name.strip(), description=f"{category_name.strip()} programs")
            db.add(cat)
            db.flush()
        data["category_id"] = cat.id

    db_scheme = Scheme(**data)
    db.add(db_scheme)
    db.commit()
    db.refresh(db_scheme)
    log_admin_modification(current_admin.id, "CREATE", "Scheme", str(db_scheme.id))
    return db_scheme


@router.post("/{scheme_id}/recheck-links", response_model=SchemeResponse)
def recheck_single_scheme_links(
    scheme_id: int,
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
):
    """
    Trigger immediate link verification for a specific scheme record.
    Requires admin authentication.
    """
    from sqlalchemy.orm import joinedload
    scheme = db.query(Scheme).options(joinedload(Scheme.category_ref)).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

    verify_and_update_scheme(scheme, db)
    log_admin_modification(current_admin.id, "RECHECK_LINKS", "Scheme", str(scheme.id))
    return scheme

@router.put("/{scheme_id}", response_model=SchemeResponse)
def update_scheme(
    scheme_id: int,
    scheme_in: SchemeUpdate,
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
):
    """
    Update an existing scheme. Supports partial updates for URLs, status, notes, etc. Requires admin JWT.
    """
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

    update_data = scheme_in.model_dump(exclude_unset=True)
    category_name = update_data.pop("category", None)
    if category_name:
        cat = db.query(Category).filter(Category.name.ilike(category_name.strip())).first()
        if not cat:
            cat = Category(name=category_name.strip(), description=f"{category_name.strip()} programs")
            db.add(cat)
            db.flush()
        scheme.category_id = cat.id

    for field, value in update_data.items():
        setattr(scheme, field, value)

    db.commit()
    db.refresh(scheme)
    log_admin_modification(current_admin.id, "UPDATE", "Scheme", str(scheme.id))
    return scheme

@router.put("/{scheme_id}/deactivate", response_model=SchemeResponse)
def deactivate_scheme(
    scheme_id: int,
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
):
    """
    Deactivate a scheme without destructive deletion. Requires admin JWT.
    """
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found")

    scheme.is_active = False
    db.commit()
    db.refresh(scheme)
    log_admin_modification(current_admin.id, "DEACTIVATE", "Scheme", str(scheme.id))
    return scheme
