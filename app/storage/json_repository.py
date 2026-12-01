
# app/storage/json_repository.py

import json
from pathlib import Path
from typing import Any


class JsonRepository:

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)

    def save(self, data: dict[str, Any]) -> None:
        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_path = self.file_path.with_suffix(
            self.file_path.suffix + ".tmp"
        )

        try:
            with temp_path.open(
                "w",
                encoding="utf-8"
            ) as file:
                json.dump(
                    data,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

            temp_path.replace(self.file_path)

        finally:
            if temp_path.exists():
                temp_path.unlink()

    def load(self) -> dict[str, Any] | None:
        if not self.exists():
            return None

        with self.file_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError(
                "Expected a JSON object at the repository root."
            )

        return data

    def exists(self) -> bool:
        return self.file_path.is_file()
