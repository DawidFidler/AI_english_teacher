"""Installable app files (feature 003, specs/003-installable-app/contracts/pwa.md)."""

import pytest
from fastapi.testclient import TestClient

ICONS = [
    "/img/icons/icon-180.png",
    "/img/icons/icon-192.png",
    "/img/icons/icon-512.png",
    "/img/icons/icon-maskable-512.png",
]


def test_manifest_has_app_identity(client: TestClient):
    response = client.get("/manifest.json")

    assert response.status_code == 200
    assert "application/json" in response.headers["content-type"]
    manifest = response.json()
    assert manifest["name"] == "AI English Teacher"
    assert manifest["short_name"] == "Fidgy"
    assert manifest["start_url"] == "/"
    assert manifest["scope"] == "/"
    assert manifest["display"] == "standalone"
    assert manifest["theme_color"] == manifest["background_color"] == "#EEEDFE"
    sizes = {icon["sizes"] for icon in manifest["icons"]}
    assert {"192x192", "512x512"} <= sizes
    assert any(icon.get("purpose") == "maskable" for icon in manifest["icons"])


def test_manifest_icons_exist(client: TestClient):
    for icon in client.get("/manifest.json").json()["icons"]:
        assert client.get(icon["src"]).status_code == 200, icon["src"]


def test_service_worker_is_javascript_at_root(client: TestClient):
    response = client.get("/sw.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert "fidgy-offline-v" in response.text


def test_offline_page_has_retry_button(client: TestClient):
    response = client.get("/offline.html")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert 'id="retry"' in response.text


@pytest.mark.parametrize("path", ICONS)
def test_icons_are_png(client: TestClient, path: str):
    response = client.get(path)

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content[:8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.parametrize("path", ["/manifest.json", "/sw.js", "/offline.html", "/"])
def test_app_files_are_never_served_stale(client: TestClient, path: str):
    # FR-010/FR-011: the browser must re-check every app file, so updates arrive at once.
    assert client.get(path).headers["cache-control"] == "no-cache"


def test_index_links_manifest_and_apple_icon(client: TestClient):
    html = client.get("/").text

    assert '<link rel="manifest" href="/manifest.json">' in html
    assert 'rel="apple-touch-icon" href="/img/icons/icon-180.png"' in html
    assert '<meta name="apple-mobile-web-app-title" content="Fidgy">' in html
