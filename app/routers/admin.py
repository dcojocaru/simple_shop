from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import require_admin

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/categories", response_model=schemas.CategoryRead, dependencies=[Depends(require_admin)])
def create_category(payload: schemas.CategoryCreate, db: Session = Depends(get_db)):
    category = models.Category(name=payload.name, description=payload.description)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.get("/categories", response_model=list[schemas.CategoryRead], dependencies=[Depends(require_admin)])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(models.Category).order_by(models.Category.name)).all()


@router.post("/products", response_model=schemas.ProductRead, dependencies=[Depends(require_admin)])
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)):
    category = db.get(models.Category, payload.category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    product = models.Product(
        name=payload.name,
        description=payload.description,
        price=payload.price,
        active=payload.active,
        category_id=payload.category_id,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/products", response_model=list[schemas.ProductRead], dependencies=[Depends(require_admin)])
def list_products(db: Session = Depends(get_db)):
    return db.scalars(select(models.Product).order_by(models.Product.name)).all()
