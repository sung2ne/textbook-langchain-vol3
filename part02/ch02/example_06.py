import requests
import time
from langchain_core.tools import tool


def retry_request(func, max_retries=3, delay=1):
    """재시도 데코레이터"""
    def wrapper(*args, **kwargs):
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except requests.RequestException as e:
                if attempt == max_retries - 1:
                    raise e
                time.sleep(delay * (attempt + 1))
    return wrapper


@tool
def reliable_fetch(url: str) -> str:
    """신뢰성 있는 URL 요청 (자동 재시도)"""

    @retry_request
    def _fetch():
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text[:500]

    try:
        return _fetch()
    except Exception as e:
        return f"요청 실패 (3회 시도 후): {e}"
