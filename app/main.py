<<<<<<< HEAD
import asyncio
import logging
=======
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
<<<<<<< HEAD
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.database import AsyncSessionLocal, init_db
from app.core.middleware import RequestLoggerMiddleware

# ROUTERS
from app.modules.admin import admin_router
from app.modules.auth import auth_router
from app.modules.billing import billing_router
from app.modules.billing.scheduler import check_subscription_expiry
from app.modules.exam import router as exam_router
from app.modules.ielts_listening import ielts_listening
from app.modules.ielts_listening.audio_upload import (
    audio_router as ielts_listening_audio,
)
from app.modules.ielts_reading import ielts_reading
from app.modules.location.router import router as location_router
from app.modules.notifications import not_router
from app.modules.quota import quota_router
from app.modules.quota.service import QuotaService
from app.modules.users import users_router

# ════════════════════════════════════════════════════════════════
# LOGGING
# ════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
)

logger = logging.getLogger(__name__)

# ════════════════════════════════════════════════════════════════
# BACKGROUND TASKS
# ════════════════════════════════════════════════════════════════


async def subscription_checker_loop():
    """
    Background worker for:
    - subscription expiry checks
    - quota resets
    """

    while True:
        try:
            async with AsyncSessionLocal() as db:
                results = await check_subscription_expiry(db)

                logger.info(
                    "Subscription check completed",
                    extra={"results": results},
                )

            async with AsyncSessionLocal() as db:
                reset_count = await QuotaService.reset_expired(db)

                if reset_count:
                    logger.info(
                        "Quota reset completed",
                        extra={"reset_count": reset_count},
                    )

        except asyncio.CancelledError:
            logger.warning("Subscription checker cancelled")
            break

        except Exception:
            logger.exception("Error in subscription checker")

        await asyncio.sleep(3600)


# ════════════════════════════════════════════════════════════════
# LIFESPAN
# ════════════════════════════════════════════════════════════════
=======
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select

from app.core.config import settings
from app.core.database import init_db, AsyncSessionLocal
from app.modules.auth.models import Role
from app.modules.auth import auth_router
from app.modules.users import users_router
from app.modules.notifications import not_router
from app.modules.billing import billing_router
from app.modules.ielts_reading import ielts_router


# ══════════════════════════════════════════════════════════════════════
# LIFESPAN
# ══════════════════════════════════════════════════════════════════════


async def _seed_roles() -> None:
    """Ensure default roles exist in the database."""
    async with AsyncSessionLocal() as db:
        for name, desc in [
            ("USER", "Default user"),
            ("ADMIN", "System administrator"),
        ]:
            result = await db.execute(select(Role).where(Role.name == name))
            if not result.scalar_one_or_none():
                db.add(Role(name=name, description=desc))
        await db.commit()
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6


@asynccontextmanager
async def lifespan(app: FastAPI):
<<<<<<< HEAD
    logger.info("Starting Lexis Backend API...")

    await init_db()
    logger.info("Database initialized")

    checker_task = asyncio.create_task(subscription_checker_loop())

    logger.info("Background subscription checker started")

    yield

    logger.info("Shutting down application...")

    checker_task.cancel()

    try:
        await checker_task
    except asyncio.CancelledError:
        logger.info("Background checker stopped")


# ════════════════════════════════════════════════════════════════
# FASTAPI APP
# ════════════════════════════════════════════════════════════════
=======
    await init_db()
    print("✅ Database initialized.")
    await _seed_roles()
    print("✅ Default roles seeded.")
    yield
    # Shutdown: kerak bo'lsa bu yerga cleanup yoziladi
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

app = FastAPI(
    title="Lexis Backend API",
    version="1.0.0",
    lifespan=lifespan,
<<<<<<< HEAD
    docs_url="/api/v1/docs" if settings.DEBUG else None,
    redoc_url="/api/v1/redoc" if settings.DEBUG else None,
    description=("Lexis is an AI-powered IELTS and CEFR preparation platform."),
)

# ════════════════════════════════════════════════════════════════
# CORS
# ════════════════════════════════════════════════════════════════

origins = list(
    set(
        [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "https://lexis.uz",
            "https://app.lexis.uz",
            "https://api.lexis.uz",
            *(settings.ALLOWED_ORIGINS or []),
        ]
    )
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
=======
    description=(
        "Lexis is an AI-powered speaking practice platform designed for IELTS and CEFR preparation.\n"
        "It simulates real exam conditions, analyzes speech in real-time, and provides instant feedback "
        "on fluency, vocabulary, grammar, and pronunciation.\n"
        "The API manages users, speaking sessions, AI scoring, progress tracking, and performance analytics."
    ),
)

