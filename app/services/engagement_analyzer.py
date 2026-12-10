from collections import defaultdict
from typing import Any


class EngagementAnalyzer:
    """Serviço para analisar qual tipo de conteúdo tem maior engajamento."""

    def __init__(self, posts: list[dict[str, Any]]):
        self.posts = posts

    def calculate_engagement_score(self, post: dict) -> float:
        """Calcula um score de engajamento para um post."""
        reactions = post.get("reactions", 0) or 0
        comments = post.get("comments", 0) or 0
        shares = post.get("shares_count", 0) or 0
        views = post.get("views", 0) or 0
        
        # Score ponderado: mais valoriza comentários e compartilhamentos
        return (reactions * 1) + (comments * 2) + (shares * 3) + (views * 0.1)

    def analyze_by_type(self) -> dict:
        """Analisa o engajamento médio por tipo de postagem."""
        type_stats = defaultdict(lambda: {"scores": [], "posts": 0})
        
        for post in self.posts:
            post_type = post.get("post_type", "unknown")
            score = self.calculate_engagement_score(post)
            
            type_stats[post_type]["scores"].append(score)
            type_stats[post_type]["posts"] += 1

        result = {}
        for post_type, data in type_stats.items():
            avg_score = sum(data["scores"]) / len(data["scores"]) if data["scores"] else 0
            total_reactions = sum(p.get("reactions", 0) or 0 for p in self.posts if p.get("post_type") == post_type)
            total_comments = sum(p.get("comments", 0) or 0 for p in self.posts if p.get("post_type") == post_type)
            total_shares = sum(p.get("shares_count", 0) or 0 for p in self.posts if p.get("post_type") == post_type)
            
            result[post_type] = {
                "post_count": data["posts"],
                "avg_engagement_score": round(avg_score, 2),
                "total_reactions": total_reactions,
                "total_comments": total_comments,
                "total_shares": total_shares,
            }

        return result

    def get_best_performing_type(self) -> tuple[str | None, dict | None]:
        """Retorna o tipo de conteúdo com maior engajamento médio."""
        analysis = self.analyze_by_type()
        
        if not analysis:
            return None, None
        
        best_type = max(analysis.keys(), key=lambda t: analysis[t]["avg_engagement_score"])
        return best_type, analysis[best_type]

    def format_report(self) -> str:
        """Formata o relatório como texto para impressão."""
        analysis = self.analyze_by_type()
        
        lines = []
        lines.append("\n========== ANÁLISE DE ENGAJAMENTO ==========")
        
        if not analysis:
            lines.append("\nNenhum post disponível para análise.")
            return "\n".join(lines)
        
        # Ordena por score médio
        sorted_types = sorted(
            analysis.items(),
            key=lambda x: x[1]["avg_engagement_score"],
            reverse=True
        )
        
        lines.append("\nDesempenho por tipo de conteúdo:")
        for post_type, data in sorted_types:
            lines.append(f"\n  {post_type.upper()}")
            lines.append(f"    Posts: {data['post_count']}")
            lines.append(f"    Score médio de engajamento: {data['avg_engagement_score']}")
            lines.append(f"    Reações: {data['total_reactions']}")
            lines.append(f"    Comentários: {data['total_comments']}")
            lines.append(f"    Compartilhamentos: {data['total_shares']}")
        
        best_type, best_data = self.get_best_performing_type()
        if best_type:
            lines.append(f"\n>>> MELHOR TIPO DE CONTEÚDO: {best_type.upper()}")
            lines.append(f"    Score médio: {best_data['avg_engagement_score']}")
        
        return "\n".join(lines)