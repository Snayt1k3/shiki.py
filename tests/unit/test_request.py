from unittest import mock

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from tests.fixtures.unit.api_client import FakeResponse


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ["method", "kwargs"],
    [
        ("GET", {"params": {"some": 123}}),
        ("POST", {"json": {}}),
        ("PATCH", {"json": {}}),
        ("DELETE", {"json": {}}),
    ],
)
async def test_request(request_client, method, kwargs):
    resp = FakeResponse({"some_key": "some_value"})

    with mock.patch(f"aiohttp.ClientSession.request", return_value=resp):
        response = await request_client.make_request(
            method, url="https://url", **kwargs
        )
    assert response == {"some_key": "some_value"}


@pytest.mark.parametrize("status", [200, 204])
async def test_request_empty_body(request_client, status):
    async def handler(request):
        return web.Response(status=status)

    app = web.Application()
    app.router.add_delete("/", handler)

    async with TestServer(app) as server:
        response = await request_client.make_request(
            "DELETE", url=server.make_url("/"), headers={}
        )
    assert response is None