# ══════════════════════════════════════════════════════════════════════
# MIDDLEWARE
# ══════════════════════════════════════════════════════════════════════

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://lexis.uz",
    "https://app.lexis.uz",
    "https://api.lexis.uz",
    *settings.ALLOWED_ORIGINS,
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(set(origins)),
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

<<<<<<< HEAD
# ════════════════════════════════════════════════════════════════
# CUSTOM MIDDLEWARE
# ════════════════════════════════════════════════════════════════

app.add_middleware(RequestLoggerMiddleware)

# ════════════════════════════════════════════════════════════════
# STATIC FILES
# ════════════════════════════════════════════════════════════════

class PublicStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope):
        if path.replace("\\", "/").startswith("payment-proofs/"):
            raise StarletteHTTPException(status_code=404)
        return await super().get_response(path, scope)


os.makedirs("static/audio", exist_ok=True)

app.mount(
    "/static",
    PublicStaticFiles(directory="static"),
    name="static",
)

# ════════════════════════════════════════════════════════════════
# ROUTERS
# ════════════════════════════════════════════════════════════════

API_PREFIX = "/api/v1"

routers = [
    auth_router,
    users_router,
    admin_router,
    location_router,
    quota_router,
    billing_router,
    not_router,
    exam_router,
    ielts_reading,
    ielts_listening,
    ielts_listening_audio,
]

for router in routers:
    app.include_router(router, prefix=API_PREFIX)

# ════════════════════════════════════════════════════════════════
# EXCEPTION HANDLERS
# ════════════════════════════════════════════════════════════════


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
=======
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.JWT_SECRET,
)

# ══════════════════════════════════════════════════════════════════════
# STATIC FILES
# ══════════════════════════════════════════════════════════════════════

os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# ══════════════════════════════════════════════════════════════════════
# ROUTERS
# ══════════════════════════════════════════════════════════════════════

API_PREFIX = "/api/v1"

for r in [
    auth_router,
    users_router,
    not_router,
    billing_router,
    ielts_router,
]:
    app.include_router(r, prefix=API_PREFIX)

# ══════════════════════════════════════════════════════════════════════
# EXCEPTION HANDLERS
# ══════════════════════════════════════════════════════════════════════


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            "error": {
                "status_code": exc.status_code,
                "detail": exc.detail,
                "path": str(request.url),
<<<<<<< HEAD
            },
=======
            }
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        },
    )


@app.exception_handler(Exception)
<<<<<<< HEAD
async def global_exception_handler(
    request: Request,
    exc: Exception,
):
    logger.exception(
        "Unhandled server error",
        extra={
            "path": str(request.url),
            "method": request.method,
        },
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
=======
async def global_exception_handler(request: Request, exc: Exception):
    print(f"❌ Unexpected error: {exc}")
    return JSONResponse(
        status_code=500,
        content={
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
            "error": {
                "status_code": 500,
                "detail": "Internal Server Error",
                "path": str(request.url),
<<<<<<< HEAD
            },
=======
            }
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
        },
    )


<<<<<<< HEAD
# ════════════════════════════════════════════════════════════════
# HEALTH CHECKS
# ════════════════════════════════════════════════════════════════


@app.get("/", include_in_schema=False)
async def root():
    return {
        "success": True,
        "message": "🚀 Lexis Backend API is running",
        "version": "1.0.0",
=======
# ══════════════════════════════════════════════════════════════════════
# HEALTH
# ══════════════════════════════════════════════════════════════════════


@app.get("/", tags=["System"], include_in_schema=False)
async def root():
    return {
        "message": "🚀 Lexis Backend API is running!",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
    }


@app.get("/health", tags=["System"])
async def health_check():
<<<<<<< HEAD
    try:
        async with AsyncSessionLocal() as db:
            await db.execute(text("SELECT 1"))

        return {
            "success": True,
            "status": "healthy",
            "database": "connected",
        }

    except Exception:
        logger.exception("Health check failed")

        return JSONResponse(
            status_code=503,
            content={
                "success": False,
                "status": "unhealthy",
                "database": "disconnected",
            },
        )


# ════════════════════════════════════════════════════════════════
# DEV ENTRYPOINT
# ════════════════════════════════════════════════════════════════
=======
    return {"status": "ok", "database": "connected"}

>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6

if __name__ == "__main__":
    import uvicorn

<<<<<<< HEAD
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
=======
    uvicorn.run(app, host="0.0.0.0", port=8000)
>>>>>>> 5158a7216ef08457b429539c47b16fd359fc2cd6
