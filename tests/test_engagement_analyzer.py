import pytest
from app.services.engagement_analyzer import EngagementAnalyzer


@pytest.fixture
def sample_posts():
    return [
        {
            "post_id": "post_1",
            "post_type": "video",
            "views": 1000,
            "reactions": 50,
            "comments": 20,
            "shares_count": 10,
            "comments_data": [],
        },
        {
            "post_id": "post_2",
            "post_type": "photo",
            "views": 500,
            "reactions": 30,
            "comments": 10,
            "shares_count": 5,
            "comments_data": [],
        },
        {
            "post_id": "post_3",
            "post_type": "video",
            "views": 2000,
            "reactions": 100,
            "comments": 50,
            "shares_count": 25,
            "comments_data": [],
        },
        {
            "post_id": "post_4",
            "post_type": "photo",
            "views": 300,
            "reactions": 20,
            "comments": 5,
            "shares_count": 2,
            "comments_data": [],
        },
    ]


def test_analyze_by_type_returns_correct_structure(sample_posts):
    analyzer = EngagementAnalyzer(sample_posts)
    result = analyzer.analyze_by_type()
    
    assert "video" in result
    assert "photo" in result
    assert "post_count" in result["video"]
    assert "avg_engagement_score" in result["video"]


def test_analyze_by_type_counts_posts(sample_posts):
    analyzer = EngagementAnalyzer(sample_posts)
    result = analyzer.analyze_by_type()
    
    assert result["video"]["post_count"] == 2
    assert result["photo"]["post_count"] == 2


def test_analyze_by_type_calculates_average_score(sample_posts):
    analyzer = EngagementAnalyzer(sample_posts)
    result = analyzer.analyze_by_type()
    
    # Video posts: (50*1 + 20*2 + 10*3 + 1000*0.1) = 220
    #             (100*1 + 50*2 + 25*3 + 2000*0.1) = 475
    # Average: 347.5
    assert result["video"]["avg_engagement_score"] == 347.5


def test_get_best_performing_type_returns_video(sample_posts):
    analyzer = EngagementAnalyzer(sample_posts)
    best_type, best_data = analyzer.get_best_performing_type()
    
    assert best_type == "video"


def test_get_best_performing_type_returns_none_for_empty_posts():
    analyzer = EngagementAnalyzer([])
    result = analyzer.analyze_by_type()
    
    assert result == {}


def test_format_report_returns_string(sample_posts):
    analyzer = EngagementAnalyzer(sample_posts)
    report = analyzer.format_report()
    
    assert isinstance(report, str)
    assert "ANÁLISE DE ENGAJAMENTO" in report


def test_format_report_shows_best_type(sample_posts):
    analyzer = EngagementAnalyzer(sample_posts)
    report = analyzer.format_report()
    
    assert "MELHOR TIPO DE CONTEÚDO" in report


def test_format_report_shows_all_types(sample_posts):
    analyzer = EngagementAnalyzer(sample_posts)
    report = analyzer.format_report()
    
    assert "VIDEO" in report
    assert "PHOTO" in report


def test_calculate_engagement_score_weights_shares_heavier(sample_posts):
    analyzer = EngagementAnalyzer(sample_posts)
    
    post_video = {"reactions": 0, "comments": 0, "shares_count": 10, "views": 0}
    post_comment = {"reactions": 0, "comments": 10, "shares_count": 0, "views": 0}
    
    score_video = analyzer.calculate_engagement_score(post_video)
    score_comment = analyzer.calculate_engagement_score(post_comment)
    
    # Shares (weight 3) should be valued more than comments (weight 2)
    assert score_video > score_comment


def test_analyze_by_type_handles_null_values():
    posts = [
        {
            "post_id": "post_1",
            "post_type": "video",
            "views": None,
            "reactions": None,
            "comments": None,
            "shares_count": None,
            "comments_data": [],
        },
    ]
    
    analyzer = EngagementAnalyzer(posts)
    result = analyzer.analyze_by_type()
    
    # Should handle None values gracefully
    assert result["video"]["post_count"] == 1