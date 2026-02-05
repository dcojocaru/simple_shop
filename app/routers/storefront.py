from __future__ import annotations

from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import get_plugin_registry

router = APIRouter(tags=["storefront"])


@router.get("/categories", response_model=list[schemas.CategoryRead])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(models.Category).order_by(models.Category.name)).all()


@router.get("/products", response_model=list[schemas.ProductRead])
def list_products(db: Session = Depends(get_db)):
    return db.scalars(
        select(models.Product).where(models.Product.active.is_(True)).order_by(models.Product.name)
    ).all()


@router.post("/orders", response_model=schemas.OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: schemas.OrderCreate,
    db: Session = Depends(get_db),
    registry=Depends(get_plugin_registry),
):
    if not payload.items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Order has no items")

    order = models.Order(
        customer_name=payload.customer_name,
        customer_email=payload.customer_email,
        status="pending",
    )
    db.add(order)

    total = Decimal("0.00")
    for item in payload.items:
        product = db.get(models.Product, item.product_id)
        if not product or not product.active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid product {item.product_id}",
            )
        unit_price = Decimal(str(product.price))
        total += unit_price * item.quantity
        order_item = models.OrderItem(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=unit_price,
        )
        order.items.append(order_item)

    order.total_amount = total
    db.commit()
    db.refresh(order)

    registry.notify_order_created(order.id)
    return order
