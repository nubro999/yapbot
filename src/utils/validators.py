"""입력 검증 유틸리티"""
from typing import Dict, List, Tuple

from config.chains import SUPPORTED_CHAINS, LENGTH_CONFIGS, TYPE_CONFIGS
from src.utils.logger import get_logger

logger = get_logger(__name__)


class InputValidator:
    """사용자 입력 검증"""

    @staticmethod
    def validate_chain(chain: str) -> Tuple[bool, str]:
        """체인 이름 검증"""
        chain = chain.lower().strip()

        if not chain:
            return False, "Chain name cannot be empty"

        if chain not in SUPPORTED_CHAINS:
            available = ', '.join(SUPPORTED_CHAINS.keys())
            return False, f"Invalid chain. Available: {available}"

        return True, chain

    @staticmethod
    def validate_length(length: str) -> Tuple[bool, str]:
        """길이 설정 검증"""
        length = length.lower().strip()

        if not length:
            return False, "Length cannot be empty"

        if length not in LENGTH_CONFIGS:
            available = ', '.join(LENGTH_CONFIGS.keys())
            return False, f"Invalid length. Available: {available}"

        return True, length

    @staticmethod
    def validate_content_type(content_type: str) -> Tuple[bool, str]:
        """콘텐츠 타입 검증"""
        content_type = content_type.lower().strip()

        if not content_type:
            return False, "Content type cannot be empty"

        if content_type not in TYPE_CONFIGS:
            available = ', '.join(TYPE_CONFIGS.keys())
            return False, f"Invalid type. Available: {available}"

        return True, content_type

    @staticmethod
    def validate_all(chain: str, length: str, content_type: str) -> Tuple[bool, Dict]:
        """모든 입력 검증"""
        errors = []

        # 체인 검증
        chain_valid, chain_result = InputValidator.validate_chain(chain)
        if not chain_valid:
            errors.append(chain_result)
        else:
            chain = chain_result

        # 길이 검증
        length_valid, length_result = InputValidator.validate_length(length)
        if not length_valid:
            errors.append(length_result)
        else:
            length = length_result

        # 타입 검증
        type_valid, type_result = InputValidator.validate_content_type(content_type)
        if not type_valid:
            errors.append(type_result)
        else:
            content_type = type_result

        if errors:
            return False, {'errors': errors}

        return True, {
            'chain': chain,
            'length': length,
            'content_type': content_type
        }


class ContentValidator:
    """생성된 콘텐츠 검증"""

    @staticmethod
    def validate_post_length(content: str, length_type: str) -> Tuple[bool, str]:
        """포스트 길이 검증"""
        length_config = LENGTH_CONFIGS.get(length_type, LENGTH_CONFIGS['medium'])
        min_chars = length_config['min_chars']
        max_chars = length_config['max_chars']

        content_length = len(content)

        if content_length < min_chars:
            return False, f"Content too short: {content_length} chars (min: {min_chars})"

        if content_length > max_chars:
            logger.warning(f"Content too long: {content_length} chars (max: {max_chars})")
            # 길이 초과는 경고만 (자동 트림 가능)
            return True, f"Content length OK but exceeded: {content_length}/{max_chars}"

        return True, f"Content length OK: {content_length} chars"

    @staticmethod
    def validate_hashtags(content: str, min_tags: int = 1, max_tags: int = 5) -> Tuple[bool, str]:
        """해시태그 검증"""
        import re
        hashtags = re.findall(r'#\w+', content)
        num_tags = len(hashtags)

        if num_tags < min_tags:
            return False, f"Not enough hashtags: {num_tags} (min: {min_tags})"

        if num_tags > max_tags:
            logger.warning(f"Too many hashtags: {num_tags} (max: {max_tags})")
            return True, f"Hashtag count OK but high: {num_tags}"

        return True, f"Hashtag count OK: {num_tags}"

    @staticmethod
    def validate_content_quality(content: str) -> Tuple[bool, List[str]]:
        """콘텐츠 품질 검증"""
        issues = []

        # 빈 콘텐츠 체크
        if not content or not content.strip():
            return False, ["Content is empty"]

        # 과도한 대문자 체크
        if len([c for c in content if c.isupper()]) / len(content) > 0.5:
            issues.append("Too many uppercase letters")

        # 과도한 느낌표 체크
        if content.count('!') > 3:
            issues.append("Too many exclamation marks")

        # URL 체크 (스팸 방지)
        import re
        urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', content)
        if len(urls) > 2:
            issues.append("Too many URLs")

        # 반복 문자 체크
        if re.search(r'(.)\1{4,}', content):
            issues.append("Repeated characters detected")

        if issues:
            logger.warning(f"Content quality issues: {', '.join(issues)}")

        return len(issues) == 0, issues


if __name__ == '__main__':
    # 테스트
    validator = InputValidator()

    # 입력 검증 테스트
    print("=== Input Validation Test ===")
    valid, result = validator.validate_all('monad', 'medium', 'analysis')
    print(f"Valid: {valid}")
    print(f"Result: {result}")

    print("\n=== Invalid Input Test ===")
    valid, result = validator.validate_all('invalid_chain', 'tiny', 'joke')
    print(f"Valid: {valid}")
    print(f"Errors: {result}")

    # 콘텐츠 검증 테스트
    print("\n=== Content Validation Test ===")
    content_validator = ContentValidator()

    sample_post = "Monad's parallel EVM shows 10x performance gains. Revolutionary architecture! #MONAD #Layer1 #Crypto"

    length_valid, length_msg = content_validator.validate_post_length(sample_post, 'short')
    print(f"Length: {length_msg}")

    tags_valid, tags_msg = content_validator.validate_hashtags(sample_post)
    print(f"Hashtags: {tags_msg}")

    quality_valid, quality_issues = content_validator.validate_content_quality(sample_post)
    print(f"Quality: {'OK' if quality_valid else 'Issues found'}")
    if quality_issues:
        print(f"Issues: {quality_issues}")
