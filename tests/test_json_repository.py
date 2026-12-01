
import json

import pytest

from app.storage.json_repository import JsonRepository


def test_save_creates_file(tmp_path):
    file_path = tmp_path / "data" / "posts.json"
    repository = JsonRepository(file_path)

    data = {
        "posts": [
            {"id": "123", "message": "First post"}
        ]
    }

    repository.save(data)

    assert file_path.exists()
    assert json.loads(file_path.read_text(encoding="utf-8")) == data


def test_load_existing_file(tmp_path):
    file_path = tmp_path / "posts.json"

    expected_data = {
        "posts": [
            {"id": "123", "message": "Hello"}
        ]
    }

    file_path.write_text(
        json.dumps(expected_data),
        encoding="utf-8"
    )

    repository = JsonRepository(file_path)

    result = repository.load()

    assert result == expected_data


def test_load_returns_none_when_file_does_not_exist(tmp_path):
    file_path = tmp_path / "missing.json"
    repository = JsonRepository(file_path)

    result = repository.load()

    assert result is None


def test_save_preserves_unicode_characters(tmp_path):
    file_path = tmp_path / "posts.json"
    repository = JsonRepository(file_path)

    data = {
        "message": "Música, coração, São João! 🎸"
    }

    repository.save(data)

    content = file_path.read_text(encoding="utf-8")
    result = repository.load()

    assert "Música" in content
    assert "🎸" in content
    assert result == data


def test_load_raises_error_when_json_is_invalid(tmp_path):
    file_path = tmp_path / "invalid.json"

    file_path.write_text(
        '{"posts": [invalid json]}',
        encoding="utf-8"
    )

    repository = JsonRepository(file_path)

    with pytest.raises(json.JSONDecodeError):
        repository.load()


def test_load_raises_error_when_root_is_not_a_dictionary(tmp_path):
    file_path = tmp_path / "invalid_structure.json"

    file_path.write_text(
        '[{"id": "123"}]',
        encoding="utf-8"
    )

    repository = JsonRepository(file_path)

    with pytest.raises(ValueError):
        repository.load()
