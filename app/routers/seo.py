"""Search engine discovery and browser icon routes."""

from xml.sax.saxutils import escape

from fastapi import APIRouter, Request, Response
from fastapi.responses import FileResponse, PlainTextResponse

from app.core.config import STATIC_DIR

router = APIRouter(tags=["seo"])


@router.get("/favicon.ico", include_in_schema=False)
async def favicon_ico() -> Response:
    """Serve root favicon.ico for browsers requesting the legacy root path."""
    icon_path = STATIC_DIR / "images" / "favicon.ico"
    if icon_path.is_file():
        return FileResponse(path=icon_path, media_type="image/x-icon")
    return Response(status_code=204)


@router.get("/robots.txt", response_class=PlainTextResponse, include_in_schema=False)
async def robots_txt(request: Request) -> PlainTextResponse:
    """Serve dynamic robots.txt based on indexing configuration."""
    settings = request.app.state.settings
    if not settings.allow_indexing:
        content = "User-agent: *\nDisallow: /\n"
    else:
        content = (
            "User-agent: *\n"
            "Allow: /\n\n"
            f"Sitemap: {settings.site_url}/sitemap.xml\n"
        )
    return PlainTextResponse(content=content, media_type="text/plain; charset=utf-8")


@router.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml(request: Request) -> Response:
    """Serve a valid XML sitemap for the canonical site URL."""
    settings = request.app.state.settings
    root_url = escape(f"{settings.site_url}/")
    xml_body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{root_url}</loc>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    return Response(content=xml_body, media_type="application/xml; charset=utf-8")
