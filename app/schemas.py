from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    name: str
    description: str | None = None


class CategoryRead(CategoryCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class ProductCreate(BaseModel):
    name: str
    description: str | None = None
    price: Decimal
    active: bool = True
    category_id: int


class ProductRead(ProductCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    customer_name: str
    customer_email: str
    items: list[OrderItemCreate]


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    quantity: int
    unit_price: Decimal


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: str
    customer_email: str
    status: str
    total_amount: Decimal
    created_at: datetime
    items: list[OrderItemRead]


class PaymentInit(BaseModel):
    order_id: int
    provider: str = "dummy"


class PaymentStatus(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    provider: str
    status: str
    provider_reference: str | None = None
    amount: Decimal
    created_at: datetime


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str
    created_at: datetime


class AuthLogin(BaseModel):
    email: str
    password: str


class AuthLogout(BaseModel):
    token: str


class AuthResponse(BaseModel):
    token: str
    user: UserRead
