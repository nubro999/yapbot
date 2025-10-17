# Kaito YAP 포스트 생성 봇 아키텍처
파이썬에서 kaito chain에서 제공하는 yap보상 시스템에서 글을 쓰는 인플루언서 봇을 만들거야.

계정의 포스팅들을 추출하고

kaito 리더보드에서 제공하는 체인들을 선택하고(monad, alloranetwork, Mira network, sonic 등이 있음 )그  정보를 레딧에서 가져오고

이걸 바탕으로 나만의 포스트를 창의적으로 생성하는 봇을 만들고 싶어. 포스팅은 직접할거야. 글만 작성하면 돼.

## 프로젝트 구조

```
kaito-post-bot/
│
├── config/
│   ├── chains.py            # 체인 설정 (monad, allora, sonic 등)
│   ├── accounts.py          # 분석할 X 계정 목록
│   └── settings.py          # API 키 및 환경 설정
│
├── src/
│   ├── collectors/
│   │   ├── x_collector.py       # X 계정 포스트 수집
│   │   ├── reddit_collector.py  # Reddit 뉴스 수집
│   │   └── kaito_scraper.py     # Kaito 리더보드 스크래핑
│   │
│   ├── research/
│   │   ├── chain_researcher.py  # 체인별 리서치 엔진
│   │   ├── trend_analyzer.py    # 트렌드 분석
│   │   └── data_aggregator.py   # 수집 데이터 통합
│   │
│   ├── generators/
│   │   ├── post_generator.py    # AI 포스트 생성기
│   │   ├── style_processor.py   # 글 스타일 처리 (분석/유머)
│   │   └── yap_optimizer.py     # YAP 점수 최적화
│   │
│   └── utils/
│       ├── logger.py
│       ├── rate_limiter.py
│       └── validators.py
│
├── templates/
│   ├── analysis_template.txt    # 분석 글 템플릿
│   └── humor_template.txt       # 유머 글 템플릿
│
├── data/                        # 수집/생성 데이터 저장
├── main.py                      # 메인 실행 파일
└── requirements.txt
```

## 입력 파라미터

```python
class PostRequest:
    target_chain: str     # "monad", "allora", "sonic", "mira"
    content_length: str   # "short"(~150자), "medium"(~280자), "long"(~400자)
    content_type: str     # "analysis", "humor"
```

## 핵심 플로우

```
1. 입력 받기 (target_chain, content_length, content_type)
   ↓
2. 자동 리서치
   - X 계정에서 해당 체인 관련 포스트 수집
   - Reddit에서 최신 뉴스/토론 수집
   - Kaito 리더보드에서 체인 데이터 수집
   ↓
3. 데이터 분석 및 인사이트 추출
   - 트렌드 키워드 추출
   - 감정 분석
   - 주요 이슈 식별
   ↓
4. AI 포스트 생성
   - 타입별 템플릿 적용 (분석/유머)
   - 길이 제한 적용
   - YAP 최적화 적용
   ↓
5. 최종 포스트 출력
```

## 주요 컴포넌트

### 1. Chain Researcher (`src/research/chain_researcher.py`)
```python
class ChainResearcher:
    def research_chain(self, chain_name: str) -> Dict:
        """체인에 대한 종합 리서치 수행"""
        
        # X 데이터 수집
        x_data = self.x_collector.collect_chain_posts(chain_name)
        
        # Reddit 데이터 수집  
        reddit_data = self.reddit_collector.collect_chain_news(chain_name)
        
        # Kaito 데이터 수집
        kaito_data = self.kaito_scraper.get_chain_metrics(chain_name)
        
        # 통합 분석
        return self.data_aggregator.aggregate_insights(
            x_data, reddit_data, kaito_data
        )
```

### 2. Post Generator (`src/generators/post_generator.py`)
```python
class PostGenerator:
    def generate_post(self, chain: str, length: str, 
                     post_type: str, research_data: Dict) -> str:
        """리서치 데이터 기반 포스트 생성"""
        
        # 템플릿 선택
        template = self.load_template(post_type)
        
        # AI 프롬프트 구성
        prompt = self.build_prompt(
            chain, length, post_type, research_data, template
        )
        
        # OpenAI API 호출
        generated_content = self.openai_client.generate(prompt)
        
        # YAP 최적화
        optimized_content = self.yap_optimizer.optimize(
            generated_content, chain
        )
        
        return optimized_content
```

