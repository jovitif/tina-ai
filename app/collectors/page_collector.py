
from app.integrations.meta_client import MetaClient


class PageCollector:

    def __init__(self, client: MetaClient, page_id: str):
        self.client = client
        self.page_id = page_id

    def collect_posts(
        self,
        page_size: int = 25,
        max_posts: int | None = None
    ) -> list[dict]:

        if page_size < 1:
            raise ValueError("page_size deve ser maior que zero.")

        if max_posts is not None and max_posts < 1:
            raise ValueError("max_posts deve ser maior que zero.")

        fields = (
            "id,message,created_time,permalink_url,"
            "full_picture,attachments,shares"
        )

        posts = []
        after = None
        seen_cursors = set()

        while True:
            params = {
                "fields": fields,
                "limit": page_size,
            }

            if after:
                params["after"] = after

            response = self.client.get(
                f"{self.page_id}/feed",
                params=params
            )

            batch = response.get("data", [])

            for post in batch:
                posts.append(self.normalize_post(post))

                if max_posts is not None and len(posts) >= max_posts:
                    return posts

            paging = response.get("paging", {})
            next_cursor = paging.get("cursors", {}).get("after")

            if not batch or not next_cursor:
                break

            if next_cursor in seen_cursors:
                break

            seen_cursors.add(next_cursor)
            after = next_cursor

        return posts

    @staticmethod
    def normalize_post(post: dict) -> dict:
        media_items = []

        def extract_attachments(attachments):
            for attachment in attachments or []:
                media = attachment.get("media", {})
                media_type = attachment.get("type", "unknown")
                image = media.get("image", {})

                if media_type.startswith("video"):
                    content_type = "video"
                elif media_type.startswith("photo"):
                    content_type = "image"
                elif media_type == "link":
                    content_type = "link"
                else:
                    content_type = "unknown"

                media_items.append({
                    "type": content_type,
                    "thumbnail_url": image.get("src"),
                    "media_url": media.get("source"),
                    "target_url": attachment.get("target", {}).get("url"),
                })

                subattachments = attachment.get(
                    "subattachments", {}
                ).get("data", [])

                extract_attachments(subattachments)

        attachments = post.get("attachments", {}).get("data", [])
        extract_attachments(attachments)

        content_types = {item["type"] for item in media_items}

        if "video" in content_types:
            post_type = "video"
        elif "image" in content_types:
            post_type = "image"
        elif "link" in content_types:
            post_type = "link"
        elif post.get("message"):
            post_type = "text"
        else:
            post_type = "unknown"

        return {
            "post_id": post.get("id"),
            "message": post.get("message"),
            "created_time": post.get("created_time"),
            "permalink_url": post.get("permalink_url"),
            "post_type": post_type,
            "thumbnail_url": post.get("full_picture"),
            "shares_count": post.get("shares", {}).get("count", 0),
            "media": media_items,
        }


    def collect_post_insights(self, post_id: str) -> dict:
        response = self.client.get(
            f"{post_id}/insights",
            params={
                "metric": (
                    "post_media_view,"
                    "post_total_media_view_unique"
                ),
                "period": "lifetime"
            }
        )

        metrics = {}

        for item in response.get("data", []):
            name = item.get("name")
            values = item.get("values", [])

            if not name:
                continue

            metrics[name] = (
                values[0].get("value")
                if values else None
            )

        return metrics

    def collect_post_engagement(self, post_id: str) -> dict:
        response = self.client.get(
            post_id,
            params={
                "fields": (
                    "reactions.summary(true),"
                    "comments.summary(true)"
                )
            }
        )

        return {
            "reactions": response.get(
                "reactions", {}
            ).get("summary", {}).get("total_count", 0),

            "comments": response.get(
                "comments", {}
            ).get("summary", {}).get("total_count", 0)
        }


    def collect_post_details(self, post: dict) -> dict:
        post_id = post["post_id"]

        insights = self.collect_post_insights(post_id)
        engagement = self.collect_post_engagement(post_id)

        return {
            **post,
            "views": insights.get("post_media_view"),
            "unique_viewers": insights.get(
                "post_total_media_view_unique"
            ),
            "reactions": engagement["reactions"],
            "comments": engagement["comments"],
        }
