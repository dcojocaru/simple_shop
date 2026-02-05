from __future__ import annotations

import os
from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.dependencies import get_optional_user

router = APIRouter(tags=["web"])

template_dir = os.getenv("TEMPLATE_DIR", "app/templates")
templates = Jinja2Templates(directory=template_dir)


@router.get("/", response_class=HTMLResponse)
def homepage(request: Request, db: Session = Depends(get_db)):
    categories = db.scalars(select(models.Category).order_by(models.Category.name)).all()
    products = db.scalars(
        select(models.Product).where(models.Product.active.is_(True)).order_by(models.Product.name)
    ).all()
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "categories": categories,
            "products": products,
        },
    )


@router.get("/admin/login", response_class=HTMLResponse)
def admin_login_page(request: Request):
    return templates.TemplateResponse(
        "admin_login.html",
        {
            "request": request,
        },
    )


@router.get("/admin", response_class=HTMLResponse)
def admin_page(
    request: Request,
    db: Session = Depends(get_db),
    user=Depends(get_optional_user),
):
    if not user:
        return RedirectResponse(url="/admin/login", status_code=status.HTTP_303_SEE_OTHER)
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    categories = db.scalars(select(models.Category).order_by(models.Category.name)).all()
    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "categories": categories,
            "user": user,
        },
    )


@router.post("/admin/ui/categories")
def admin_create_category(
    request: Request,
    name: str = Form(...),
    description: str | None = Form(None),
    db: Session = Depends(get_db),
    user=Depends(get_optional_user),
):
    if not user:
        return RedirectResponse(url="/admin/login", status_code=status.HTTP_303_SEE_OTHER)
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")

    category = models.Category(name=name, description=description)
    db.add(category)
    db.commit()

    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/admin/ui/products")
def admin_create_product(
    request: Request,
    name: str = Form(...),
    description: str | None = Form(None),
    price: float = Form(...),
    active: bool = Form(False),
    category_id: int = Form(...),
    db: Session = Depends(get_db),
    user=Depends(get_optional_user),
):
    if not user:
        return RedirectResponse(url="/admin/login", status_code=status.HTTP_303_SEE_OTHER)
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")

    category = db.get(models.Category, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    product = models.Product(
        name=name,
        description=description,
        price=price,
        active=active,
        category_id=category_id,
    )
    db.add(product)
    db.commit()

    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)
