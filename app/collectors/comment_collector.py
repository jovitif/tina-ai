
from app.integrations.meta_client import MetaClient
import re


class CommentCollector:

    def __init__(self, client: MetaClient):
        self.client = client

    def collect_comments(
        self,
        post_id: str,
        limit: int = 50,
        max_comments: int | None = None
    ) -> list[dict]:

        if limit < 1:
            raise ValueError("limit deve ser maior que zero.")

        if max_comments is not None and max_comments < 1:
            raise ValueError("max_comments deve ser maior que zero.")

        comments = []
        after = None
        seen_cursors = set()

        while True:
            params = {
                "fields": "id,message,created_time,from",
                "limit": limit
            }

            if after:
                params["after"] = after

            response = self.client.get(
                f"{post_id}/comments",
                params=params
            )

            batch = response.get("data", [])

            for comment in batch:
                analysis = self.analyze_comment(
                    comment.get("message", "")
                )

                author_data = comment.get("from") or {}

                comments.append({
                    "comment_id": comment.get("id"),
                    "post_id": post_id,
                    "message": comment.get("message", ""),
                    "created_time": comment.get("created_time"),
                    "author": author_data.get("name"),
                    "is_suspicious": analysis["is_suspicious"],
                    "suspicious_reasons": analysis["reasons"],
                    "urls": analysis["urls"],
                })

                if (
                    max_comments is not None
                    and len(comments) >= max_comments
                ):
                    return comments

            paging = response.get("paging", {})
            next_cursor = paging.get("cursors", {}).get("after")

            if not batch or not next_cursor:
                break

            if next_cursor in seen_cursors:
                break

            seen_cursors.add(next_cursor)
            after = next_cursor

        return comments

    @staticmethod
    def analyze_comment(message: str) -> dict:
        reasons = []

        urls = re.findall(
            r"https?://\S+|www\.\S+",
            message,
            flags=re.IGNORECASE
        )

        if urls:
            reasons.append("Contém link externo")

        suspicious_terms = [
            "ganhe dinheiro",
            "renda extra",
            "clique aqui",
            "aposta",
            "cassino",
            "bônus",
            "resultado garantido",
        ]

        normalized = message.lower()

        for term in suspicious_terms:
            if term in normalized:
                reasons.append(f"Termo suspeito: {term}")

        return {
            "is_suspicious": bool(reasons),
            "reasons": reasons,
            "urls": urls,
        }
