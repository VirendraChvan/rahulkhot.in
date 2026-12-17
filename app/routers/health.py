"""Operational health check endpoint."""

from fastapi import APIRouter, Request

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(request: Request) -> dict[str, str]:
    """Return service health status for Render and uptime monitors."""
    settings = request.app.state.settings
    return {
        "status": "ok",
        "service": settings.site_domain,
    }
