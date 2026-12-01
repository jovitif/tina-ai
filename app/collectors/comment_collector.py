from app.integrations.meta_client import MetaClient
import re
from urllib.parse import urlparse

class CommentCollector:

    def __init__(self, client: MetaClient):
        self.client = client

    def collect_comments(
        self,
        post_id: str,
        limit: int = 50
    ) -> list[dict]:

        response = self.client.get(
            f"{post_id}/comments",
            params={
                "fields": "id,message,created_time,from",
                "limit": limit
            }
        )

        comments = []

        for comment in response.get("data", []):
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