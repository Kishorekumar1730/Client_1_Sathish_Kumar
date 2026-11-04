from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session, joinedload

from app.api import deps
from app.core.logger import log_enquiry_submission
from app.db.models import AdminUser, Enquiry, Scheme
from app.schemas.enquiry import EnquiryAdminResponse, EnquiryCreate, EnquiryResponse

router = APIRouter()


class EnquiryStatusUpdate(BaseModel):
    status: str


@router.post("/", response_model=EnquiryResponse, status_code=201)
@router.post("", response_model=EnquiryResponse, status_code=201, include_in_schema=False)
def create_enquiry(enquiry_in: EnquiryCreate, db: Session = Depends(deps.get_db)):
    """
    Submit an on-site enquiry for a specific scheme.
    """
    # 1. Validate Scheme ID mapping
    scheme_id_str = str(enquiry_in.scheme_id).replace("scheme-", "")
    try:
        scheme_id_int = int(scheme_id_str)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid Scheme ID format.")

    # 2. Check if scheme actually exists and is active
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id_int, Scheme.is_active).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Requested scheme does not exist or is inactive.")

    # 3. Create enquiry DB model safely without collecting unnecessary sensitive information
    db_enquiry = Enquiry(
        scheme_id=scheme.id,
        full_name=enquiry_in.full_name,
        contact_phone=enquiry_in.phone,
        contact_email=enquiry_in.email,
        state=enquiry_in.location,
        district=enquiry_in.location,
        loan_amount_requested=enquiry_in.requested_amount,
        additional_notes=enquiry_in.additional_notes,
        # Default fillers for required but uncollected demographics during enquiry
        age=0,
        annual_income=0,
        gender="Unknown",
        social_category="Unknown",
        occupation="Unknown",
        status="pending"
    )

    db.add(db_enquiry)
    db.commit()
    db.refresh(db_enquiry)

    log_enquiry_submission(scheme.id, db_enquiry.id)

    return {
        "enquiry_id": db_enquiry.id,
        "status": "success",
        "message": "Enquiry submitted successfully."
    }


@router.get("/", response_model=list[EnquiryAdminResponse])
@router.get("", response_model=list[EnquiryAdminResponse], include_in_schema=False)
def get_all_enquiries(
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin),
    skip: int = 0,
    limit: int = 100
):
    """
    Retrieve all real citizen enquiries from PostgreSQL. Requires admin JWT.
    """
    enquiries = db.query(Enquiry).options(joinedload(Enquiry.scheme)).order_by(Enquiry.created_at.desc()).offset(skip).limit(limit).all()
    results = []
    for enq in enquiries:
        results.append({
            "id": enq.id,
            "scheme_id": enq.scheme_id,
            "scheme_title": enq.scheme.title if enq.scheme else f"Scheme #{enq.scheme_id}",
            "full_name": enq.full_name,
            "phone": enq.contact_phone,
            "email": enq.contact_email,
            "location": enq.district or enq.state or "Not specified",
            "requested_amount": enq.loan_amount_requested,
            "additional_notes": enq.additional_notes,
            "status": enq.status,
            "created_at": enq.created_at
        })
    return results


@router.put("/{enquiry_id}/status", response_model=dict)
def update_enquiry_status(
    enquiry_id: int,
    status_update: EnquiryStatusUpdate,
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
):
    """
    Update the status of an enquiry.
    """
    enquiry = db.query(Enquiry).filter(Enquiry.id == enquiry_id).first()
    if not enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")

    enquiry.status = status_update.status
    db.commit()

    return {"status": "success", "message": f"Enquiry updated to {status_update.status}"}
