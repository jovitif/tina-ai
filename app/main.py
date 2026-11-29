
from app.collectors.comment_collector import CommentCollector
from app.config import (
    META_ACCESS_TOKEN,
    META_PAGE_ID,
    META_API_VERSION,
)

from app.integrations.meta_client import MetaClient
from app.collectors.page_collector import PageCollector

def main():
    client = MetaClient(
        access_token=META_ACCESS_TOKEN,
        api_version=META_API_VERSION,
    )

    collector = PageCollector(client, META_PAGE_ID)

    posts = collector.collect_posts(
        page_size=10,
        max_posts=50
    )

    print(f"\nTotal de publicações coletadas: {len(posts)}")

    for post in posts:
        print(
            f"{post['created_time']} | "
            f"{post['post_type']} | "
            f"Compartilhamentos: {post['shares_count']} | "
            f"ID: {post['post_id']}"
        )

    print("\n========== MÉTRICAS INDIVIDUAIS ==========")

    for post in posts[:3]:
        insights = collector.collect_post_insights(
            post["post_id"]
        )

        print(f"\nPublicação: {post['post_id']}")
        print(
            "Visualizações:",
            insights.get("post_media_view", "N/D")
        )
        print(
            "Visualizadores únicos:",
            insights.get("post_total_media_view_unique", "N/D")
        )
        engagement = collector.collect_post_engagement(
            post["post_id"]
        )

        print("Reações:", engagement["reactions"])
        print("Comentários:", engagement["comments"])

    print("\n========== RELATÓRIO DE PUBLICAÇÕES ==========")

    for post in posts[:3]:
        details = collector.collect_post_details(post)

        print(f"\nID: {details['post_id']}")
        print(f"Tipo: {details['post_type']}")
        print(f"Visualizações: {details['views']}")
        print(f"Visualizadores únicos: {details['unique_viewers']}")
        print(f"Reações: {details['reactions']}")
        print(f"Comentários: {details['comments']}")
        print(f"Compartilhamentos: {details['shares_count']}")
    comment_collector = CommentCollector(client)
    print("\n========== COMENTÁRIOS ==========")

    comments = comment_collector.collect_comments(
        posts[0]["post_id"]
    )

    for comment in comments:
        print(f"\nComentário: {comment['message']}")
        print(f"Data: {comment['created_time']}")
        print(f"Autor: {comment['author']}")

        print(
            "Potencialmente suspeito:",
            "SIM" if comment["is_suspicious"] else "NÃO"
        )

        print("Motivos:", comment["suspicious_reasons"])
        print("Links:", comment["urls"])
if __name__ == "__main__":
    main()
