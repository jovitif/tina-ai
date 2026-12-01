
import pytest
from unittest.mock import Mock

from app.services.collection_service import CollectionService


@pytest.fixture
def page_collector():
    collector = Mock()

    collector.collect_posts.return_value = [
        {"post_id": "post_1", "post_type": "photo"},
        {"post_id": "post_2", "post_type": "video"},
        {"post_id": "post_3", "post_type": "text"},
        {"post_id": "post_4", "post_type": "photo"},
    ]

    collector.collect_post_details.side_effect = lambda post: {
        **post,
        "views": 100,
        "unique_viewers": 80,
        "reactions": 20,
        "comments": 5,
        "shares_count": 2,
    }

    return collector


@pytest.fixture
def comment_collector():
    collector = Mock()

    collector.collect_comments.return_value = [
        {"id": "comment_1", "message": "Ótima música!"},
        {"id": "comment_2", "message": "Muito bom!"},
    ]

    return collector


@pytest.fixture
def repository():
    return Mock()


@pytest.fixture
def service(page_collector, comment_collector, repository):
    return CollectionService(
        page_collector=page_collector,
        comment_collector=comment_collector,
        repository=repository,
        page_id="page_123"
    )


def test_collect_page_data_returns_collection(service):
    result = service.collect_page_data()

    assert result["page_id"] == "page_123"
    assert result["total_posts"] == 4
    assert len(result["posts"]) == 3
    assert "collected_at" in result


def test_collect_page_data_respects_details_limit(service):
    result = service.collect_page_data(details_limit=2)

    assert len(result["posts"]) == 2
    assert service.page_collector.collect_post_details.call_count == 2
    assert service.comment_collector.collect_comments.call_count == 2


def test_collect_page_data_passes_parameters_to_collector(service):
    service.collect_page_data(
        page_size=10,
        max_posts=50
    )

    service.page_collector.collect_posts.assert_called_once_with(
        page_size=10,
        max_posts=50
    )


def test_collect_page_data_enriches_posts_with_comments(service):
    result = service.collect_page_data()

    first_post = result["posts"][0]

    assert first_post["post_id"] == "post_1"
    assert first_post["views"] == 100
    assert len(first_post["comments_data"]) == 2


def test_collect_page_data_calls_collect_comments_with_post_id(service):
    service.collect_page_data(details_limit=2)

    service.comment_collector.collect_comments.assert_any_call("post_1")
    service.comment_collector.collect_comments.assert_any_call("post_2")


def test_collect_page_data_saves_collection(service, repository):
    result = service.collect_page_data()

    repository.save.assert_called_once_with(result)


def test_collect_page_data_with_zero_details(service):
    result = service.collect_page_data(details_limit=0)

    assert result["total_posts"] == 4
    assert result["posts"] == []

    service.page_collector.collect_post_details.assert_not_called()
    service.comment_collector.collect_comments.assert_not_called()


def test_collect_page_data_propagates_collector_error(service):
    service.page_collector.collect_posts.side_effect = RuntimeError(
        "Meta API unavailable"
    )

    with pytest.raises(RuntimeError, match="Meta API unavailable"):
        service.collect_page_data()

    service.repository.save.assert_not_called()


def test_collect_page_data_propagates_repository_error(service):
    service.repository.save.side_effect = OSError(
        "Unable to save collection"
    )

    with pytest.raises(OSError, match="Unable to save collection"):
        service.collect_page_data()


def test_collect_page_data_preserves_collection_timestamp(service):
    result = service.collect_page_data()

    from datetime import datetime

    timestamp = datetime.fromisoformat(result["collected_at"])

    assert timestamp.tzinfo is not None
