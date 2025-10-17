"""AI 포스트 생성기 - OpenAI GPT-4o 사용"""
from typing import Dict, List
import openai
from pathlib import Path

from config.settings import OPENAI_API_KEY, OPENAI_MODEL, OPENAI_TEMPERATURE
from config.chains import LENGTH_CONFIGS, TYPE_CONFIGS, SUPPORTED_CHAINS
from src.research.data_aggregator import DataAggregator
from src.generators.yap_optimizer import YAPOptimizer
from src.utils.logger import get_logger

logger = get_logger(__name__)


class PostGenerator:
    """OpenAI를 사용한 포스트 생성기"""

    def __init__(self):
        openai.api_key = OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
        self.aggregator = DataAggregator()
        self.yap_optimizer = YAPOptimizer()
        self.templates_dir = Path(__file__).parent.parent.parent / 'templates'
        logger.info(f"PostGenerator initialized with model: {OPENAI_MODEL}")

    def generate_post(
        self,
        chain: str,
        length: str,
        post_type: str,
        research_data: Dict,
        language: str = 'ko'
    ) -> str:
        """리서치 데이터 기반 포스트 생성"""
        logger.info(f"Generating {length} {post_type} post for {chain} in {language}")

        # 1. 설정 가져오기
        chain_config = SUPPORTED_CHAINS.get(chain, {})
        length_config = LENGTH_CONFIGS.get(length, LENGTH_CONFIGS['medium'])
        type_config = TYPE_CONFIGS.get(post_type, TYPE_CONFIGS['analysis'])

        # 2. 템플릿 로드
        template = self._load_template(post_type, language)

        # 3. 리서치 요약 생성
        insights = research_data.get('insights', [])
        research_summary = self.aggregator.format_insights_for_prompt(insights)

        # 4. 프롬프트 구성
        prompt = self._build_prompt(
            chain=chain,
            chain_config=chain_config,
            length_config=length_config,
            type_config=type_config,
            research_summary=research_summary,
            template=template,
            language=language
        )

        # 5. OpenAI API 호출
        logger.info("Calling OpenAI API...")
        generated_content = self._call_openai(prompt, length_config)

        # 6. YAP 최적화
        logger.info("Optimizing for YAP score...")
        optimized_content = self.yap_optimizer.optimize(generated_content, chain)

        logger.info("✅ Post generation complete")
        return optimized_content

    def _load_template(self, post_type: str, language: str = 'ko') -> str:
        """템플릿 파일 로드"""
        # 한국어 템플릿 우선 시도
        if language == 'ko':
            template_file_ko = self.templates_dir / f'{post_type}_template_ko.txt'
            if template_file_ko.exists():
                try:
                    with open(template_file_ko, 'r', encoding='utf-8') as f:
                        return f.read()
                except Exception as e:
                    logger.warning(f"Error reading Korean template: {e}")

        # 기본 영어 템플릿
        template_file = self.templates_dir / f'{post_type}_template.txt'
        try:
            with open(template_file, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            logger.warning(f"Template not found: {template_file}, using default")
            return self._get_default_template(post_type, language)

    def _get_default_template(self, post_type: str, language: str = 'ko') -> str:
        """기본 템플릿 반환"""
        if language == 'ko':
            if post_type == 'analysis':
                return """당신은 {chain_name} 전문 크립토 애널리스트입니다.

리서치 데이터:
{research_summary}

전문적이고 데이터 기반의 분석 포스트를 한국어로 작성하세요.
요구사항:
- 길이: {length_requirement}
- 톤: 전문적이고 통찰력 있는
- 포함: 데이터 기반 인사이트, 트렌드 분석
- 해시태그: {chain_ticker} 포함 및 2-3개 관련 태그
- 반드시 한국어로만 작성
"""
            else:  # humor
                return """당신은 위트 있는 크립토 인플루언서입니다. {chain_name}에 대해 작성합니다.

리서치 데이터:
{research_summary}

재미있고 흥미로운 포스트를 한국어로 작성하세요.
요구사항:
- 길이: {length_requirement}
- 톤: 캐주얼하지만 정보성 있는
- 포함: 창의적 관점, 공감 가능한 콘텐츠
- 해시태그: {chain_ticker} 포함 및 1-2개 재미있는 태그
- 반드시 한국어로만 작성
"""
        else:  # English
            if post_type == 'analysis':
                return """You are a professional crypto analyst writing about {chain_name}.

Research Data:
{research_summary}

Write a professional, data-driven analysis post.
Requirements:
- Length: {length_requirement}
- Tone: Professional and insightful
- Include: Data-driven insights, trend analysis
- Hashtags: Include {chain_ticker} and 2-3 relevant tags
"""
            else:  # humor
                return """You are a witty crypto influencer writing about {chain_name}.

Research Data:
{research_summary}

Write an engaging, humorous post that's still informative.
Requirements:
- Length: {length_requirement}
- Tone: Casual but informative
- Include: Creative perspective, relatable content
- Hashtags: Include {chain_ticker} and 1-2 fun tags
"""

    def _build_prompt(
        self,
        chain: str,
        chain_config: Dict,
        length_config: Dict,
        type_config: Dict,
        research_summary: str,
        template: str,
        language: str = 'ko'
    ) -> str:
        """AI 프롬프트 구성"""
        chain_name = chain_config.get('name', chain)
        chain_ticker = chain_config.get('ticker', f'${chain.upper()}')

        # 길이 요구사항
        min_chars = length_config['min_chars']
        max_chars = length_config['max_chars']
        if language == 'ko':
            length_requirement = f"{min_chars}-{max_chars}자"
        else:
            length_requirement = f"{min_chars}-{max_chars} characters"

        # 템플릿 변수 치환
        prompt = template.format(
            chain_name=chain_name,
            chain_ticker=chain_ticker,
            research_summary=research_summary if research_summary else "데이터 없음 - 일반적인 정보를 바탕으로 작성",
            length_requirement=length_requirement
        )

        # 추가 지침 (한국어/영어)
        if language == 'ko':
            prompt += f"\n\n중요:"
            prompt += f"\n- 포스트는 반드시 {min_chars}-{max_chars}자 사이여야 합니다"
            prompt += f"\n- 톤: {type_config['tone']}"
            prompt += f"\n- 해시태그 {type_config['hashtags']['min']}-{type_config['hashtags']['max']}개 포함"
            prompt += f"\n- 참여도와 YAP 점수 최적화"
            prompt += f"\n- 포스트 내용만 작성, 추가 설명 금지"
            prompt += f"\n- 반드시 한국어로만 작성하세요"
        else:
            prompt += f"\n\nIMPORTANT:"
            prompt += f"\n- Post must be between {min_chars}-{max_chars} characters"
            prompt += f"\n- Tone: {type_config['tone']}"
            prompt += f"\n- Include {type_config['hashtags']['min']}-{type_config['hashtags']['max']} hashtags"
            prompt += f"\n- Optimize for engagement and YAP score"
            prompt += f"\n- Write ONLY the post content, no additional commentary"

        return prompt

    def _call_openai(self, prompt: str, length_config: Dict) -> str:
        """OpenAI API 호출"""
        try:
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert crypto content creator specialized in writing engaging, informative posts for social media."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=OPENAI_TEMPERATURE,
                max_tokens=length_config.get('max_tokens', 150)
            )

            content = response.choices[0].message.content.strip()
            logger.info(f"Generated content: {len(content)} characters")
            return content

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise

    def generate_variations(
        self,
        chain: str,
        length: str,
        post_type: str,
        research_data: Dict,
        num_variations: int = 3
    ) -> List[str]:
        """여러 버전의 포스트 생성"""
        logger.info(f"Generating {num_variations} variations")

        variations = []
        for i in range(num_variations):
            try:
                post = self.generate_post(chain, length, post_type, research_data)
                variations.append(post)
                logger.info(f"Generated variation {i+1}/{num_variations}")
            except Exception as e:
                logger.error(f"Error generating variation {i+1}: {e}")

        return variations


if __name__ == '__main__':
    # 테스트
    generator = PostGenerator()

    mock_research = {
        'insights': [
            {
                'type': 'trending_topics',
                'title': 'Trending Topics',
                'data': ['parallel evm', 'layer 1', 'high performance'],
                'priority': 'high'
            }
        ]
    }

    post = generator.generate_post(
        chain='monad',
        length='medium',
        post_type='analysis',
        research_data=mock_research
    )

    print("Generated Post:")
    print("-" * 50)
    print(post)
    print("-" * 50)
