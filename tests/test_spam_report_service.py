import pytest
from app.services.spam_report_service import SpamReportService


@pytest.fixture
def sample_posts():
    return [
        {
            "post_id": "post_123",
            "comments_data": [
                {
                    "comment_id": "c1",
                    "message": "Ótima notícia!",
                    "is_suspicious": False,
                    "suspicious_reasons": [],
                    "urls": [],
                },
                {
                    "comment_id": "c2",
                    "message": "Ganhe dinheiro rápido! clique aqui",
                    "is_suspicious": True,
                    "suspicious_reasons": ["Termo suspeito: ganhe dinheiro", "Termo suspeito: clique aqui"],
                    "urls": [],
                },
            ],
        },
        {
            "post_id": "post_456",
            "comments_data": [
                {
                    "comment_id": "c3",
                    "message": "Confira www.exemplo.com",
                    "is_suspicious": True,
                    "suspicious_reasons": ["Contém link externo"],
                    "urls": ["www.exemplo.com"],
                },
            ],
        },
    ]


def test_generate_summary_counts_total_comments(sample_posts):
    service = SpamReportService(sample_posts)
    summary = service.generate_summary()
    
    assert summary["total_comments"] == 3


def test_generate_summary_counts_suspicious_comments(sample_posts):
    service = SpamReportService(sample_posts)
    summary = service.generate_summary()
    
    assert summary["suspicious_comments"] == 2


def test_generate_summary_calculates_percentage(sample_posts):
    service = SpamReportService(sample_posts)
    summary = service.generate_summary()
    
    assert summary["suspicious_percentage"] == pytest.approx(66.67, rel=0.01)


def test_generate_summary_identifies_top_spam_reasons(sample_posts):
    service = SpamReportService(sample_posts)
    summary = service.generate_summary()
    
    assert "Contém link externo" in summary["top_spam_reasons"]
    assert "Termo suspeito: ganhe dinheiro" in summary["top_spam_reasons"]


def test_generate_summary_handles_empty_posts():
    service = SpamReportService([])
    summary = service.generate_summary()
    
    assert summary["total_comments"] == 0
    assert summary["suspicious_comments"] == 0
    assert summary["suspicious_percentage"] == 0


def test_format_report_returns_string(sample_posts):
    service = SpamReportService(sample_posts)
    report = service.format_report()
    
    assert isinstance(report, str)
    assert "RELATÓRIO DE SPAM" in report
    assert "Total de comentários analisados: 3" in report
    assert "Comentários suspeitos: 2" in report


def test_format_report_shows_percentage(sample_posts):
    service = SpamReportService(sample_posts)
    report = service.format_report()
    
    assert "Percentual de spam: 66.67%" in report or "Percentual de spam: 66.7%" in report


def test_format_report_lists_spam_reasons(sample_posts):
    service = SpamReportService(sample_posts)
    report = service.format_report()
    
    assert "Principais motivos de spam" in report
    assert "Contém link externo" in report


def test_format_report_shows_per_post_breakdown(sample_posts):
    service = SpamReportService(sample_posts)
    report = service.format_report()
    
    assert "Por postagem" in report
    assert "post_123" in report


def test_generate_summary_returns_correct_structure(sample_posts):
    service = SpamReportService(sample_posts)
    summary = service.generate_summary()
    
    assert "total_comments" in summary
    assert "suspicious_comments" in summary
    assert "suspicious_percentage" in summary
    assert "top_spam_reasons" in summary
    assert "spam_by_post" in summary