from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.api.v1 import auth
from app.scheduler.scheduler import init_scheduler, start_scheduler, stop_scheduler

configure_logging()
logger = get_logger("app.main")


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    app = FastAPI(
        title="NoShowGuard API",
        description="PT 노쇼 감소 웹앱 API",
        version="0.1.0",
        debug=settings.debug,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(auth.router, prefix="/api/v1")

    @app.get("/health")
    async def health_check():
        return {"status": "ok"}

    @app.on_event("startup")
    async def startup():
        init_scheduler()
        await start_scheduler()
        logger.info("startup", message="Application started")

    @app.on_event("shutdown")
    async def shutdown():
        await stop_scheduler()
        logger.info("shutdown", message="Application stopped")

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.exception("unhandled_exception", path=request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    return app


app = create_app()
