#!/usr/bin/env python3
"""
Kaito YAP Post Generator Bot
메인 실행 파일
"""
import sys
import argparse
from pathlib import Path

# 프로젝트 루트를 Python 패스에 추가
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import validate_settings
from config.chains import SUPPORTED_CHAINS, LENGTH_CONFIGS, TYPE_CONFIGS
from src.research.chain_researcher import ChainResearcher
from src.generators.post_generator import PostGenerator
from src.utils.logger import get_logger
from src.utils.validators import InputValidator, ContentValidator

logger = get_logger(__name__)


def print_banner():
    """배너 출력"""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║           🤖 Kaito YAP Post Generator Bot 🤖             ║
║                                                           ║
║     AI-powered crypto content creation for YAP rewards   ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
    print(banner)


def interactive_mode():
    """대화형 모드"""
    print_banner()

    print("\n📋 Available chains:")
    for chain_name, config in SUPPORTED_CHAINS.items():
        print(f"  - {chain_name}: {config['name']} ({config['ticker']})")

    print("\n📏 Available lengths:")
    for length, config in LENGTH_CONFIGS.items():
        print(f"  - {length}: {config['min_chars']}-{config['max_chars']} characters ({config['style']})")

    print("\n🎨 Available types:")
    for post_type, config in TYPE_CONFIGS.items():
        print(f"  - {post_type}: {config['tone']} tone")

    print("\n" + "="*60 + "\n")

    # 사용자 입력
    target_chain = input("체인 선택 (monad/allora/sonic/mira/theo): ").strip().lower()
    content_length = input("길이 선택 (short/medium/long): ").strip().lower()
    content_type = input("타입 선택 (analysis/humor): ").strip().lower()

    # 입력 검증
    validator = InputValidator()
    valid, result = validator.validate_all(target_chain, content_length, content_type)

    if not valid:
        print("\n❌ 입력 오류:")
        for error in result['errors']:
            print(f"  - {error}")
        return

    # 검증된 값 사용
    target_chain = result['chain']
    content_length = result['length']
    content_type = result['content_type']

    print("\n" + "="*60)
    print(f"🎯 Chain: {SUPPORTED_CHAINS[target_chain]['name']}")
    print(f"📏 Length: {content_length}")
    print(f"🎨 Type: {content_type}")
    print("="*60 + "\n")

    # 포스트 생성
    generate_post(target_chain, content_length, content_type)


