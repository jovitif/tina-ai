
from app.config import (
    META_ACCESS_TOKEN,
    META_PAGE_ID,
    META_API_VERSION,
)

from app.integrations.meta_client import MetaClient
from app.collectors.page_collector import PageCollector
from app.collectors.comment_collector import CommentCollector
from app.storage.json_repository import JsonRepository
from app.storage.json_history_repository import JsonHistoryRepository
from app.services.collection_service import CollectionService
from app.services.spam_report_service import SpamReportService
from app.services.engagement_analyzer import EngagementAnalyzer


def main():
    # 1. Instanciação das dependências
    client = MetaClient(
        access_token=META_ACCESS_TOKEN,
        api_version=META_API_VERSION,
    )

    page_collector = PageCollector(client, META_PAGE_ID)
    comment_collector = CommentCollector(client)

    repository = JsonRepository("data/posts.json")
    history_repository = JsonHistoryRepository("data/collections.json")

    # 2. Instanciação do serviço
    collection_service = CollectionService(
        page_collector=page_collector,
        comment_collector=comment_collector,
        repository=repository,
        history_repository=history_repository,
        page_id=META_PAGE_ID,
    )

    # 3. Execução da coleta
    data = collection_service.collect_page_data(
        page_size=10,
        max_posts=50,
        details_limit=3,
    )

    print(f"\nID da coleta: {data['collection_id']}")
    print(f"Total de publicações encontradas: {data['total_posts']}")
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
    print("\n========== PERSISTÊNCIA ==========")

    saved_data = repository.load()

    if saved_data:
        print("Snapshot salvo em: data/posts.json")
        print("Publicações recuperadas:", len(saved_data["posts"]))

    saved_history = history_repository.load()

    if saved_history:
        print("Histórico salvo em: data/collections.json")
        print("Total de coletas:", len(saved_history["collections"]))

    import json

    with open("data/collections.json", encoding="utf-8") as f:
        history = json.load(f)

    with open("data/posts.json", encoding="utf-8") as f:
        latest = json.load(f)

    print("COLETAS NO HISTÓRICO:", len(history["collections"]))

    for collection in history["collections"]:
        print(
            collection["collection_id"],
            collection["collected_at"],
            "Posts:", collection["total_posts"],
            "Enriquecidos:", len(collection["posts"])
        )

    print("\nSNAPSHOT MAIS RECENTE:")
    print("ID:", latest["collection_id"])
    print("Posts:", latest["total_posts"])
    print("Enriquecidos:", len(latest["posts"]))

    print(
        "\nSnapshot corresponde à última coleta:",
        latest["collection_id"] == history["collections"][-1]["collection_id"]
    )

    # 6. Relatório de spam
    spam_report = SpamReportService(data["posts"])
    print(spam_report.format_report())

    # 7. Análise de engajamento por tipo de conteúdo
    engagement_analyzer = EngagementAnalyzer(data["posts"])
    print(engagement_analyzer.format_report())


if __name__ == "__main__":
    main()
