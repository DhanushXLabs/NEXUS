"""Deployment smoke checks: static frontend serving, SPA fallback, CORS, API routes."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient

from app.main import SERVE_STATIC, app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_is_json(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_unknown_api_returns_json_404(client):
    r = client.get("/api/this-does-not-exist")
    assert r.status_code == 404
    assert "application/json" in r.headers["content-type"]


def test_local_cors_allowed(client):
    r = client.options(
        "/api/health",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert r.status_code == 200
    assert r.headers.get("access-control-allow-origin") == "http://127.0.0.1:5173"


@pytest.mark.skipif(not SERVE_STATIC, reason="frontend/dist not built")
def test_root_serves_built_frontend(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert '<div id="root"></div>' in r.text


@pytest.mark.skipif(not SERVE_STATIC, reason="frontend/dist not built")
def test_spa_fallback_for_report_route(client):
    r = client.get("/report/507f1f77bcf86cd799439011")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert '<div id="root"></div>' in r.text


@pytest.mark.skipif(not SERVE_STATIC, reason="frontend/dist not built")
def test_built_bundle_references_no_localhost_api(client):
    r = client.get("/")
    assert "127.0.0.1:8000" not in r.text