def generate_post(target_chain: str, content_length: str, content_type: str):
    """포스트 생성 메인 함수"""
    try:
        print(f"🔍 {SUPPORTED_CHAINS[target_chain]['name']} 리서치 시작...\n")

        # 1. 자동 리서치
        researcher = ChainResearcher()
        research_data = researcher.research_chain(target_chain)

        # 리서치 결과 요약
        summary = research_data.get('summary', {})
        print(f"📊 리서치 완료!")
        print(f"  - X 포스트: {summary.get('total_x_posts', 0)}개")
        print(f"  - Reddit 포스트: {summary.get('total_reddit_posts', 0)}개")
        print(f"  - 인사이트: {summary.get('total_insights', 0)}개")
        print(f"  - Kaito YAP 점수: {summary.get('kaito_score', 0)}")

        if summary.get('trending_topics'):
            print(f"  - 트렌딩 토픽: {', '.join(summary['trending_topics'][:3])}")

        print()

        # 2. 포스트 생성 (한국어)
        print("✍️  AI 포스트 생성 중...\n")
        generator = PostGenerator()
        post_content = generator.generate_post(
            chain=target_chain,
            length=content_length,
            post_type=content_type,
            research_data=research_data,
            language='ko'  # 한국어로 생성
        )

        # 3. 콘텐츠 검증
        content_validator = ContentValidator()
        length_valid, length_msg = content_validator.validate_post_length(post_content, content_length)
        tags_valid, tags_msg = content_validator.validate_hashtags(post_content)
        quality_valid, quality_issues = content_validator.validate_content_quality(post_content)

        # 4. 결과 출력
        print("="*60)
        print("✅ 포스트 생성 완료")
        print("="*60)
        print()
        print("📝 생성된 포스트:")
        print("-"*60)
        print(post_content)
        print("-"*60)
        print()

        # 검증 결과
        print("📊 품질 검증:")
        print(f"  - {length_msg}")
        print(f"  - {tags_msg}")
        if not quality_valid:
            print(f"  ⚠️  품질 이슈: {', '.join(quality_issues)}")
        else:
            print(f"  ✓ 품질 검증 통과")

        # YAP 점수 추정
        from src.generators.yap_optimizer import YAPOptimizer
        optimizer = YAPOptimizer()
        score_data = optimizer.score_content(post_content, target_chain)

        print()
        print("🎯 YAP 최적화 점수:")
        print(f"  - 예상 점수: {score_data['estimated_score']}/100")
        print(f"  - 길이: {score_data['length']} characters")
        print(f"  - 해시태그: {score_data['hashtags']}개")
        print(f"  - 티커 포함: {'✓' if score_data['has_ticker'] else '✗'}")

        if score_data['factors']:
            print(f"  - 긍정 요소: {', '.join(score_data['factors'])}")

        # 개선 제안
        suggestions = optimizer.suggest_improvements(post_content, target_chain)
        if suggestions:
            print()
            print("💡 개선 제안:")
            for suggestion in suggestions:
                print(f"  - {suggestion}")

        print()
        print("="*60)
        print("✨ 완료! 포스트를 복사해서 사용하세요.")
        print("="*60)

        return post_content

    except Exception as e:
        logger.error(f"포스트 생성 중 오류 발생: {e}", exc_info=True)
        print(f"\n❌ 오류 발생: {e}")
        print("자세한 내용은 로그를 확인하세요.")
        return None


def cli_mode(args):
    """CLI 모드"""
    # 환경 변수 검증
    try:
        validate_settings()
    except ValueError as e:
        print(f"❌ 설정 오류: {e}")
        print("\n.env 파일을 확인하고 필요한 API 키를 설정하세요.")
        sys.exit(1)

    # 입력 검증
    validator = InputValidator()
    valid, result = validator.validate_all(args.chain, args.length, args.type)

    if not valid:
        print("❌ 입력 오류:")
        for error in result['errors']:
            print(f"  - {error}")
        sys.exit(1)

    # 포스트 생성
    generate_post(result['chain'], result['length'], result['content_type'])


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description='Kaito YAP Post Generator Bot',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # 대화형 모드
  python main.py

  # CLI 모드
  python main.py --chain monad --length medium --type analysis
  python main.py -c allora -l short -t humor

Available Options:
  Chains: monad, allora, sonic, mira, theo
  Lengths: short, medium, long
  Types: analysis, humor
        """
    )

    parser.add_argument(
        '-c', '--chain',
        type=str,
        help='Target chain (monad/allora/sonic/mira/theo)'
    )

    parser.add_argument(
        '-l', '--length',
        type=str,
        help='Content length (short/medium/long)'
    )

    parser.add_argument(
        '-t', '--type',
        type=str,
        help='Content type (analysis/humor)'
    )

    parser.add_argument(
        '--validate',
        action='store_true',
        help='Validate settings and exit'
    )

    args = parser.parse_args()

    # 설정 검증만
    if args.validate:
        try:
            validate_settings()
            print("✅ All settings are valid")
            sys.exit(0)
        except ValueError as e:
            print(f"❌ Settings validation failed: {e}")
            sys.exit(1)

    # CLI 모드 또는 대화형 모드
    if args.chain and args.length and args.type:
        cli_mode(args)
    else:
        # 환경 변수 검증
        try:
            validate_settings()
        except ValueError as e:
            print(f"❌ 설정 오류: {e}")
            print("\n.env 파일을 확인하고 필요한 API 키를 설정하세요.")
            sys.exit(1)

        interactive_mode()


if __name__ == '__main__':
    main()
