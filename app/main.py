from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from agent.router import router as agent_router
from app.db import init_databases
from app.security import RequestBodyLimitMiddleware, SecurityHeadersMiddleware
from app.settings import settings, validate_deployment_settings
from merchant.router import catalog_router, consumer_router, merchant_router
from payments import visa_client
from payments.router import bank_router, pay_router, trust_router

# uvicorn's own logger is the one that is always wired to the console.
logger = logging.getLogger("uvicorn.error")


def ai_mode() -> str:
    """'live' only when a model can actually be called; every other state is the demo parser."""
    return "live" if not settings.demo_mode and settings.openai_api_key else "demo"


@asynccontextmanager
async def lifespan(_: FastAPI):
    validate_deployment_settings()
    init_databases()
    if ai_mode() == "live":
        logger.info("AI mode: live (%s).", settings.openai_model)
    else:
        logger.warning(
            "AI mode: demo - no model calls. Set DEMO_MODE=0 and OPENAI_API_KEY to enable the model."
        )
    if settings.auto_seed_demo:
        from seed.reset import seed_if_empty

        seed_if_empty()
    yield


app = FastAPI(
    title="Sway Skincare Commerce API",
    version="0.1.0",
    description="Grounded conversational shopping with explicit consent and TAP-shaped payment verification.",
    lifespan=lifespan,
    docs_url="/docs" if settings.api_docs_enabled else None,
    redoc_url="/redoc" if settings.api_docs_enabled else None,
    openapi_url="/openapi.json" if settings.api_docs_enabled else None,
)
if settings.https_only:
    app.add_middleware(HTTPSRedirectMiddleware)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=list(settings.allowed_hosts))
app.add_middleware(RequestBodyLimitMiddleware, max_body_bytes=settings.max_request_body_bytes)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Idempotency-Key",
        "X-Merchant-Key",
        "X-Session-Token",
    ],
)
app.add_middleware(SecurityHeadersMiddleware, hsts=settings.https_only)

app.include_router(agent_router)
app.include_router(merchant_router)
app.include_router(catalog_router)
app.include_router(consumer_router)
app.include_router(bank_router)
app.include_router(pay_router)
app.include_router(trust_router)


@app.get("/health")
def health() -> dict[str, str | bool]:
    payment_ready = True
    if settings.payment_adapter == "visa":
        try:
            visa_client.validate_configuration()
        except visa_client.VisaConfigurationError:
            payment_ready = False
    return {
        "status": "ok",
        "category": "skincare",
        "payment_mode": settings.payment_adapter,
        "payment_ready": payment_ready,
        "ai_mode": ai_mode(),
    }


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Sway Skincare Commerce API",
        "docs": "/docs",
        "health": "/health",
    }

