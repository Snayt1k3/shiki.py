import json

import pytest

from tests.fixtures.unit.api_client import FakeRequest
from shikimori.constants import SHIKIMORI_URL
from shikimori.enums import (
    OrderEnum,
    SortOrderEnum,
    UserRateOrderFieldEnum,
    UserRateOrderInputType,
)
from shikimori.exceptions import RequestError


@pytest.mark.asyncio
async def test_animes_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.animes("123")
    assert response == {}


@pytest.mark.asyncio
async def test_animes_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.animes("123")
    assert isinstance(response, RequestError)


@pytest.mark.asyncio
async def test_characters_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.characters("123")
    assert response == {}


@pytest.mark.asyncio
async def test_characters_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.characters("123")
    assert isinstance(response, RequestError)


@pytest.mark.asyncio
async def test_contests_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.contests("123")
    assert response == {}


@pytest.mark.asyncio
async def test_contests_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.contests("123")
    assert isinstance(response, RequestError)


@pytest.mark.asyncio
async def test_currentUser_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.currentUser("123")
    assert response == {}


@pytest.mark.asyncio
async def test_currentUser_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.currentUser("123")
    assert isinstance(response, RequestError)


@pytest.mark.asyncio
async def test_genres_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.genres("123", "1231")
    assert response == {}


@pytest.mark.asyncio
async def test_genres_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.genres("123", "1234")
    assert isinstance(response, RequestError)


@pytest.mark.asyncio
async def test_mangas_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.mangas("123")
    assert response == {}


@pytest.mark.asyncio
async def test_mangas_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.mangas("123")
    assert isinstance(response, RequestError)


@pytest.mark.asyncio
async def test_people_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.people("123")
    assert response == {}


@pytest.mark.asyncio
async def test_people_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.people("123")
    assert isinstance(response, RequestError)


@pytest.mark.asyncio
async def test_userRates_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.userRates("123")
    assert response == {}


@pytest.mark.asyncio
async def test_userRates_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.userRates("123")
    assert isinstance(response, RequestError)


@pytest.mark.asyncio
async def test_users_success(graphql_client):
    graphql_client._request = FakeRequest({})
    response = await graphql_client.users("123")
    assert response == {}


@pytest.mark.asyncio
async def test_users_error(graphql_client):
    graphql_client._request = FakeRequest(RequestError("Test Message", 404))
    response = await graphql_client.users("123")
    assert isinstance(response, RequestError)


class CaptureRequest:
    """Keeps the request body as it would be sent over HTTP"""

    async def make_request(self, method, **kwargs):
        self.body = json.loads(json.dumps(kwargs["json"]))
        return {}


@pytest.fixture
def capture(graphql_client):
    graphql_client._request = CaptureRequest()
    return graphql_client._request


def test_default_url():
    assert SHIKIMORI_URL == "https://shikimori.io"


async def test_animes_origin_and_order(graphql_client, capture):
    await graphql_client.animes("{id}", origin="manga", order=OrderEnum.UPDATED_AT_DESC)
    assert "$origin: OriginString" in capture.body["query"]
    assert capture.body["variables"]["origin"] == "manga"
    assert capture.body["variables"]["order"] == "updated_at_desc"


async def test_characters_ids_is_string(graphql_client, capture):
    await graphql_client.characters("{id}", ids="1,2")
    assert "$ids: String" in capture.body["query"]
    assert capture.body["variables"]["ids"] == "1,2"


async def test_currentUser_query(graphql_client, capture):
    await graphql_client.currentUser("{id}")
    assert "".join(capture.body["query"].split()) == "query{currentUser{id}}"


async def test_userRates_target_type_is_optional(graphql_client, capture):
    await graphql_client.userRates("{id}")
    assert "UserRateTargetTypeEnum!" not in capture.body["query"]


@pytest.mark.parametrize(
    "field, order",
    [(UserRateOrderFieldEnum.UPDATED_AT, SortOrderEnum.DESC), ("updated_at", "desc")],
)
async def test_userRates_order(graphql_client, capture, field, order):
    await graphql_client.userRates("{id}", order=UserRateOrderInputType(field, order))
    assert capture.body["variables"]["order"] == {
        "field": "updated_at",
        "order": "desc",
    }


@pytest.mark.parametrize("method", ["contests", "people", "users"])
@pytest.mark.parametrize(
    "ids, expected", [("1, 2", ["1", "2"]), (["1", "2"], ["1", "2"]), (None, None)]
)
async def test_ids_sent_as_list(graphql_client, capture, method, ids, expected):
    await getattr(graphql_client, method)("{id}", ids=ids)
    assert capture.body["variables"]["ids"] == expected
