"""YAP 점수 최적화기"""
import re
from typing import Dict, List

from config.chains import SUPPORTED_CHAINS, YAP_OPTIMIZATION_KEYWORDS
from src.utils.logger import get_logger

logger = get_logger(__name__)


class YAPOptimizer:
    """Kaito YAP 점수 최적화"""

    def __init__(self):
        self.yap_keywords = YAP_OPTIMIZATION_KEYWORDS
        logger.info("YAPOptimizer initialized")

    def optimize(self, content: str, chain: str) -> str:
        """포스트 내용을 YAP 점수 최적화"""
        logger.info(f"Optimizing content for YAP score (chain: {chain})")

        # 1. 체인 정보 가져오기
        chain_config = SUPPORTED_CHAINS.get(chain, {})
        chain_ticker = chain_config.get('ticker', f'${chain.upper()}')

        # 2. 체인 티커 확인 및 추가
        if chain_ticker not in content:
            content = self._add_chain_ticker(content, chain_ticker)

        # 3. 해시태그 최적화
        content = self._optimize_hashtags(content, chain_config)

        # 4. 포맷팅 최적화
        content = self._optimize_formatting(content)

        logger.info("YAP optimization complete")
        return content

    def _add_chain_ticker(self, content: str, ticker: str) -> str:
        """체인 티커 추가"""
        # 해시태그가 있는 경우 마지막 해시태그 앞에 추가
        hashtags = re.findall(r'#\w+', content)

        if hashtags:
            # 마지막 해시태그 앞에 삽입
            last_hashtag = hashtags[-1]
            content = content.replace(
                last_hashtag,
                f"{ticker} {last_hashtag}",
                1
            )
        else:
            # 해시태그가 없으면 끝에 추가
            content = f"{content.rstrip()} {ticker}"

        return content

    def _optimize_hashtags(self, content: str, chain_config: Dict) -> str:
        """해시태그 최적화"""
        # 기존 해시태그 추출
        existing_hashtags = re.findall(r'#\w+', content)

        # 체인의 키워드 기반 추천 해시태그
        chain_keywords = chain_config.get('keywords', [])
        chain_name = chain_config.get('name', '')

        # 추천 해시태그 생성
        recommended_tags = []
        for keyword in chain_keywords[:2]:  # 상위 2개만
            tag = f"#{keyword.replace(' ', '')}"
            if tag.lower() not in [h.lower() for h in existing_hashtags]:
                recommended_tags.append(tag)

        # 해시태그가 부족하면 추가
        total_tags = len(existing_hashtags)
        if total_tags < 2 and recommended_tags:
            tags_to_add = recommended_tags[:2 - total_tags]
            content = f"{content.rstrip()} {' '.join(tags_to_add)}"

        return content

    def _optimize_formatting(self, content: str) -> str:
        """포맷팅 최적화"""
        # 여러 공백을 하나로
        content = re.sub(r'\s+', ' ', content)

        # 문장 끝 공백 제거
        content = content.strip()

        # 해시태그 앞에 공백 보장
        content = re.sub(r'(\w)(#)', r'\1 #', content)

        # 티커 앞에 공백 보장
        content = re.sub(r'(\w)(\$[A-Z]+)', r'\1 \2', content)

        return content

    def score_content(self, content: str, chain: str) -> Dict:
        """포스트의 YAP 점수 예측 (간단한 휴리스틱)"""
        score = 0
        factors = []

        # 1. 길이 점수 (150-280자가 최적)
        length = len(content)
        if 150 <= length <= 280:
            score += 20
            factors.append("Optimal length")
        elif 100 <= length <= 400:
            score += 10
            factors.append("Acceptable length")

        # 2. 키워드 점수
        content_lower = content.lower()
        keyword_count = sum(1 for kw in self.yap_keywords if kw in content_lower)
        score += min(keyword_count * 5, 25)
        if keyword_count > 0:
            factors.append(f"{keyword_count} YAP keywords")

        # 3. 해시태그 점수
        hashtags = re.findall(r'#\w+', content)
        if 2 <= len(hashtags) <= 4:
            score += 15
            factors.append("Good hashtag usage")
        elif hashtags:
            score += 8
            factors.append("Has hashtags")

        # 4. 체인 티커 포함
        chain_config = SUPPORTED_CHAINS.get(chain, {})
        chain_ticker = chain_config.get('ticker', '')
        if chain_ticker and chain_ticker in content:
            score += 15
            factors.append("Chain ticker included")

        # 5. 데이터/숫자 포함 (신뢰성)
        if re.search(r'\d+', content):
            score += 10
            factors.append("Contains data/numbers")

        # 6. 질문이나 CTA 포함
        if '?' in content or any(word in content_lower for word in ['check', 'learn', 'discover']):
            score += 10
            factors.append("Has engagement hook")

        return {
            'estimated_score': min(score, 100),
            'factors': factors,
            'length': length,
            'hashtags': len(hashtags),
            'has_ticker': chain_ticker in content if chain_ticker else False
        }

    def suggest_improvements(self, content: str, chain: str) -> List[str]:
        """개선 사항 제안"""
        suggestions = []
        score_data = self.score_content(content, chain)

        # 길이 체크
        length = score_data['length']
        if length < 100:
            suggestions.append("Content too short - aim for 150-280 characters")
        elif length > 400:
            suggestions.append("Content too long - trim to under 400 characters")

        # 해시태그 체크
        if score_data['hashtags'] < 2:
            suggestions.append("Add more hashtags (2-4 recommended)")
        elif score_data['hashtags'] > 5:
            suggestions.append("Too many hashtags - reduce to 2-4")

        # 티커 체크
        if not score_data['has_ticker']:
            suggestions.append(f"Add chain ticker for visibility")

        # 키워드 체크
        if 'YAP keywords' not in ' '.join(score_data['factors']):
            suggestions.append("Include trending keywords: analysis, insight, trend, breaking")

        return suggestions


if __name__ == '__main__':
    # 테스트
    optimizer = YAPOptimizer()

    sample_content = "Monad's parallel EVM architecture shows promising scalability improvements. Early testnet results indicate 10x performance gains. #Blockchain"

    optimized = optimizer.optimize(sample_content, 'monad')
    print("Original:", sample_content)
    print("\nOptimized:", optimized)

    score = optimizer.score_content(optimized, 'monad')
    print(f"\nEstimated YAP Score: {score['estimated_score']}/100")
    print(f"Factors: {', '.join(score['factors'])}")

    suggestions = optimizer.suggest_improvements(sample_content, 'monad')
    if suggestions:
        print("\nSuggestions:")
        for s in suggestions:
            print(f"- {s}")
