
from datetime import datetime, timezone

from app.collectors.page_collector import PageCollector
from app.collectors.comment_collector import CommentCollector
from app.storage.json_repository import JsonRepository


class CollectionService:
    def __init__(
        self,
        page_collector: PageCollector,
        comment_collector: CommentCollector,
        repository: JsonRepository,
        page_id: str
    ):
        self.page_collector = page_collector
        self.comment_collector = comment_collector
        self.repository = repository
        self.page_id = page_id

    def collect_page_data(
        self,
        page_size: int = 25,
        max_posts: int | None = None,
        details_limit: int = 3
    ) -> dict:
        posts = self.page_collector.collect_posts(
            page_size=page_size,
            max_posts=max_posts
        )

        enriched_posts = []

        for post in posts[:details_limit]:
            details = self.page_collector.collect_post_details(post)

            comments = self.comment_collector.collect_comments(
                post["post_id"]
            )

            details["comments_data"] = comments

            enriched_posts.append(details)

        data = {
            "page_id": self.page_id,
            "collected_at": datetime.now(timezone.utc).isoformat(),
            "total_posts": len(posts),
            "posts": enriched_posts
        }

        self.repository.save(data)

        return data
