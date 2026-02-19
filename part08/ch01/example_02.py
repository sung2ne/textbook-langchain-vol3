import time
import random
from functools import wraps
from typing import Callable, Type, Tuple


def exponential_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    retryable_errors: Tuple[Type[Exception], ...] = (Exception,)
):
    """지수 백오프 재시도 데코레이터"""

    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)

                except retryable_errors as e:
                    last_exception = e

                    if attempt == max_retries:
                        raise

                    # 지연 시간 계산
                    delay = min(
                        base_delay * (exponential_base ** attempt),
                        max_delay
                    )

                    # 지터 추가 (경쟁 상황 방지)
                    if jitter:
                        delay = delay * (0.5 + random.random())

                    print(f"재시도 {attempt + 1}/{max_retries}: "
                          f"{delay:.2f}초 후 재시도...")

                    time.sleep(delay)

            raise last_exception

        return wrapper
    return decorator


# 사용 예시
@exponential_backoff(
    max_retries=3,
    base_delay=1.0,
    retryable_errors=(RateLimitError, ModelOverloadError)
)
def call_llm(prompt: str) -> str:
    # LLM 호출 로직
    import random
    if random.random() < 0.3:  # 30% 확률로 실패
        raise RateLimitError(retry_after=5)
    return "응답"


# 비동기 버전
import asyncio


def async_exponential_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    retryable_errors: Tuple[Type[Exception], ...] = (Exception,)
):
    """비동기 지수 백오프 데코레이터"""

    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)

                except retryable_errors as e:
                    last_exception = e

                    if attempt == max_retries:
                        raise

                    delay = min(
                        base_delay * (2 ** attempt),
                        max_delay
                    ) * (0.5 + random.random())

                    await asyncio.sleep(delay)

            raise last_exception

        return wrapper
    return decorator
