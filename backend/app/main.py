"""
FastAPI entrypoint for Bangla Scam Shield.

Runs 100% locally with zero third-party AI inference calls and zero raw message logging.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.api.routes import router as api_router
from backend.app.core.config import (
    ALLOWED_ORIGINS,
    APP_NAME,
    APP_VERSION,
    FRONTEND_DIST_DIR,
)
from backend.app.services.predictor import predictor

# Minimal operational logging; never logs request bodies or message text
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("bangla_scam_shield")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    loaded = predictor.load()
    if loaded:
        logger.info(
            "Loaded local ML model: %s (v%s)",
            predictor.model_name,
            predictor.model_version,
        )
    else:
        logger.warning(
            "Local ML model artifact not found yet. Run `python -m backend.ml.train`."
        )
    yield


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=(
        "Local Machine Learning scam & phishing detection API for Bangla, Banglish, "
        "English, and mixed-language messages. Developed by RAFEUL."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.exception_handler(Exception)
async def safe_unhandled_exception_handler(_request: Request, _exc: Exception):
    # Return sanitized error without echoing raw message payloads
    logger.error("Unhandled internal server error occurred during request processing.")
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal processing error occurred. Please try again."},
    )


app.include_router(api_router)

# Serve built React production bundle with SPA deep-link fallback if present
if FRONTEND_DIST_DIR.exists() and (FRONTEND_DIST_DIR / "index.html").exists():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        candidate = (FRONTEND_DIST_DIR / full_path).resolve()
        if full_path and candidate.is_file() and FRONTEND_DIST_DIR.resolve() in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST_DIR / "index.html")
