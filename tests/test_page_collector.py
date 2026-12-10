
import pytest
from unittest.mock import Mock

from app.collectors.page_collector import PageCollector
from app.integrations.meta_client import MetaClient, MetaAPIError


@pytest.fixture
def client():
    return Mock(spec=MetaClient)


@pytest.fixture
def collector(client):
    return PageCollector(client, "page_123")


def make_post(post_id, message="Test post"):
    return {
        "id": post_id,
        "message": message,
        "created_time": "2026-12-01T10:00:00+0000",
        "permalink_url": f"https://facebook.com/{post_id}",
        "full_picture": None,
        "attachments": {"data": []},
        "shares": {"count": 5}
    }


# --------------------------------------------------
# POST COLLECTION
# --------------------------------------------------

def test_collect_posts_returns_normalized_posts(collector, client):
    client.get.return_value = {
        "data": [
            make_post("post_1"),
            make_post("post_2")
        ],
        "paging": {}
    }

    result = collector.collect_posts()

    assert len(result) == 2
    assert result[0]["post_id"] == "post_1"
    assert result[0]["message"] == "Test post"
    assert result[0]["post_type"] == "text"
    assert result[0]["shares_count"] == 5

    client.get.assert_called_once()


def test_collect_posts_handles_pagination(collector, client):
    client.get.side_effect = [
        {
            "data": [make_post("post_1")],
            "paging": {
                "cursors": {"after": "cursor_1"}
            }
        },
        {
            "data": [make_post("post_2")],
            "paging": {}
        }
    ]

    result = collector.collect_posts(page_size=1)

    assert len(result) == 2
    assert [post["post_id"] for post in result] == [
        "post_1",
        "post_2"
    ]

    assert client.get.call_count == 2

    first_call = client.get.call_args_list[0]
    second_call = client.get.call_args_list[1]

    assert "after" not in first_call.kwargs["params"]
    assert second_call.kwargs["params"]["after"] == "cursor_1"


def test_collect_posts_respects_max_posts(collector, client):
    client.get.return_value = {
        "data": [
            make_post("post_1"),
            make_post("post_2"),
            make_post("post_3")
        ],
        "paging": {
            "cursors": {"after": "cursor_1"}
        }
    }

    result = collector.collect_posts(max_posts=2)

    assert len(result) == 2
    assert [post["post_id"] for post in result] == [
        "post_1",
        "post_2"
    ]

    # Não deve solicitar uma segunda página.
    client.get.assert_called_once()


def test_collect_posts_returns_empty_list(collector, client):
    client.get.return_value = {
        "data": [],
        "paging": {}
    }

    result = collector.collect_posts()

    assert result == []
    client.get.assert_called_once()


def test_collect_posts_stops_on_repeated_cursor(collector, client):
    client.get.side_effect = [
        {
            "data": [make_post("post_1")],
            "paging": {
                "cursors": {"after": "cursor_1"}
            }
        },
        {
            "data": [make_post("post_2")],
            "paging": {
                "cursors": {"after": "cursor_1"}
            }
        }
    ]

    result = collector.collect_posts()

    assert len(result) == 2
    assert client.get.call_count == 2


@pytest.mark.parametrize(
    "page_size,max_posts",
    [
        (0, None),
        (-1, None),
        (25, 0),
        (25, -1)
    ]
)
def test_collect_posts_rejects_invalid_parameters(
    collector,
    page_size,
    max_posts
):
    with pytest.raises(ValueError):
        collector.collect_posts(
            page_size=page_size,
            max_posts=max_posts
        )


# --------------------------------------------------
# POST NORMALIZATION
# --------------------------------------------------

