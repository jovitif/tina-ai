
import pytest
from unittest.mock import Mock, patch
import requests
from app.integrations.meta_client import MetaClient, MetaAPIError


@pytest.fixture
def client():
    return MetaClient(
        access_token="test-token",
        api_version="v23.0"
    )


@patch("app.integrations.meta_client.requests.Session")
def test_initializes_session_with_authorization(mock_session):
    MetaClient("test-token", "v23.0")

    session = mock_session.return_value

    session.headers.update.assert_called_once_with({
        "Authorization": "Bearer test-token"
    })


def test_builds_correct_url_and_sends_params(client):
    response = Mock()
    response.status_code = 200
    response.json.return_value = {"data": []}

    client.session.get = Mock(return_value=response)

    result = client.get(
        "/me/posts",
        params={"limit": 10}
    )

    client.session.get.assert_called_once_with(
        "https://graph.facebook.com/v23.0/me/posts",
        params={"limit": 10},
        timeout=30
    )

    assert result == {"data": []}


def test_returns_valid_json(client):
    response = Mock()
    response.status_code = 200
    response.json.return_value = {"data": [{"id": "123"}]}

    client.session.get = Mock(return_value=response)

    result = client.get("me/posts")

    assert result == {"data": [{"id": "123"}]}


def test_raises_error_for_http_error(client):
    response = Mock()
    response.status_code = 500
    response.json.return_value = {}

    client.session.get = Mock(return_value=response)

    with pytest.raises(MetaAPIError):
        client.get("me/posts")


def test_raises_error_for_meta_api_error(client):
    response = Mock()
    response.status_code = 400
    response.json.return_value = {
        "error": {
            "message": "Invalid access token"
        }
    }

    client.session.get = Mock(return_value=response)

    with pytest.raises(
        MetaAPIError,
        match="Invalid access token"
    ):
        client.get("me/posts")


def test_raises_error_for_invalid_json(client):
    response = Mock()
    response.status_code = 200
    response.json.side_effect = ValueError("Invalid JSON")

    client.session.get = Mock(return_value=response)

    with pytest.raises(
        MetaAPIError,
        match="Resposta inválida"
    ):
        client.get("me/posts")


def test_rejects_json_list_response(client):
    response = Mock()
    response.status_code = 200
    response.json.return_value = []

    client.session.get = Mock(return_value=response)

    with pytest.raises(
        MetaAPIError,
        match="Formato de resposta inesperado"
    ):
        client.get("me/posts")


def test_converts_connection_error(client):
    client.session.get = Mock(
        side_effect=requests.ConnectionError("Connection failed")
    )

    with pytest.raises(
        MetaAPIError,
        match="Falha na comunicação"
    ):
        client.get("me/posts")


def test_converts_timeout_error(client):
    client.session.get = Mock(
        side_effect=requests.Timeout("Request timed out")
    )

    with pytest.raises(
        MetaAPIError,
        match="Falha na comunicação"
    ):
        client.get("me/posts")

def test_handles_http_error_with_invalid_json(client):
    response = Mock()
    response.status_code = 500
    response.json.side_effect = ValueError("Invalid JSON")

    client.session.get = Mock(return_value=response)

    with pytest.raises(
        MetaAPIError,
        match="Resposta inválida"
    ):
        client.get("me/posts")