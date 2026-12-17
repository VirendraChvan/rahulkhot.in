"""FastAPI application entrypoint and factory."""

import logging
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import STATIC_DIR, Settings, get_settings
from app.core.templates import templates
from app.routers import health, pages, seo
from app.services.site_context import build_base_context

logger = logging.getLogger(__name__)


def _prefers_json(request: Request) -> bool:
    """Return True when the caller explicitly asks for a JSON response."""
    accept = request.headers.get("accept", "").lower()
    return "application/json" in accept and "text/html" not in accept


def create_app(settings: Optional[Settings] = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    resolved_settings = settings or get_settings()

    application = FastAPI(
        title=resolved_settings.app_name,
        docs_url="/docs" if resolved_settings.debug else None,
        redoc_url=None,
        openapi_url="/openapi.json" if resolved_settings.debug else None,
    )
    application.state.settings = resolved_settings

    # Mount static assets (CSS, JS, self-hosted fonts, images)
    application.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @application.middleware("http")
    async def add_security_and_cache_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        response.headers.setdefault(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        if request.url.path.startswith("/static/") and resolved_settings.is_production:
            response.headers.setdefault("Cache-Control", "public, max-age=86400")
        return response

    @application.exception_handler(StarletteHTTPException)
    async def http_exception_handler(
        request: Request, exc: StarletteHTTPException
    ):
        if _prefers_json(request):
            return JSONResponse(
                status_code=exc.status_code,
                content={"detail": exc.detail},
            )

        if exc.status_code == 404:
            context = build_base_context(
                resolved_settings,
                path=request.url.path,
                title=f"Page Not Found — {resolved_settings.app_name}",
                description="The requested page could not be found.",
                noindex=True,
            )
            return templates.TemplateResponse(
                request=request,
                name="errors/404.html",
                context=context,
                status_code=404,
            )

        context = build_base_context(
            resolved_settings,
            path=request.url.path,
            title=f"Error {exc.status_code} — {resolved_settings.app_name}",
            description="An unexpected error occurred while processing the request.",
            noindex=True,
        )
        return templates.TemplateResponse(
            request=request,
            name="errors/500.html",
            context=context,
            status_code=exc.status_code,
        )

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error on %s", request.url.path, exc_info=exc)
        if _prefers_json(request):
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"},
            )

        context = build_base_context(
            resolved_settings,
            path=request.url.path,
            title=f"Server Error — {resolved_settings.app_name}",
            description="The server encountered an unexpected issue.",
            noindex=True,
        )
        return templates.TemplateResponse(
            request=request,
            name="errors/500.html",
            context=context,
            status_code=500,
        )

    application.include_router(health.router)
    application.include_router(seo.router)
    application.include_router(pages.router)

    return application


app = create_app()