def test_normalize_post_extracts_nested_attachments():
    post = {
        "id": "post_1",
        "message": "Confira nossas fotos!",
        "attachments": {
            "data": [
                {
                    "type": "album",
                    "media": {},
                    "subattachments": {
                        "data": [
                            {
                                "type": "photo",
                                "media": {
                                    "image": {
                                        "src": "https://example.com/image.jpg"
                                    }
                                },
                                "target": {
                                    "url": "https://example.com/photo"
                                }
                            },
                            {
                                "type": "video",
                                "media": {
                                    "source": "https://example.com/video.mp4"
                                }
                            }
                        ]
                    }
                }
            ]
        }
    }

    result = PageCollector.normalize_post(post)

    assert result["post_id"] == "post_1"
    assert result["post_type"] == "video"
    assert len(result["media"]) == 3

    media_types = [item["type"] for item in result["media"]]

    assert "image" in media_types
    assert "video" in media_types


def test_normalize_post_identifies_text_type():
    post = {
        "id": "post_2",
        "message": "Uma publicação de texto",
    }

    result = PageCollector.normalize_post(post)

    assert result["post_type"] == "text"
    assert result["media"] == []


# --------------------------------------------------
# INSIGHTS
# --------------------------------------------------

def test_collect_post_insights_returns_metrics(collector, client):
    client.get.return_value = {
        "data": [
            {
                "name": "post_media_view",
                "values": [{"value": 1500}]
            },
            {
                "name": "post_total_media_view_unique",
                "values": [{"value": 1200}]
            }
        ]
    }

    result = collector.collect_post_insights("post_123")

    assert result == {
        "post_media_view": 1500,
        "post_total_media_view_unique": 1200
    }


def test_collect_post_engagement_returns_counts(collector, client):
    client.get.return_value = {
        "reactions": {
            "summary": {
                "total_count": 350
            }
        },
        "comments": {
            "summary": {
                "total_count": 45
            }
        }
    }

    result = collector.collect_post_engagement("post_123")

    assert result == {
        "reactions": 350,
        "comments": 45
    }


def test_collect_post_details_combines_data(collector, client):
    client.get.side_effect = [
        {
            "data": [
                {
                    "name": "post_media_view",
                    "values": [{"value": 1500}]
                },
                {
                    "name": "post_total_media_view_unique",
                    "values": [{"value": 1200}]
                }
            ]
        },
        {
            "reactions": {
                "summary": {"total_count": 350}
            },
            "comments": {
                "summary": {"total_count": 45}
            }
        }
    ]

    post = {
        "post_id": "post_123",
        "message": "Test post",
        "post_type": "text"
    }

    result = collector.collect_post_details(post)

    assert result["post_id"] == "post_123"
    assert result["views"] == 1500
    assert result["unique_viewers"] == 1200
    assert result["reactions"] == 350
    assert result["comments"] == 45

    assert client.get.call_count == 2


# --------------------------------------------------
# ERROR HANDLING
# --------------------------------------------------

def test_collect_posts_propagates_api_error(collector, client):
    client.get.side_effect = MetaAPIError(
        "Invalid access token"
    )

    with pytest.raises(MetaAPIError):
        collector.collect_posts()

    client.get.assert_called_once()


def test_collect_post_insights_returns_none_for_missing_metrics(
    collector,
    client
):
    client.get.return_value = {
        "data": [
            {
                "name": "post_media_view",
                "values": [{"value": 1500}]
            }
        ]
    }

    result = collector.collect_post_insights("post_123")

    assert result["post_media_view"] == 1500
    assert "post_total_media_view_unique" not in result


def test_collect_post_insights_returns_none_for_empty_values(
    collector,
    client
):
    client.get.return_value = {
        "data": [
            {
                "name": "post_media_view",
                "values": []
            }
        ]
    }

    result = collector.collect_post_insights("post_123")

    assert result["post_media_view"] is None


def test_collect_post_details_preserves_unavailable_metrics(
    collector,
    client
):
    client.get.side_effect = [
        {
            "data": [
                {
                    "name": "post_media_view",
                    "values": []
                }
            ]
        },
        {
            "reactions": {
                "summary": {"total_count": 10}
            },
            "comments": {
                "summary": {"total_count": 5}
            }
        }
    ]

    result = collector.collect_post_details({
        "post_id": "post_123",
        "post_type": "video"
    })

    assert result["views"] is None
    assert result["unique_viewers"] is None
    assert result["reactions"] == 10
    assert result["comments"] == 5
