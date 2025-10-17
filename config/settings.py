"""API 키 및 환경 설정"""
import os
from pathlib import Path
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 프로젝트 루트 경로
PROJECT_ROOT = Path(__file__).parent.parent

# API Keys
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
X_API_KEY = os.getenv('X_API_KEY')  # X API v2 Bearer Token
X_API_SECRET = os.getenv('X_API_SECRET')
X_ACCESS_TOKEN = os.getenv('X_ACCESS_TOKEN')
X_ACCESS_TOKEN_SECRET = os.getenv('X_ACCESS_TOKEN_SECRET')

# Reddit API (PRAW)
REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID')
REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET')
REDDIT_USER_AGENT = os.getenv('REDDIT_USER_AGENT', 'KaitoYAPBot/1.0')

# OpenAI Settings
OPENAI_MODEL = 'gpt-4o'  # 최신 모델 (2024년 기준)
OPENAI_TEMPERATURE = 0.7
OPENAI_MAX_TOKENS = 500

# Rate Limiting
X_RATE_LIMIT = {
    'requests_per_15min': 180,  # X API v2 standard limit
    'delay_between_requests': 1  # seconds
}

REDDIT_RATE_LIMIT = {
    'requests_per_minute': 60,
    'delay_between_requests': 1
}

OPENAI_RATE_LIMIT = {
    'requests_per_minute': 500,  # GPT-4o tier dependent
    'delay_between_requests': 0.2
}

# 데이터 저장 경로
DATA_DIR = PROJECT_ROOT / 'data'
CACHE_DIR = DATA_DIR / 'cache'
LOGS_DIR = PROJECT_ROOT / 'logs'

# 캐시 설정
CACHE_EXPIRY_HOURS = 6  # Reddit/X 데이터 캐시 유효시간
ENABLE_CACHE = True

# 로깅 설정
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Kaito 스크래핑 설정
KAITO_BASE_URL = 'https://kaito.ai'
KAITO_LEADERBOARD_URL = f'{KAITO_BASE_URL}/yap/leaderboard'
SCRAPING_TIMEOUT = 10  # seconds
USE_SELENIUM = False  # True면 Selenium, False면 requests/BeautifulSoup

# 데이터 수집 설정
MAX_REDDIT_POSTS = 50
MAX_X_POSTS_PER_ACCOUNT = 5
REDDIT_TIME_FILTER = 'week'  # hour, day, week, month, year, all

# 검증
def validate_settings():
    """필수 환경 변수 검증"""
    required_vars = {
        'OPENAI_API_KEY': OPENAI_API_KEY,
        'X_API_KEY': X_API_KEY,
    }

    missing = [k for k, v in required_vars.items() if not v]

    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

    # 디렉토리 생성
    for directory in [DATA_DIR, CACHE_DIR, LOGS_DIR]:
        directory.mkdir(parents=True, exist_ok=True)

if __name__ == '__main__':
    validate_settings()
    print("✅ All settings validated successfully")
