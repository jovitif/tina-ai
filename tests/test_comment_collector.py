
import pytest
from unittest.mock import Mock

from app.collectors.comment_collector import CommentCollector
from app.integrations.meta_client import MetaClient


@pytest.fixture
def client():
    return Mock(spec=MetaClient)


@pytest.fixture
def collector(client):
    return CommentCollector(client)


def make_comment(comment_id, message="Ótima música!"):
    return {
        "id": comment_id,
        "message": message,
        "created_time": "2026-12-02T10:00:00+0000",
        "from": {"name": "João"}
    }


def test_collect_comments_returns_normalized_comments(
    collector, client
):
    client.get.return_value = {
        "data": [make_comment("comment_1")],
        "paging": {}
    }

    result = collector.collect_comments("post_123")

    assert len(result) == 1
    assert result[0]["comment_id"] == "comment_1"
    assert result[0]["post_id"] == "post_123"
    assert result[0]["author"] == "João"
    assert result[0]["is_suspicious"] is False


def test_collect_comments_handles_pagination(collector, client):
    client.get.side_effect = [
        {
            "data": [make_comment("comment_1")],
            "paging": {
                "cursors": {"after": "cursor_1"}
            }
        },
        {
            "data": [make_comment("comment_2")],
            "paging": {}
        }
    ]

    result = collector.collect_comments(
        "post_123",
        limit=1
    )

    assert len(result) == 2
    assert client.get.call_count == 2

    second_call = client.get.call_args_list[1]

    assert second_call.kwargs["params"]["after"] == "cursor_1"


def test_collect_comments_respects_max_comments(
    collector, client
):
    client.get.return_value = {
        "data": [
            make_comment("comment_1"),
            make_comment("comment_2"),
            make_comment("comment_3")
        ],
        "paging": {
            "cursors": {"after": "cursor_1"}
        }
    }

    result = collector.collect_comments(
        "post_123",
        max_comments=2
    )

    assert len(result) == 2
    client.get.assert_called_once()


def test_collect_comments_stops_on_repeated_cursor(
    collector, client
):
    client.get.side_effect = [
        {
            "data": [make_comment("comment_1")],
            "paging": {
                "cursors": {"after": "cursor_1"}
            }
        },
        {
            "data": [make_comment("comment_2")],
            "paging": {
                "cursors": {"after": "cursor_1"}
            }
        }
    ]

    result = collector.collect_comments("post_123")

    assert len(result) == 2
    assert client.get.call_count == 2


@pytest.mark.parametrize(
    "limit,max_comments",
    [
        (0, None),
        (-1, None),
        (50, 0),
        (50, -1)
    ]
)
def test_collect_comments_rejects_invalid_parameters(
    collector,
    limit,
    max_comments
):
    with pytest.raises(ValueError):
        collector.collect_comments(
            "post_123",
            limit=limit,
            max_comments=max_comments
        )


def test_analyze_comment_detects_suspicious_content():
    result = CommentCollector.analyze_comment(
        "Ganhe dinheiro! Clique aqui https://example.com"
    )

    assert result["is_suspicious"] is True
    assert len(result["urls"]) == 1
    assert len(result["reasons"]) >= 2
