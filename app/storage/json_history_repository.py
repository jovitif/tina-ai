
import json
from pathlib import Path
from typing import Any


class JsonHistoryRepository:
    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)

    def append(self, collection: dict[str, Any]) -> None:
        collection_id = collection.get("collection_id")
        page_id = collection.get("page_id")

        if not collection_id:
            raise ValueError("Collection must have a collection_id.")

        if not page_id:
            raise ValueError("Collection must have a page_id.")

        history = self.load()

        if history is None:
            history = {
                "page_id": page_id,
                "collections": []
            }

        if history["page_id"] != page_id:
            raise ValueError(
                "Collection page_id does not match history page_id."
            )

        if any(
            item["collection_id"] == collection_id
            for item in history["collections"]
        ):
            raise ValueError("Collection already exists in history.")

        history["collections"].append(collection)
        self._save(history)

    def load(self) -> dict[str, Any] | None:
        if not self.file_path.is_file():
            return None

        with self.file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object at the repository root.")

        if not isinstance(data.get("collections"), list):
            raise ValueError("Expected a collections list in history.")

        return data

    def _save(self, data: dict[str, Any]) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        temp_path = self.file_path.with_suffix(
            self.file_path.suffix + ".tmp"
        )

        try:
            with temp_path.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)

            temp_path.replace(self.file_path)

        finally:
            if temp_path.exists():
                temp_path.unlink()
