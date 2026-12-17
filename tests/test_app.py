"""Integration and configuration tests for rahulkhot.in."""

from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from main import app as root_asgi_app


class ComingSoonAppTests(unittest.TestCase):
    """Verify server-rendered pages, SEO routes, headers, and config options."""

    def setUp(self) -> None:
        self.default_app = create_app(Settings())
        self.client = TestClient(self.default_app)

    def test_home_page_renders_required_content_and_seo(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])

        html = response.text
        self.assertIn("Rahul Khot", html)
        self.assertIn("Coming Soon", html)
        self.assertIn("Under Construction", html)
        self.assertIn('rel="canonical" href="https://rahulkhot.in/"', html)
        self.assertIn('property="og:title" content="Rahul Khot — Coming Soon"', html)
        self.assertIn('property="og:url" content="https://rahulkhot.in/"', html)
        self.assertIn("og-image.png", html)
        self.assertIn("favicon.svg", html)
        self.assertIn("All rights reserved.", html)

        # Ensure no unconfigured contact email or social link placeholders render
        self.assertNotIn("mailto:", html)
        self.assertNotIn("data-copy-email", html)

    def test_home_page_renders_configured_contact_and_social_links(self) -> None:
        configured_settings = Settings(
            contact_email="contact@rahulkhot.in",
            github_url="https://github.com/example-profile",
        )
        client = TestClient(create_app(configured_settings))
        response = client.get("/")
        self.assertEqual(response.status_code, 200)

        html = response.text
        self.assertIn('href="mailto:contact@rahulkhot.in"', html)
        self.assertIn('data-copy-email="contact@rahulkhot.in"', html)
        self.assertIn("https://github.com/example-profile", html)

    def test_health_endpoint(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"status": "ok", "service": "rahulkhot.in"},
        )

    def test_robots_txt_indexing_enabled_and_disabled(self) -> None:
        res_allow = self.client.get("/robots.txt")
        self.assertEqual(res_allow.status_code, 200)
        self.assertIn("Allow: /", res_allow.text)
        self.assertIn("Sitemap: https://rahulkhot.in/sitemap.xml", res_allow.text)

        noindex_app = create_app(Settings(allow_indexing=False))
        res_disallow = TestClient(noindex_app).get("/robots.txt")
        self.assertEqual(res_disallow.status_code, 200)
        self.assertIn("Disallow: /", res_disallow.text)
        self.assertNotIn("Allow: /", res_disallow.text)

    def test_sitemap_xml_is_valid(self) -> None:
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/xml", response.headers["content-type"])

        root = ET.fromstring(response.text)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [el.text for el in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(locs, ["https://rahulkhot.in/"])

    def test_static_assets_and_favicon_served(self) -> None:
        for path in [
            "/favicon.ico",
            "/static/css/tokens.css",
            "/static/css/base.css",
            "/static/css/coming_soon.css",
            "/static/js/main.js",
            "/static/images/favicon.svg",
            "/static/images/og-image.png",
        ]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, f"Failed static path: {path}")

    def test_not_found_html_and_json_responses(self) -> None:
        html_res = self.client.get("/nonexistent-page")
        self.assertEqual(html_res.status_code, 404)
        self.assertIn("text/html", html_res.headers["content-type"])
        self.assertIn("Page not found", html_res.text)
        self.assertIn('name="robots" content="noindex, nofollow"', html_res.text)

        json_res = self.client.get(
            "/nonexistent-page",
            headers={"Accept": "application/json"},
        )
        self.assertEqual(json_res.status_code, 404)
        self.assertEqual(json_res.json(), {"detail": "Not Found"})

    def test_security_headers_present(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.headers.get("x-content-type-options"), "nosniff")
        self.assertEqual(response.headers.get("x-frame-options"), "DENY")
        self.assertEqual(
            response.headers.get("referrer-policy"),
            "strict-origin-when-cross-origin",
        )

    def test_settings_from_env_and_normalization(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            env_path = Path(tmpdir) / ".env"
            env_path.write_text(
                "SITE_URL=https://rahulkhot.in/\n"
                "CONTACT_EMAIL=   \n"
                "ALLOW_INDEXING=false\n",
                encoding="utf-8",
            )
            loaded = Settings.from_env(env_file=env_path)
            self.assertEqual(loaded.site_url, "https://rahulkhot.in")
            self.assertIsNone(loaded.contact_email)
            self.assertFalse(loaded.allow_indexing)

    def test_root_main_module_exports_working_asgi_app(self) -> None:
        client = TestClient(root_asgi_app)
        response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")


if __name__ == "__main__":
    unittest.main()
