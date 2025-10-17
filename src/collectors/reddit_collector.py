"""Reddit 데이터 수집기 - PRAW 사용"""
import praw
from typing import List, Dict, Optional
from datetime import datetime

from config.settings import (
    REDDIT_CLIENT_ID,
    REDDIT_CLIENT_SECRET,
    REDDIT_USER_AGENT,
    MAX_REDDIT_POSTS,
    REDDIT_TIME_FILTER
)
from config.chains import SUPPORTED_CHAINS
from src.utils.logger import get_logger
from src.utils.rate_limiter import RateLimiter

logger = get_logger(__name__)


class RedditCollector:
    """PRAW를 사용한 Reddit 데이터 수집기"""

    def __init__(self):
        """Reddit API 클라이언트 초기화"""
        self.reddit = praw.Reddit(
            client_id=REDDIT_CLIENT_ID,
            client_secret=REDDIT_CLIENT_SECRET,
            user_agent=REDDIT_USER_AGENT
        )
        self.rate_limiter = RateLimiter(max_requests=60, time_window=60)
        logger.info("RedditCollector initialized")

    def collect_chain_news(self, chain_name: str) -> List[Dict]:
        """특정 체인 관련 Reddit 포스트 수집"""
        logger.info(f"Collecting Reddit posts for chain: {chain_name}")

        chain_config = SUPPORTED_CHAINS.get(chain_name)
        if not chain_config:
            logger.warning(f"Chain not found: {chain_name}")
            return []

        keywords = chain_config['keywords']
        subreddits = chain_config['reddit_subs']

        all_posts = []

        # 각 서브레딧에서 키워드 검색
        for subreddit_name in subreddits:
            for keyword in keywords:
                try:
                    posts = self._search_subreddit(subreddit_name, keyword)
                    all_posts.extend(posts)
                    logger.info(f"Found {len(posts)} posts in r/{subreddit_name} for '{keyword}'")
                except Exception as e:
                    logger.error(f"Error searching r/{subreddit_name} for '{keyword}': {e}")

        # 중복 제거 (post id 기준)
        unique_posts = {post['id']: post for post in all_posts}.values()
        logger.info(f"Total unique posts collected: {len(unique_posts)}")

        return list(unique_posts)

    def _search_subreddit(self, subreddit_name: str, query: str, limit: int = 25) -> List[Dict]:
        """서브레딧 내 키워드 검색"""
        self.rate_limiter.wait_if_needed()

        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            posts = []

            # 검색 결과 가져오기
            for submission in subreddit.search(query, limit=limit, time_filter=REDDIT_TIME_FILTER):
                posts.append({
                    'id': submission.id,
                    'title': submission.title,
                    'text': submission.selftext,
                    'url': submission.url,
                    'score': submission.score,
                    'upvote_ratio': submission.upvote_ratio,
                    'num_comments': submission.num_comments,
                    'created_at': datetime.fromtimestamp(submission.created_utc).isoformat(),
                    'subreddit': subreddit_name,
                    'author': str(submission.author),
                    'source': 'reddit'
                })

            return posts

        except Exception as e:
            logger.error(f"Error in _search_subreddit: {e}")
            return []

    def get_hot_posts(self, subreddit_name: str, limit: int = 25) -> List[Dict]:
        """서브레딧의 인기 포스트 가져오기"""
        self.rate_limiter.wait_if_needed()

        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            posts = []

            for submission in subreddit.hot(limit=limit):
                posts.append({
                    'id': submission.id,
                    'title': submission.title,
                    'text': submission.selftext,
                    'score': submission.score,
                    'upvote_ratio': submission.upvote_ratio,
                    'num_comments': submission.num_comments,
                    'created_at': datetime.fromtimestamp(submission.created_utc).isoformat(),
                    'subreddit': subreddit_name,
                    'source': 'reddit'
                })

            return posts

        except Exception as e:
            logger.error(f"Error getting hot posts from r/{subreddit_name}: {e}")
            return []

    def get_top_comments(self, post_id: str, limit: int = 10) -> List[Dict]:
        """포스트의 상위 댓글 가져오기"""
        self.rate_limiter.wait_if_needed()

        try:
            submission = self.reddit.submission(id=post_id)
            submission.comment_sort = 'top'
            submission.comments.replace_more(limit=0)

            comments = []
            for comment in submission.comments[:limit]:
                comments.append({
                    'id': comment.id,
                    'text': comment.body,
                    'score': comment.score,
                    'created_at': datetime.fromtimestamp(comment.created_utc).isoformat(),
                    'author': str(comment.author)
                })

            return comments

        except Exception as e:
            logger.error(f"Error getting comments for post {post_id}: {e}")
            return []


if __name__ == '__main__':
    # 테스트
    collector = RedditCollector()
    posts = collector.collect_chain_news('monad')
    print(f"Collected {len(posts)} posts")
    if posts:
        print("\nSample post:")
        print(posts[0])
