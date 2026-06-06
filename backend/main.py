from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager

from config import settings
from database import Base, engine
from middleware.rate_limiter import rate_limit_middleware
from middleware.error_handler import register_error_handlers

from models import user, donor, patient, blood_request, match, donation_history  # noqa

from routers import auth, donors, patients, requests, matches, dashboard, bot


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="LifeLink AI",
    description="Intelligent Blood Donation & Care Coordination Platform",
    version="1.0.0",
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
    lifespan=lifespan,
)

register_error_handlers(app)
app.middleware("http")(rate_limit_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

if settings.is_production:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["yourdomain.com"])

PREFIX = "/api/v1"
app.include_router(auth.router,      prefix=PREFIX)
app.include_router(donors.router,    prefix=PREFIX)
app.include_router(patients.router,  prefix=PREFIX)
app.include_router(requests.router,  prefix=PREFIX)
app.include_router(matches.router,   prefix=PREFIX)
app.include_router(dashboard.router, prefix=PREFIX)
app.include_router(bot.router,       prefix=PREFIX)


@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.APP_ENV}