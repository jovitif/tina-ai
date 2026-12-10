
import json
import pytest

from app.storage.json_history_repository import JsonHistoryRepository


@pytest.fixture
def collection():
    return {
        "collection_id": "collection_001",
        "page_id": "page_123",
        "collected_at": "2026-12-02T10:30:00+00:00",
        "total_posts": 10,
        "posts": []
    }


def test_append_creates_history_file(tmp_path, collection):
    file_path = tmp_path / "data" / "collections.json"
    repository = JsonHistoryRepository(file_path)

    repository.append(collection)

    assert file_path.exists()

    history = repository.load()
    assert history["page_id"] == "page_123"
    assert history["collections"] == [collection]


def test_append_preserves_previous_collections(tmp_path, collection):
    repository = JsonHistoryRepository(tmp_path / "collections.json")

    repository.append(collection)

    second_collection = {
        **collection,
        "collection_id": "collection_002"
    }

    repository.append(second_collection)

    history = repository.load()

    assert len(history["collections"]) == 2
    assert history["collections"][0] == collection
    assert history["collections"][1] == second_collection


def test_load_returns_none_when_file_does_not_exist(tmp_path):
    repository = JsonHistoryRepository(tmp_path / "missing.json")

    assert repository.load() is None


def test_append_rejects_duplicate_collection_id(tmp_path, collection):
    repository = JsonHistoryRepository(tmp_path / "collections.json")

    repository.append(collection)

    with pytest.raises(ValueError, match="already exists"):
        repository.append(collection)


def test_append_rejects_different_page_id(tmp_path, collection):
    repository = JsonHistoryRepository(tmp_path / "collections.json")

    repository.append(collection)

    other_collection = {
        **collection,
        "collection_id": "collection_002",
        "page_id": "another_page"
    }

    with pytest.raises(ValueError, match="page_id"):
        repository.append(other_collection)


def test_append_rejects_collection_without_id(tmp_path, collection):
    repository = JsonHistoryRepository(tmp_path / "collections.json")
    invalid_collection = {
        **collection,
        "collection_id": None
    }

    with pytest.raises(ValueError, match="collection_id"):
        repository.append(invalid_collection)


def test_append_preserves_unicode(tmp_path, collection):
    repository = JsonHistoryRepository(tmp_path / "collections.json")

    collection["message"] = "Música, coração! 🎸"
    repository.append(collection)

    content = repository.file_path.read_text(encoding="utf-8")

    assert "Música" in content
    assert "🎸" in content
