
from app.config import (
    META_ACCESS_TOKEN,
    META_PAGE_ID,
    META_API_VERSION,
)

from app.integrations.meta_client import MetaClient
from app.collectors.page_collector import PageCollector
from app.collectors.comment_collector import CommentCollector
from app.storage.json_repository import JsonRepository
from app.services.collection_service import CollectionService


def main():
    # 1. Instanciação das dependências
    client = MetaClient(
        access_token=META_ACCESS_TOKEN,
        api_version=META_API_VERSION,
    )

    page_collector = PageCollector(client, META_PAGE_ID)
    comment_collector = CommentCollector(client)

    repository = JsonRepository("data/posts.json")

    # 2. Instanciação do serviço
    collection_service = CollectionService(
        page_collector=page_collector,
        comment_collector=comment_collector,
        repository=repository,
        page_id=META_PAGE_ID
    )

    # 3. Execução da coleta
    data = collection_service.collect_page_data(
        page_size=10,
        max_posts=50,
        details_limit=3
    )

    print(f"\nTotal de publicações encontradas: {data['total_posts']}")
    print(f"Publicações enriquecidas: {len(data['posts'])}")

    # 4. Exibição do relatório
    print("\n========== RELATÓRIO ==========")

    for post in data["posts"]:
        print(f"\nID: {post['post_id']}")
        print(f"Tipo: {post['post_type']}")
        print(f"Visualizações: {post['views']}")
        print(f"Visualizadores únicos: {post['unique_viewers']}")
        print(f"Reações: {post['reactions']}")
        print(f"Comentários: {post['comments']}")
        print(f"Compartilhamentos: {post['shares_count']}")
        print(f"Comentários coletados: {len(post['comments_data'])}")

    # 5. Confirmação da persistência
    print("\nDados salvos em data/posts.json")

    saved_data = repository.load()

    if saved_data:
        print(
            "Publicações recuperadas:",
            len(saved_data["posts"])
        )


if __name__ == "__main__":
    main()
