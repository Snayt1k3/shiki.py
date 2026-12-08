import pytest

from shikimori.client import Shikimori
from shikimori.exceptions import RequestError


class CaptureRequest:
    """Keeps HTTP method and parameters of the last request"""

    async def make_request(self, method, **kwargs):
        self.method = method
        self.kwargs = kwargs
        return RequestError("Test Message", 404)


@pytest.mark.parametrize(
    "endpoint, name, args, method, path, payload",
    [
        (
            "abuseRequest",
            "AsReview",
            (1, 2),
            "POST",
            "/api/v2/abuse_requests/convert_review",
            {"json": {"topic_id": 1, "comment_id": 2}},
        ),
        (
            "achievement",
            "list",
            (1,),
            "GET",
            "/api/achievements",
            {"params": {"user_id": 1}},
        ),
        ("constant", "animes", (), "GET", "/api/constants/anime", {}),
        ("constant", "mangas", (), "GET", "/api/constants/manga", {}),
        ("constant", "user_rates", (), "GET", "/api/constants/user_rate", {}),
        ("constant", "clubs", (), "GET", "/api/constants/club", {}),
        ("dialog", "ById", ("user_1",), "GET", "/api/dialogs/user_1", {}),
        ("dialog", "delete", ("user_1",), "DELETE", "/api/dialogs/user_1", {}),
        (
            "favorite",
            "reorder",
            (1, 0),
            "POST",
            "/api/favorites/1/reorder",
            {"json": {"new_index": 0}},
        ),
        ("people", "ById", (1,), "GET", "/api/people/1", {}),
        (
            "people",
            "search",
            ("miyazaki", "producer"),
            "GET",
            "/api/people/search",
            {"params": {"search": "miyazaki", "kind": "producer"}},
        ),
    ],
)
async def test_request_url(endpoint, name, args, method, path, payload):
    client = getattr(Shikimori(user_agent="test", base_url="https://test"), endpoint)
    client._request = request = CaptureRequest()

    await getattr(client, name)(*args)

    assert request.method == method
    assert request.kwargs.pop("url") == f"https://test{path}"
    request.kwargs.pop("headers")
    assert request.kwargs == payload
