from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import ingest_samples, router
from app.core.config import get_settings
from app.db.session import Base, SessionLocal, engine
from app.models.models import Workspace


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        workspace = db.query(Workspace).first()
        if not workspace:
            workspace = Workspace(name="Forge AI")
            db.add(workspace)
            db.commit()
        if get_settings().demo_mode:
            ingest_samples(db, workspace.id)
    finally:
        db.close()
    yield


settings = get_settings()
app = FastAPI(title="Orbit API", version="0.2.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router)
