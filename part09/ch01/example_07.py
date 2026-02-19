from functools import wraps
import time


def exponential_backoff(max_retries=3, base_delay=1.0):
    """재시도 데코레이터"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries:
                        raise
                    delay = base_delay * (2 ** attempt)
                    time.sleep(delay)
        return wrapper
    return decorator


@exponential_backoff(max_retries=3)
def call_llm(prompt: str) -> str:
    # LLM 호출
    return "응답"
