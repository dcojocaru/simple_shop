from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.orm import sessionmaker

from app.database import Base, engine as default_engine
from app.dependencies import plugin_registry
from app.routers import admin, auth, payments, storefront, web
from app.services import auth as auth_service


def create_app(engine_override=None) -> FastAPI:
    active_engine = engine_override or default_engine
    session_factory = sessionmaker(bind=active_engine, autoflush=False, autocommit=False)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(bind=active_engine)
        with session_factory() as db:
            auth_service.ensure_default_admin(db)
        plugin_registry.run_startup()
        yield

    app = FastAPI(title="Simple Shop", version="0.1.0", lifespan=lifespan)

    app.include_router(web.router)
    app.include_router(auth.router)
    app.include_router(storefront.router)
    app.include_router(payments.router)
    app.include_router(admin.router)

    @app.get("/api/health")
    def health():
        return {"status": "ok", "message": "Simple Shop API"}

    return app


app = create_app()
