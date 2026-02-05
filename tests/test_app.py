from __future__ import annotations

from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models
from app.database import Base, get_db
from app.main import create_app
from app.services import auth


def build_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app = create_app(engine_override=engine)
    app.dependency_overrides[get_db] = override_get_db

    return TestClient(app), TestSessionLocal


def login_admin(client: TestClient, db_session_factory):
    with db_session_factory() as db:
        auth.ensure_default_admin(db)
    response = client.post(
        "/auth/login",
        json={"email": auth.DEFAULT_ADMIN_EMAIL, "password": auth.DEFAULT_ADMIN_PASSWORD},
    )
    assert response.status_code == 200
    return response.json()["token"]


def test_health_endpoint():
    client, _ = build_client()
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_admin_and_storefront_flow():
    client, session_factory = build_client()
    token = login_admin(client, session_factory)

    category_response = client.post(
        "/admin/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Bijuterii", "description": "3D"},
    )
    assert category_response.status_code == 200
    category_id = category_response.json()["id"]

    product_response = client.post(
        "/admin/products",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Inel 3D",
            "description": "Inel",
            "price": 120.5,
            "active": True,
            "category_id": category_id,
        },
    )
    assert product_response.status_code == 200

    list_products = client.get("/products")
    assert list_products.status_code == 200
    assert len(list_products.json()) == 1

    order_response = client.post(
        "/orders",
        json={
            "customer_name": "Ana",
            "customer_email": "ana@example.com",
            "items": [{"product_id": product_response.json()["id"], "quantity": 2}],
        },
    )
    assert order_response.status_code == 201
    order_id = order_response.json()["id"]

    payment_init = client.post("/payments/init", json={"order_id": order_id, "provider": "dummy"})
    assert payment_init.status_code == 200

    payment_confirm = client.post(f"/payments/{payment_init.json()['id']}/confirm")
    assert payment_confirm.status_code == 200
    assert payment_confirm.json()["status"] == "paid"


def test_session_expiration():
    client, session_factory = build_client()
    token = login_admin(client, session_factory)

    with session_factory() as db:
        session = db.scalar(select(models.UserSession).where(models.UserSession.token == token))
        session.expires_at = datetime.utcnow() - timedelta(seconds=1)
        db.commit()

    response = client.post(
        "/admin/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Test", "description": ""},
    )
    assert response.status_code == 401


def test_web_pages_render():
    client, session_factory = build_client()
    response = client.get("/")
    assert response.status_code == 200
    assert "Magazinul nostru" in response.text

    with session_factory() as db:
        auth.ensure_default_admin(db)

    login_response = client.post(
        "/auth/admin/login",
        data={"email": auth.DEFAULT_ADMIN_EMAIL, "password": auth.DEFAULT_ADMIN_PASSWORD},
        follow_redirects=False,
    )
    assert login_response.status_code == 303
    admin_page = client.get("/admin", cookies=login_response.cookies)
    assert admin_page.status_code == 200
    assert "Administrare" in admin_page.text
