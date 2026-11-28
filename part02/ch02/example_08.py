import os
import requests
import hashlib
import json
from functools import lru_cache
from langchain_core.tools import tool


# 메모리 캐시
@lru_cache(maxsize=100)
def cached_fetch(url: str) -> str:
    """캐시된 URL 요청"""
    response = requests.get(url, timeout=10)
    return response.text[:500]


@tool
def fetch_with_cache(url: str) -> str:
    """캐시를 사용하는 URL 요청"""
    try:
        return cached_fetch(url)
    except Exception as e:
        return f"오류: {e}"


# 파일 캐시
class FileCache:
    def __init__(self, cache_dir: str = ".cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)

    def _get_key(self, data: str) -> str:
        return hashlib.md5(data.encode()).hexdigest()

    def get(self, key: str):
        path = os.path.join(self.cache_dir, key)
        if os.path.exists(path):
            with open(path, "r") as f:
                return f.read()
        return None

    def set(self, key: str, value: str):
        path = os.path.join(self.cache_dir, key)
        with open(path, "w") as f:
            f.write(value)


cache = FileCache()


@tool
def fetch_with_file_cache(url: str) -> str:
    """파일 캐시를 사용하는 URL 요청"""
    key = hashlib.md5(url.encode()).hexdigest()

    # 캐시 확인
    cached = cache.get(key)
    if cached:
        return f"[캐시] {cached}"

    # 새로 요청
    try:
        response = requests.get(url, timeout=10)
        result = response.text[:500]
        cache.set(key, result)
        return result
    except Exception as e:
        return f"오류: {e}"
