"""API Rate Limiter"""
import time
from collections import deque
from typing import Optional

from src.utils.logger import get_logger

logger = get_logger(__name__)


class RateLimiter:
    """API 호출 속도 제한기"""

    def __init__(self, max_requests: int, time_window: int):
        """
        Args:
            max_requests: 시간 윈도우 내 최대 요청 수
            time_window: 시간 윈도우 (초)
        """
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = deque()
        logger.info(f"RateLimiter initialized: {max_requests} requests per {time_window}s")

    def wait_if_needed(self) -> Optional[float]:
        """필요 시 대기"""
        current_time = time.time()

        # 시간 윈도우 밖의 요청 제거
        while self.requests and self.requests[0] < current_time - self.time_window:
            self.requests.popleft()

        # 제한 도달 시 대기
        if len(self.requests) >= self.max_requests:
            sleep_time = self.requests[0] + self.time_window - current_time
            if sleep_time > 0:
                logger.info(f"Rate limit reached, sleeping for {sleep_time:.2f}s")
                time.sleep(sleep_time)
                return sleep_time

        # 현재 요청 기록
        self.requests.append(time.time())
        return None

    def reset(self):
        """제한기 리셋"""
        self.requests.clear()
        logger.info("RateLimiter reset")

    def get_remaining_requests(self) -> int:
        """남은 요청 수 반환"""
        current_time = time.time()

        # 시간 윈도우 밖의 요청 제거
        while self.requests and self.requests[0] < current_time - self.time_window:
            self.requests.popleft()

        return max(0, self.max_requests - len(self.requests))


class AdaptiveRateLimiter(RateLimiter):
    """적응형 Rate Limiter - 429 에러 시 자동으로 속도 조절"""

    def __init__(self, max_requests: int, time_window: int):
        super().__init__(max_requests, time_window)
        self.backoff_factor = 1.0
        self.min_backoff = 1.0
        self.max_backoff = 10.0

    def on_rate_limit_error(self):
        """Rate limit 에러 발생 시 호출"""
        self.backoff_factor = min(self.backoff_factor * 2, self.max_backoff)
        logger.warning(f"Rate limit error - increasing backoff to {self.backoff_factor}x")

    def on_success(self):
        """성공적인 요청 후 호출"""
        if self.backoff_factor > self.min_backoff:
            self.backoff_factor = max(self.backoff_factor * 0.9, self.min_backoff)

    def wait_if_needed(self) -> Optional[float]:
        """백오프 적용된 대기"""
        base_wait = super().wait_if_needed()

        if self.backoff_factor > 1.0:
            additional_wait = (self.backoff_factor - 1.0)
            logger.debug(f"Applying backoff: additional {additional_wait:.2f}s")
            time.sleep(additional_wait)
            return (base_wait or 0) + additional_wait

        return base_wait


if __name__ == '__main__':
    # 테스트
    limiter = RateLimiter(max_requests=5, time_window=10)

    print("Testing rate limiter...")
    for i in range(7):
        print(f"Request {i+1}, remaining: {limiter.get_remaining_requests()}")
        limiter.wait_if_needed()
        time.sleep(0.5)

    print("All requests completed")
