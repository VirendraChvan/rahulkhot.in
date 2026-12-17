"""Assemble structured template view-models cleanly separated from route handlers."""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Optional

from app.core.config import Settings


@dataclass(frozen=True)
class SocialLink:
    """Configured external profile link."""

    label: str
    url: str


def build_social_links(settings: Settings) -> list[SocialLink]:
    """Return only social links explicitly configured in environment settings."""
    candidates = [
        ("GitHub", settings.github_url),
        ("LinkedIn", settings.linkedin_url),
        ("X", settings.x_url),
    ]
    return [SocialLink(label=label, url=url) for label, url in candidates if url]


def build_structured_data(settings: Settings, social_links: list[SocialLink]) -> dict[str, Any]:
    """Build minimal, factual JSON-LD structured data for the website and person."""
    person: dict[str, Any] = {
        "@type": "Person",
        "@id": f"{settings.site_url}/#person",
        "name": settings.app_name,
        "url": f"{settings.site_url}/",
    }
    if settings.contact_email:
        person["email"] = f"mailto:{settings.contact_email}"
    if social_links:
        person["sameAs"] = [link.url for link in social_links]

    website: dict[str, Any] = {
        "@type": "WebSite",
        "@id": f"{settings.site_url}/#website",
        "name": settings.app_name,
        "url": f"{settings.site_url}/",
        "publisher": {"@id": f"{settings.site_url}/#person"},
    }

    return {
        "@context": "https://schema.org",
        "@graph": [website, person],
    }


def build_page_meta(
    settings: Settings,
    *,
    path: str = "/",
    title: Optional[str] = None,
    description: Optional[str] = None,
    noindex: bool = False,
) -> dict[str, Any]:
    """Build SEO, canonical, and Open Graph metadata for a page."""
    normalized_path = path if path.startswith("/") else f"/{path}"
    canonical_url = (
        f"{settings.site_url}/"
        if normalized_path == "/"
        else f"{settings.site_url}{normalized_path}"
    )
    resolved_title = title or settings.page_title
    resolved_description = description or settings.meta_description
    should_index = settings.allow_indexing and not noindex

    return {
        "title": resolved_title,
        "description": resolved_description,
        "canonical_url": canonical_url,
        "robots": "index, follow" if should_index else "noindex, nofollow",
        "og_type": "website",
        "og_title": resolved_title,
        "og_description": resolved_description,
        "og_url": canonical_url,
        "og_site_name": settings.app_name,
        "og_image": f"{settings.site_url}/static/images/og-image.png?v={settings.asset_version}",
        "og_image_alt": f"{settings.app_name} — {settings.coming_soon_headline}",
        "twitter_card": "summary_large_image",
    }


def build_base_context(
    settings: Settings,
    *,
    path: str = "/",
    title: Optional[str] = None,
    description: Optional[str] = None,
    noindex: bool = False,
) -> dict[str, Any]:
    """Assemble shared site-wide layout context for base templates."""
    social_links = build_social_links(settings)
    current_year = datetime.now(timezone.utc).year

    return {
        "site": {
            "name": settings.app_name,
            "domain": settings.site_domain,
            "url": settings.site_url,
            "asset_version": settings.asset_version,
            "current_year": current_year,
            "contact_email": settings.contact_email,
            "contact_label": settings.contact_label,
            "social_links": social_links,
        },
        "meta": build_page_meta(
            settings,
            path=path,
            title=title,
            description=description,
            noindex=noindex,
        ),
        "structured_data": build_structured_data(settings, social_links),
    }


def build_coming_soon_context(settings: Settings) -> dict[str, Any]:
    """Assemble the Coming Soon landing page view-model."""
    context = build_base_context(settings, path="/")
    context["page"] = {
        "headline": settings.coming_soon_headline,
        "description": settings.coming_soon_description,
        "status_label": settings.status_label,
    }
    return context
