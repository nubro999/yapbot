"""체인별 리서치 엔진"""
from typing import Dict, List
from datetime import datetime

from src.collectors.x_collector import XCollector
from src.collectors.reddit_collector import RedditCollector
from src.collectors.kaito_scraper import KaitoScraper
from src.research.data_aggregator import DataAggregator
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ChainResearcher:
    """체인에 대한 종합 리서치 수행"""

    def __init__(self):
        self.x_collector = XCollector()
        self.reddit_collector = RedditCollector()
        self.kaito_scraper = KaitoScraper()
        self.aggregator = DataAggregator()
        logger.info("ChainResearcher initialized")

    def research_chain(self, chain_name: str) -> Dict:
        """체인에 대한 종합 리서치 수행"""
        logger.info(f"🔍 Starting comprehensive research for: {chain_name}")

        research_data = {
            'chain': chain_name,
            'timestamp': datetime.now().isoformat(),
            'x_data': [],
            'reddit_data': [],
            'kaito_data': {},
            'insights': []
        }

        try:
            # 1. X 데이터 수집
            logger.info("Collecting X data...")
            research_data['x_data'] = self.x_collector.collect_chain_posts(chain_name)
            logger.info(f"✓ Collected {len(research_data['x_data'])} X posts")

            # 2. Reddit 데이터 수집
            logger.info("Collecting Reddit data...")
            research_data['reddit_data'] = self.reddit_collector.collect_chain_news(chain_name)
            logger.info(f"✓ Collected {len(research_data['reddit_data'])} Reddit posts")

            # 3. Kaito 데이터 수집
            logger.info("Collecting Kaito metrics...")
            research_data['kaito_data'] = self.kaito_scraper.get_chain_metrics(chain_name)
            logger.info(f"✓ Retrieved Kaito metrics")

            # 4. 통합 분석
            logger.info("Aggregating insights...")
            research_data['insights'] = self.aggregator.aggregate_insights(
                x_data=research_data['x_data'],
                reddit_data=research_data['reddit_data'],
                kaito_data=research_data['kaito_data']
            )
            logger.info(f"✓ Generated {len(research_data['insights'])} insights")

            # 5. 요약 통계
            research_data['summary'] = self._generate_summary(research_data)

            logger.info(f"✅ Research complete for {chain_name}")
            return research_data

        except Exception as e:
            logger.error(f"Error during research: {e}")
            return research_data

    def _generate_summary(self, research_data: Dict) -> Dict:
        """리서치 데이터 요약 생성"""
        return {
            'total_x_posts': len(research_data.get('x_data', [])),
            'total_reddit_posts': len(research_data.get('reddit_data', [])),
            'total_insights': len(research_data.get('insights', [])),
            'kaito_score': research_data.get('kaito_data', {}).get('yap_score', 0),
            'trending_topics': research_data.get('kaito_data', {}).get('top_topics', []),
            'sentiment': research_data.get('kaito_data', {}).get('sentiment_score', 0)
        }

    def quick_research(self, chain_name: str) -> Dict:
        """빠른 리서치 (캐시된 데이터 우선 사용)"""
        logger.info(f"Quick research for: {chain_name}")

        # Kaito 데이터만 가져오기 (가장 빠름)
        kaito_data = self.kaito_scraper.get_chain_metrics(chain_name)

        return {
            'chain': chain_name,
            'quick_insights': kaito_data.get('top_topics', []),
            'sentiment': kaito_data.get('sentiment_score', 0),
            'trending_rank': kaito_data.get('trending_rank', 0)
        }


if __name__ == '__main__':
    # 테스트
    researcher = ChainResearcher()
    result = researcher.research_chain('monad')
    print("\n=== Research Results ===")
    print(f"Chain: {result['chain']}")
    print(f"Summary: {result.get('summary')}")
    print(f"Insights: {len(result.get('insights', []))}")
