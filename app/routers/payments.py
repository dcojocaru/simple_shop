from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.dependencies import get_payment_registry, get_plugin_registry

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/init", response_model=schemas.PaymentStatus)
def init_payment(
    payload: schemas.PaymentInit,
    db: Session = Depends(get_db),
    registry=Depends(get_payment_registry),
):
    order = db.get(models.Order, payload.order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    provider = registry.get(payload.provider)
    response = provider.create_payment(order_id=order.id, amount=float(order.total_amount))

    payment = models.Payment(
        order_id=order.id,
        provider=payload.provider,
        status=response.status,
        provider_reference=response.provider_reference,
        amount=order.total_amount,
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


@router.post("/{payment_id}/confirm", response_model=schemas.PaymentStatus)
def confirm_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    registry=Depends(get_payment_registry),
    plugins=Depends(get_plugin_registry),
):
    payment = db.get(models.Payment, payment_id)
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")

    provider = registry.get(payment.provider)
    response = provider.confirm_payment(payment.provider_reference or "")
    payment.status = response.status
    db.commit()
    db.refresh(payment)

    if payment.status == "paid":
        order = db.get(models.Order, payment.order_id)
        if order:
            order.status = "paid"
            db.commit()
        plugins.notify_payment_confirmed(payment.id)

    return payment
