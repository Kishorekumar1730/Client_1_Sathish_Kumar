from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api import deps

router = APIRouter()

@router.get("/")
def check_health(db: Session = Depends(deps.get_db)):
    """
    Verify application health and database connectivity.
    """
    try:
        # Test database connection
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception:
        raise HTTPException(status_code=503, detail="Database connection failed")
