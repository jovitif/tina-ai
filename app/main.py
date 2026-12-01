
from datetime import datetime, timezone

from app.config import (
    META_ACCESS_TOKEN,
    META_PAGE_ID,
    META_API_VERSION,
)

from app.integrations.meta_client import MetaClient
from app.collectors.page_collector import PageCollector
from app.collectors.comment_collector import CommentCollector
from app.storage.json_repository import JsonRepository


def main():
    client = MetaClient(
        access_token=META_ACCESS_TOKEN,
        api_version=META_API_VERSION,
    )

    collector = PageCollector(client, META_PAGE_ID)
    comment_collector = CommentCollector(client)

    # 1. Coleta das publicações
    posts = collector.collect_posts(
        page_size=10,
        max_posts=50
    )

    print(f"\nTotal de publicações: {len(posts)}")

    # 2. Enriquecimento das três primeiras publicações
    enriched_posts = []

    for post in posts[:3]:
        details = collector.collect_post_details(post)

        comments = comment_collector.collect_comments(
            post["post_id"]
        )

        details["comments_data"] = comments

        enriched_posts.append(details)

    # 3. Exibição do relatório
    print("\n========== RELATÓRIO ==========")

    for post in enriched_posts:
        print(f"\nID: {post['post_id']}")
        print(f"Tipo: {post['post_type']}")
        print(f"Visualizações: {post['views']}")
        print(f"Visualizadores únicos: {post['unique_viewers']}")
        print(f"Reações: {post['reactions']}")
        print(f"Comentários: {post['comments']}")
        print(f"Compartilhamentos: {post['shares_count']}")

    # 4. Persistência dos dados
    repository = JsonRepository("data/posts.json")

    data = {
        "page_id": META_PAGE_ID,
        "collected_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "posts": enriched_posts
    }

    repository.save(data)

    print("\nDados salvos em data/posts.json")

    # 5. Teste de leitura
    saved_data = repository.load()

    if saved_data:
        print(
            "Publicações recuperadas:",
            len(saved_data["posts"])
        )


if __name__ == "__main__":
    main()
