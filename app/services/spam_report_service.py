from collections import Counter
from typing import Any


class SpamReportService:
    """Serviço para gerar relatórios de análise de spam de comentários."""

    def __init__(self, posts: list[dict[str, Any]]):
        self.posts = posts

    def generate_summary(self) -> dict:
        """Gera um resumo estatístico de spam detectado."""
        total_comments = 0
        suspicious_comments = 0
        all_reasons = Counter()
        spam_by_post = []

        for post in self.posts:
            post_id = post.get("post_id", "desconhecido")
            comments = post.get("comments_data", [])
            
            post_suspicious = 0
            for comment in comments:
                total_comments += 1
                if comment.get("is_suspicious"):
                    suspicious_comments += 1
                    post_suspicious += 1
                    
                    for reason in comment.get("suspicious_reasons", []):
                        all_reasons[reason] += 1

            spam_by_post.append({
                "post_id": post_id,
                "total_comments": len(comments),
                "suspicious_comments": post_suspicious,
            })

        suspicious_percentage = (
            (suspicious_comments / total_comments * 100)
            if total_comments > 0 else 0
        )

        return {
            "total_comments": total_comments,
            "suspicious_comments": suspicious_comments,
            "suspicious_percentage": round(suspicious_percentage, 2),
            "top_spam_reasons": dict(all_reasons.most_common(5)),
            "spam_by_post": spam_by_post,
        }

    def format_report(self) -> str:
        """Formata o relatório como texto para impressão."""
        summary = self.generate_summary()
        
        lines = []
        lines.append("\n========== RELATÓRIO DE SPAM ==========")
        lines.append(f"\nTotal de comentários analisados: {summary['total_comments']}")
        lines.append(f"Comentários suspeitos: {summary['suspicious_comments']}")
        lines.append(f"Percentual de spam: {summary['suspicious_percentage']}%")
        
        if summary['top_spam_reasons']:
            lines.append("\nPrincipais motivos de spam:")
            for reason, count in summary['top_spam_reasons'].items():
                lines.append(f"  - {reason}: {count} ocorrências")
        
        lines.append("\nPor postagem:")
        for post_data in summary['spam_by_post']:
            post_id = post_data['post_id'][:30] + "..." if len(post_data['post_id']) > 30 else post_data['post_id']
            lines.append(
                f"  Post {post_id}: "
                f"{post_data['suspicious_comments']}/{post_data['total_comments']} suspeitos"
            )
        
        return "\n".join(lines)