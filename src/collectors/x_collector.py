"""X (Twitter) 데이터 수집기 - X API v2 사용"""
import tweepy
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import time

from config.settings import (
    X_API_KEY,
    X_API_SECRET,
    X_ACCESS_TOKEN,
    X_ACCESS_TOKEN_SECRET,
    X_RATE_LIMIT,
    MAX_X_POSTS_PER_ACCOUNT
)
from config.accounts import INFLUENCER_ACCOUNTS
from src.utils.logger import get_logger
from src.utils.rate_limiter import RateLimiter

logger = get_logger(__name__)


class XCollector:
    """X API v2를 사용한 트윗 수집기"""

    def __init__(self):
        """X API v2 클라이언트 초기화"""
        self.client = tweepy.Client(
            bearer_token=X_API_KEY,
            consumer_key=X_API_KEY,
            consumer_secret=X_API_SECRET,
            access_token=X_ACCESS_TOKEN,
            access_token_secret=X_ACCESS_TOKEN_SECRET,
            wait_on_rate_limit=True
        )
        self.rate_limiter = RateLimiter(
            max_requests=X_RATE_LIMIT['requests_per_15min'],
            time_window=900  # 15 minutes
        )
        logger.info("XCollector initialized with API v2")

    def collect_chain_posts(self, chain_name: str, days_back: int = 7) -> List[Dict]:
        """특정 체인 관련 포스트 수집"""
        logger.info(f"Collecting X posts for chain: {chain_name}")

        accounts = INFLUENCER_ACCOUNTS.get(chain_name, [])
        if not accounts:
            logger.warning(f"No accounts configured for chain: {chain_name}")
            return []

        all_posts = []
        for account in accounts:
            try:
                posts = self._get_user_tweets(account, days_back)
                all_posts.extend(posts)
                logger.info(f"Collected {len(posts)} tweets from @{account}")
            except Exception as e:
                logger.error(f"Error collecting from @{account}: {e}")

        logger.info(f"Total posts collected: {len(all_posts)}")
        return all_posts

    def _get_user_tweets(self, username: str, days_back: int = 7) -> List[Dict]:
        """사용자의 최근 트윗 가져오기"""
        self.rate_limiter.wait_if_needed()

        try:
            # 사용자 ID 가져오기
            user = self.client.get_user(username=username)
            if not user.data:
                logger.warning(f"User not found: {username}")
                return []

            user_id = user.data.id

            # 날짜 계산
            start_time = datetime.utcnow() - timedelta(days=days_back)

            # 트윗 가져오기 (API v2)
            tweets = self.client.get_users_tweets(
                id=user_id,
                max_results=MAX_X_POSTS_PER_ACCOUNT,
                start_time=start_time,
                tweet_fields=['created_at', 'public_metrics', 'text'],
                exclude=['retweets', 'replies']
            )

            if not tweets.data:
                return []

            # 데이터 정규화
            posts = []
            for tweet in tweets.data:
                posts.append({
                    'id': tweet.id,
                    'text': tweet.text,
                    'created_at': tweet.created_at.isoformat(),
                    'author': username,
                    'likes': tweet.public_metrics['like_count'],
                    'retweets': tweet.public_metrics['retweet_count'],
                    'replies': tweet.public_metrics['reply_count'],
                    'source': 'x'
                })

            return posts

        except tweepy.TweepyException as e:
            logger.error(f"Tweepy error for @{username}: {e}")
            return []

    def search_tweets(self, query: str, max_results: int = 50) -> List[Dict]:
        """키워드로 트윗 검색"""
        self.rate_limiter.wait_if_needed()

        try:
            tweets = self.client.search_recent_tweets(
                query=query,
                max_results=max_results,
                tweet_fields=['created_at', 'public_metrics', 'author_id', 'text']
            )

            if not tweets.data:
                return []

            posts = []
            for tweet in tweets.data:
                posts.append({
                    'id': tweet.id,
                    'text': tweet.text,
                    'created_at': tweet.created_at.isoformat(),
                    'author_id': tweet.author_id,
                    'likes': tweet.public_metrics['like_count'],
                    'retweets': tweet.public_metrics['retweet_count'],
                    'source': 'x_search'
                })

            return posts

        except tweepy.TweepyException as e:
            logger.error(f"Search error for query '{query}': {e}")
            return []


if __name__ == '__main__':
    # 테스트
    collector = XCollector()
    posts = collector.collect_chain_posts('monad')
    print(f"Collected {len(posts)} posts")
    if posts:
        print("\nSample post:")
        print(posts[0])
