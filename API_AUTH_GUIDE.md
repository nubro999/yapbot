# API 인증 문제 해결 가이드

실행 결과에서 발견된 **401 Unauthorized** 오류는 API 인증 문제입니다.

## 문제 상황

```
2025-10-18 06:01:08,814 - src.collectors.x_collector - ERROR - Tweepy error for @Theo_Network: 401 Unauthorized
2025-10-18 06:01:09,448 - src.collectors.reddit_collector - ERROR - Error in _search_subreddit: received 401 HTTP response
```

- X API: 401 Unauthorized
- Reddit API: 401 Unauthorized
- 수집된 데이터: 0개

## 해결 방법

### 1. X (Twitter) API 인증 문제

#### 문제 원인:
- API 키가 잘못되었거나 만료됨
- API Access Level이 부족함 (Read 권한 필요)
- Bearer Token 방식으로 전환 필요

#### 해결 방법:

**Option A: Bearer Token 사용 (추천)**

1. X Developer Portal 접속: https://developer.twitter.com/en/portal/dashboard
2. 프로젝트 선택 → App 선택
3. "Keys and tokens" 탭으로 이동
4. "Bearer Token" 생성 (Regenerate)
5. `.env` 파일 업데이트:

```bash
# Bearer Token만 사용하는 방식
X_API_KEY=AAAAAAAAAAAAAAAAAAAAABiH4wEAAAAAWF3Q2chMZk3eEJtobMqX2OQ517A%3DF21XcIx7x8mUA6xp1cCRDcEx5W3LlrC000dtwLY9jipUQbRkrX
```

**Option B: OAuth 1.0a 사용**

1. Consumer Keys 확인:
   - API Key
   - API Secret
2. Authentication Tokens 생성:
   - Access Token
   - Access Token Secret
3. `.env` 파일에 4개 모두 입력:

```bash
X_API_KEY=your_api_key
X_API_SECRET=your_api_secret
X_ACCESS_TOKEN=your_access_token
X_ACCESS_TOKEN_SECRET=your_access_token_secret
```

#### Access Level 확인:
- App Settings → User authentication settings
- Read 권한이 있는지 확인
- 없다면 "Set up" 클릭하여 권한 부여

#### 코드 수정 (필요시):

현재 `src/collectors/x_collector.py`는 Bearer Token과 OAuth 1.0a 모두 지원합니다.

Bearer Token만 사용하려면:

```python
# x_collector.py __init__ 수정
self.client = tweepy.Client(
    bearer_token=X_API_KEY,  # Bearer Token만 사용
    wait_on_rate_limit=True
)
```

---

### 2. Reddit API 인증 문제

#### 문제 원인:
- Client ID/Secret이 잘못됨
- App 타입이 잘못 설정됨

#### 해결 방법:

1. **Reddit App 생성/확인**

   https://www.reddit.com/prefs/apps 접속

2. **새 App 생성 (또는 기존 확인)**
   - Name: KaitoYAPBot
   - App type: **"script"** 선택 (중요!)
   - Description: Crypto research bot
   - About URL: (비워도 됨)
   - Redirect URI: http://localhost:8080

3. **Credentials 복사**
   - Client ID: App 이름 아래 작은 글씨
   - Client Secret: "secret" 옆의 긴 문자열

4. **.env 파일 업데이트**

```bash
REDDIT_CLIENT_ID=your_14char_client_id
REDDIT_CLIENT_SECRET=your_27char_secret
REDDIT_USER_AGENT=KaitoYAPBot/1.0
```

#### App Type이 중요한 이유:
- **script**: 개인 사용, OAuth 인증 간단
- **web app**: 웹 서비스용, OAuth 리디렉션 필요
- **installed app**: 설치형 앱, OAuth 리디렉션 필요

script가 아니면 401 오류 발생!

---

### 3. 인증 테스트

#### X API 테스트:

```python
python3 -c "
from src.collectors.x_collector import XCollector
collector = XCollector()
posts = collector.collect_chain_posts('theo')
print(f'수집된 포스트: {len(posts)}개')
"
```

#### Reddit API 테스트:

```python
python3 -c "
from src.collectors.reddit_collector import RedditCollector
collector = RedditCollector()
posts = collector.collect_chain_news('theo')
print(f'수집된 포스트: {len(posts)}개')
"
```

---

### 4. API 인증 없이 테스트하기

데이터 수집 없이 AI 생성만 테스트하고 싶다면:

#### Mock 데이터로 테스트:

```python
# test_without_api.py
from src.generators.post_generator import PostGenerator

mock_research = {
    'chain': 'theo',
    'insights': [
        {
            'type': 'kaito_metrics',
            'title': 'Kaito YAP Metrics',
            'data': {
                'yap_score': 850,
                'trending_rank': 5,
                'sentiment_score': 0.72
            },
            'priority': 'high'
        }
    ]
}

generator = PostGenerator()
post = generator.generate_post(
    chain='theo',
    length='medium',
    post_type='analysis',
    research_data=mock_research,
    language='ko'
)

print(post)
```

실행:
```bash
python3 test_without_api.py
```

---

## 5. 리서치 품질 개선

현재 문제:
- Mock Kaito 데이터만 사용 (parallel execution, evm compatibility 등 - Theo와 무관)
- 실제 Theo Network 데이터 없음

### 개선 방안:

#### A. API 인증 수정 후 재실행
위의 1, 2번 해결 방법 적용

#### B. Kaito Mock 데이터 커스터마이징

`src/collectors/kaito_scraper.py` 수정:

```python
def _mock_chain_metrics(self, chain_name: str) -> Dict:
    """체인별 맞춤 Mock 데이터"""

    chain_specific_data = {
        'theo': {
            'top_topics': [
                'decentralized identity',
                'privacy layer',
                'zero knowledge proofs'
            ],
            'yap_score': 720,
            'trending_rank': 12
        },
        'monad': {
            'top_topics': [
                'parallel execution',
                'evm compatibility',
                'layer 1'
            ],
            'yap_score': 850,
            'trending_rank': 5
        }
    }

    data = chain_specific_data.get(chain_name, {})

    return {
        'chain': chain_name,
        'yap_score': data.get('yap_score', 500),
        'trending_rank': data.get('trending_rank', 20),
        'social_volume': 12500,
        'sentiment_score': 0.72,
        'top_topics': data.get('top_topics', []),
        'influencer_mentions': 45,
        'source': 'kaito_mock',
        'timestamp': time.time()
    }
```

#### C. 수동으로 리서치 데이터 제공

```python
# custom_research.json
{
    "chain": "theo",
    "insights": [
        {
            "type": "trending_topics",
            "title": "트렌딩 토픽",
            "data": ["분산 신원", "프라이버시", "zkProof"],
            "priority": "high"
        },
        {
            "type": "sentiment",
            "title": "커뮤니티 감정",
            "data": {
                "overall": "positive",
                "sentiment_score": 0.68
            },
            "priority": "high"
        }
    ]
}
```

---

## 요약

### 즉시 해결:
1. X API Bearer Token 재생성 → `.env` 업데이트
2. Reddit App "script" 타입으로 생성 → `.env` 업데이트
3. `python3 main.py --validate` 실행하여 검증
4. `python3 main.py` 실행하여 theo 선택

### 임시 우회:
- Mock 데이터 테스트 스크립트 사용
- Kaito Mock 데이터를 Theo에 맞게 커스터마이징

### 장기 개선:
- Kaito API 실제 연동 (API 문서 확인)
- 캐싱 시스템 구축
- 에러 핸들링 개선 (401 시 재시도 로직)
