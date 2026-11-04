
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api import deps
from app.db.models import AdminUser, Category
from app.schemas.scheme import CategoryBase, CategoryResponse

router = APIRouter()

@router.get("/", response_model=list[CategoryResponse])
@router.get("", response_model=list[CategoryResponse], include_in_schema=False)
def get_categories(db: Session = Depends(deps.get_db), skip: int = 0, limit: int = 100):
    """
    Retrieve all categories. Public API.
    """
    categories = db.query(Category).filter(Category.is_active).offset(skip).limit(limit).all()
    return categories

@router.post("/", response_model=CategoryResponse)
def create_category(
    category_in: CategoryBase,
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
):
    """
    Create a new category. Requires admin JWT.
    """
    db_category = Category(**category_in.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category_in: CategoryBase,
    db: Session = Depends(deps.get_db),
    current_admin: AdminUser = Depends(deps.get_current_admin)
):
    """
    Update an existing category. Requires admin JWT.
    """
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    update_data = category_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(category, field, value)

    db.commit()
    db.refresh(category)
    return category
