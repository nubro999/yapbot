"""트렌드 분석기"""
from typing import List, Dict
from collections import Counter
import re

from src.utils.logger import get_logger

logger = get_logger(__name__)


class TrendAnalyzer:
    """소셜 데이터에서 트렌드 추출 및 분석"""

    def __init__(self):
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'is', 'are', 'was', 'were', 'been', 'be', 'have', 'has',
            'had', 'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may',
            'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you',
            'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who', 'when', 'where',
            'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more', 'most',
            'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same',
            'so', 'than', 'too', 'very', 's', 't', 'just', 'now'
        }
        logger.info("TrendAnalyzer initialized")

    def extract_keywords(self, texts: List[str], top_n: int = 20) -> List[Dict]:
        """텍스트에서 키워드 추출"""
        all_words = []

        for text in texts:
            # 텍스트 정규화
            text = text.lower()
            # 특수문자 제거 (해시태그, 멘션은 유지)
            words = re.findall(r'#?\w+', text)

            # 스톱워드 제거 및 필터링
            filtered_words = [
                word for word in words
                if len(word) > 2 and word.lower() not in self.stop_words
            ]

            all_words.extend(filtered_words)

        # 빈도 계산
        word_freq = Counter(all_words)
        top_keywords = [
            {'keyword': word, 'frequency': freq}
            for word, freq in word_freq.most_common(top_n)
        ]

        logger.info(f"Extracted {len(top_keywords)} keywords from {len(texts)} texts")
        return top_keywords

    def extract_hashtags(self, texts: List[str]) -> List[Dict]:
        """해시태그 추출 및 빈도 분석"""
        hashtags = []

        for text in texts:
            tags = re.findall(r'#\w+', text.lower())
            hashtags.extend(tags)

        tag_freq = Counter(hashtags)
        top_hashtags = [
            {'hashtag': tag, 'frequency': freq}
            for tag, freq in tag_freq.most_common(10)
        ]

        logger.info(f"Extracted {len(top_hashtags)} hashtags")
        return top_hashtags

    def analyze_sentiment(self, texts: List[str]) -> Dict:
        """간단한 감정 분석"""
        positive_words = {
            'good', 'great', 'awesome', 'excellent', 'amazing', 'bullish',
            'moon', 'pump', 'gain', 'profit', 'win', 'success', 'innovative',
            'revolutionary', 'breakthrough', 'exciting', 'promising'
        }

        negative_words = {
            'bad', 'terrible', 'awful', 'bearish', 'dump', 'loss', 'scam',
            'rug', 'fail', 'crash', 'down', 'drop', 'concern', 'worry', 'risk'
        }

        positive_count = 0
        negative_count = 0
        total_words = 0

        for text in texts:
            words = set(text.lower().split())
            positive_count += len(words & positive_words)
            negative_count += len(words & negative_words)
            total_words += len(words)

        sentiment_score = (positive_count - negative_count) / max(total_words, 1)

        return {
            'sentiment_score': round(sentiment_score, 4),
            'positive_signals': positive_count,
            'negative_signals': negative_count,
            'overall': 'positive' if sentiment_score > 0.01 else 'negative' if sentiment_score < -0.01 else 'neutral'
        }

    def identify_trending_topics(self, x_data: List[Dict], reddit_data: List[Dict]) -> List[str]:
        """X와 Reddit 데이터에서 트렌딩 토픽 식별"""
        # X 텍스트
        x_texts = [post.get('text', '') for post in x_data]

        # Reddit 텍스트 (제목 + 본문)
        reddit_texts = [
            f"{post.get('title', '')} {post.get('text', '')}"
            for post in reddit_data
        ]

        all_texts = x_texts + reddit_texts

        # 키워드 추출
        keywords = self.extract_keywords(all_texts, top_n=15)

        # 상위 키워드만 반환
        trending_topics = [kw['keyword'] for kw in keywords[:10]]

        logger.info(f"Identified {len(trending_topics)} trending topics")
        return trending_topics

    def analyze_engagement(self, posts: List[Dict]) -> Dict:
        """게시물 참여도 분석"""
        if not posts:
            return {'avg_likes': 0, 'avg_comments': 0, 'total_engagement': 0}

        total_likes = sum(post.get('likes', post.get('score', 0)) for post in posts)
        total_comments = sum(
            post.get('replies', post.get('num_comments', 0))
            for post in posts
        )

        return {
            'avg_likes': round(total_likes / len(posts), 2),
            'avg_comments': round(total_comments / len(posts), 2),
            'total_engagement': total_likes + total_comments,
            'total_posts': len(posts)
        }


if __name__ == '__main__':
    # 테스트
    analyzer = TrendAnalyzer()

    sample_texts = [
        "Monad's parallel EVM is revolutionary! #MONAD #Layer1",
        "Just analyzed Monad architecture - very bullish on parallel execution",
        "Monad testnet performance is amazing"
    ]

    keywords = analyzer.extract_keywords(sample_texts)
    print("Keywords:", keywords)

    sentiment = analyzer.analyze_sentiment(sample_texts)
    print("Sentiment:", sentiment)

    hashtags = analyzer.extract_hashtags(sample_texts)
    print("Hashtags:", hashtags)