### 3. Main Application (`main.py`)
```python
def generate_post(target_chain: str, content_length: str, content_type: str):
    """메인 실행 함수"""
    
    print(f"🔍 {target_chain} 리서치 시작...")
    
    # 1. 자동 리서치
    researcher = ChainResearcher()
    research_data = researcher.research_chain(target_chain)
    
    print(f"📊 리서치 완료 - {len(research_data['insights'])}개 인사이트 발견")
    
    # 2. 포스트 생성
    generator = PostGenerator()
    post_content = generator.generate_post(
        chain=target_chain,
        length=content_length,
        post_type=content_type,
        research_data=research_data
    )
    
    print(f"✅ 포스트 생성 완료")
    print(f"\n📝 생성된 포스트:")
    print("-" * 50)
    print(post_content)
    print("-" * 50)
    
    return post_content

# 사용 예시
if __name__ == "__main__":
    # CLI 인터페이스
    target_chain = input("체인 선택 (monad/allora/sonic/mira): ")
    content_length = input("길이 선택 (short/medium/long): ")
    content_type = input("타입 선택 (analysis/humor): ")
    
    result = generate_post(target_chain, content_length, content_type)
```

## 설정 파일

### Chain Configuration (`config/chains.py`)
```python
SUPPORTED_CHAINS = {
    'monad': {
        'name': 'Monad',
        'ticker': '$MONAD',
        'keywords': ['monad', 'parallel evm', 'keone hon'],
        'reddit_subs': ['cryptocurrency', 'ethfinance']
    },
    'allora': {
        'name': 'Allora Network', 
        'ticker': '$ALLO',
        'keywords': ['allora', 'decentralized ai'],
        'reddit_subs': ['cryptocurrency', 'artificial']
    },
    'sonic': {
        'name': 'Sonic',
        'ticker': '$SONIC', 
        'keywords': ['sonic', 'sonic labs'],
        'reddit_subs': ['gamefi', 'cryptocurrency']
    },
    'mira': {
        'name': 'Mira Network',
        'ticker': '$MIRA',
        'keywords': ['mira', 'mira protocol'],
        'reddit_subs': ['defi', 'cryptocurrency']
    }
}

LENGTH_CONFIGS = {
    'short': {'min_chars': 100, 'max_chars': 150, 'style': 'concise'},
    'medium': {'min_chars': 200, 'max_chars': 280, 'style': 'balanced'}, 
    'long': {'min_chars': 350, 'max_chars': 400, 'style': 'detailed'}
}

TYPE_CONFIGS = {
    'analysis': {
        'tone': 'professional',
        'include_data': True,
        'hashtags': 2-3
    },
    'humor': {
        'tone': 'casual', 
        'include_memes': True,
        'hashtags': 1-2
    }
}
```

### Templates (`templates/analysis_template.txt`)
```
당신은 {chain_name} 전문 크립토 분석가입니다.

리서치 데이터:
{research_summary}

요구사항:
- 길이: {length_requirement}
- 톤: 전문적이고 통찰력 있는 분석
- 포함요소: 데이터 기반 인사이트, 트렌드 분석
- 해시태그: {chain_ticker} 포함 2-3개

{length_requirement} 길이의 전문적인 {chain_name} 분석 포스트를 작성해주세요.
```

### Templates (`templates/humor_template.txt`)
```
당신은 재치있는 크립토 인플루언서입니다.

리서치 데이터:
{research_summary}

요구사항:
- 길이: {length_requirement}  
- 톤: 유머러스하지만 정보성 있는
- 포함요소: 재미있는 관점, 밈 요소
- 해시태그: {chain_ticker} 포함 1-2개

{length_requirement} 길이의 재미있고 매력적인 {chain_name} 포스트를 작성해주세요.
```

## 실행 예시

```bash
# 터미널에서 실행
python main.py

# 입력 예시:
# 체인 선택: monad
# 길이 선택: medium  
# 타입 선택: analysis

# 출력:
# 🔍 monad 리서치 시작...
# 📊 리서치 완료 - 15개 인사이트 발견
# ✅ 포스트 생성 완료
# 
# 📝 생성된 포스트:
# --------------------------------------------------
# Monad의 병렬 EVM 아키텍처가 주목받고 있다. 
# 최근 Reddit 커뮤니티에서 확인된 바에 따르면...
# [생성된 280자 분석 포스트]
# --------------------------------------------------
```

이 아키텍처는 입력 3개 파라미터만으로 자동 리서치부터 포스트 생성까지 완전 자동화된 시스템입니다.