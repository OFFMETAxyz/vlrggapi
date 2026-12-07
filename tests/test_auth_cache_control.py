"""Fork-only: behind Bearer auth, no response is marked storable by a shared cache."""
import pytest
from httpx import ASGITransport, AsyncClient
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from utils.auth_middleware import APIKeyMiddleware, _private_cache_control
from utils.constants import CONDITIONAL_CACHE_CONTROL


def test_upstream_shared_cache_policy_becomes_private():
    out = _private_cache_control(CONDITIONAL_CACHE_CONTROL)
    directives = [d.strip().lower() for d in out.split(",")]
    assert directives[0] == "private"
    assert "public" not in directives
    assert not any(d.startswith("s-maxage") for d in directives)
    assert "max-age=30" in directives


def test_no_store_is_kept():
    assert _private_cache_control("no-store") == "private, no-store"


def _app():
    async def cached(request):
        return JSONResponse({"ok": True}, headers={"Cache-Control": CONDITIONAL_CACHE_CONTROL})

    async def plain(request):
        return JSONResponse({"ok": True})

    app = Starlette(routes=[Route("/cached", cached), Route("/plain", plain)])
    app.add_middleware(APIKeyMiddleware)
    return app


@pytest.mark.asyncio
async def test_authenticated_cached_read_is_private(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "k")
    async with AsyncClient(transport=ASGITransport(app=_app()), base_url="http://t") as c:
        r = await c.get("/cached", headers={"Authorization": "Bearer k"})
        assert r.status_code == 200
        cc = r.headers["cache-control"].lower()
        assert cc.startswith("private")
        assert "public" not in cc and "s-maxage" not in cc

        plain = await c.get("/plain", headers={"Authorization": "Bearer k"})
        assert "cache-control" not in plain.headers

        denied = await c.get("/cached")
        assert denied.status_code == 401
