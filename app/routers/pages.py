"""HTML page routes."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from app.core.templates import templates
from app.services.site_context import build_coming_soon_context

router = APIRouter(tags=["pages"])


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def coming_soon_page(request: Request) -> HTMLResponse:
    """Render the server-side Coming Soon landing page."""
    settings = request.app.state.settings
    context = build_coming_soon_context(settings)
    return templates.TemplateResponse(
        request=request,
        name="pages/coming_soon.html",
        context=context,
    )
