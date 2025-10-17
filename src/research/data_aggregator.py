"""데이터 통합 및 인사이트 생성기"""
from typing import Dict, List
from datetime import datetime

from src.research.trend_analyzer import TrendAnalyzer
from src.utils.logger import get_logger

logger = get_logger(__name__)


class DataAggregator:
    """수집된 데이터를 통합하고 인사이트 생성"""

    def __init__(self):
        self.trend_analyzer = TrendAnalyzer()
        logger.info("DataAggregator initialized")

    def aggregate_insights(
        self,
        x_data: List[Dict],
        reddit_data: List[Dict],
        kaito_data: Dict
    ) -> List[Dict]:
        """모든 데이터 소스에서 인사이트 추출"""
        logger.info("Aggregating insights from all data sources")

        insights = []

        # 1. 트렌딩 토픽
        trending_topics = self.trend_analyzer.identify_trending_topics(x_data, reddit_data)
        if trending_topics:
            insights.append({
                'type': 'trending_topics',
                'title': 'Trending Topics',
                'data': trending_topics,
                'priority': 'high'
            })

        # 2. 감정 분석
        all_texts = [post.get('text', '') for post in x_data]
        all_texts += [f"{post.get('title', '')} {post.get('text', '')}" for post in reddit_data]

        if all_texts:
            sentiment = self.trend_analyzer.analyze_sentiment(all_texts)
            insights.append({
                'type': 'sentiment',
                'title': 'Community Sentiment',
                'data': sentiment,
                'priority': 'high'
            })

        # 3. 인기 해시태그
        hashtags = self.trend_analyzer.extract_hashtags(all_texts)
        if hashtags:
            insights.append({
                'type': 'hashtags',
                'title': 'Popular Hashtags',
                'data': hashtags[:5],
                'priority': 'medium'
            })

        # 4. X 참여도 분석
        if x_data:
            x_engagement = self.trend_analyzer.analyze_engagement(x_data)
            insights.append({
                'type': 'x_engagement',
                'title': 'X Engagement Metrics',
                'data': x_engagement,
                'priority': 'medium'
            })

        # 5. Reddit 참여도 분석
        if reddit_data:
            reddit_engagement = self.trend_analyzer.analyze_engagement(reddit_data)
            insights.append({
                'type': 'reddit_engagement',
                'title': 'Reddit Engagement Metrics',
                'data': reddit_engagement,
                'priority': 'medium'
            })

        # 6. Kaito 메트릭
        if kaito_data:
            insights.append({
                'type': 'kaito_metrics',
                'title': 'Kaito YAP Metrics',
                'data': {
                    'yap_score': kaito_data.get('yap_score'),
                    'trending_rank': kaito_data.get('trending_rank'),
                    'sentiment_score': kaito_data.get('sentiment_score'),
                    'social_volume': kaito_data.get('social_volume')
                },
                'priority': 'high'
            })

        # 7. 키워드 분석
        if all_texts:
            keywords = self.trend_analyzer.extract_keywords(all_texts, top_n=10)
            insights.append({
                'type': 'keywords',
                'title': 'Top Keywords',
                'data': keywords,
                'priority': 'low'
            })

        logger.info(f"Generated {len(insights)} insights")
        return insights

    def format_insights_for_prompt(self, insights: List[Dict]) -> str:
        """인사이트를 AI 프롬프트용 텍스트로 포맷팅"""
        formatted = []

        for insight in insights:
            title = insight.get('title', '')
            data = insight.get('data', {})
            insight_type = insight.get('type', '')

            if insight_type == 'trending_topics':
                topics_str = ', '.join(data)
                formatted.append(f"**{title}**: {topics_str}")

            elif insight_type == 'sentiment':
                formatted.append(
                    f"**{title}**: {data.get('overall')} "
                    f"(score: {data.get('sentiment_score', 0):.3f})"
                )

            elif insight_type == 'hashtags':
                tags = [f"{h['hashtag']} ({h['frequency']})" for h in data]
                formatted.append(f"**{title}**: {', '.join(tags)}")

            elif insight_type in ['x_engagement', 'reddit_engagement']:
                formatted.append(
                    f"**{title}**: "
                    f"Avg Likes: {data.get('avg_likes', 0)}, "
                    f"Avg Comments: {data.get('avg_comments', 0)}"
                )

            elif insight_type == 'kaito_metrics':
                formatted.append(
                    f"**{title}**: "
                    f"YAP Score: {data.get('yap_score', 0)}, "
                    f"Rank: #{data.get('trending_rank', 0)}"
                )

            elif insight_type == 'keywords':
                top_5 = [f"{k['keyword']} ({k['frequency']})" for k in data[:5]]
                formatted.append(f"**{title}**: {', '.join(top_5)}")

        return '\n'.join(formatted)

    def create_research_summary(self, insights: List[Dict], chain_name: str) -> str:
        """리서치 요약 생성"""
        summary = f"# Research Summary: {chain_name}\n\n"
        summary += f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        # 우선순위별 정렬
        high_priority = [i for i in insights if i.get('priority') == 'high']
        medium_priority = [i for i in insights if i.get('priority') == 'medium']
        low_priority = [i for i in insights if i.get('priority') == 'low']

        if high_priority:
            summary += "## Key Insights\n"
            summary += self.format_insights_for_prompt(high_priority) + "\n\n"

        if medium_priority:
            summary += "## Engagement Metrics\n"
            summary += self.format_insights_for_prompt(medium_priority) + "\n\n"

        if low_priority:
            summary += "## Additional Data\n"
            summary += self.format_insights_for_prompt(low_priority) + "\n\n"

        return summary


if __name__ == '__main__':
    # 테스트
    aggregator = DataAggregator()

    mock_x_data = [
        {'text': 'Monad parallel EVM is amazing! #MONAD', 'likes': 150, 'replies': 20}
    ]
    mock_reddit_data = [
        {'title': 'Monad discussion', 'text': 'Very bullish on Monad', 'score': 85, 'num_comments': 12}
    ]
    mock_kaito_data = {'yap_score': 850, 'trending_rank': 5, 'sentiment_score': 0.72}

    insights = aggregator.aggregate_insights(mock_x_data, mock_reddit_data, mock_kaito_data)
    print(f"Generated {len(insights)} insights")

    summary = aggregator.create_research_summary(insights, 'monad')
    print("\n" + summary)
