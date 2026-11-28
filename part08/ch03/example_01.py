from functools import lru_cache
from typing import Optional, Any, Dict
import hashlib
import json
import time
from abc import ABC, abstractmethod


class CacheBackend(ABC):
    """캐시 백엔드 추상 클래스"""

    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        pass

    @abstractmethod
    def set(self, key: str, value: Any, ttl: int = None):
        pass

    @abstractmethod
    def delete(self, key: str):
        pass


class InMemoryCache(CacheBackend):
    """인메모리 캐시"""

    def __init__(self):
        self.cache: Dict[str, Dict] = {}

    def get(self, key: str) -> Optional[Any]:
        if key not in self.cache:
            return None

        entry = self.cache[key]

        # TTL 확인
        if entry["expires_at"] and time.time() > entry["expires_at"]:
            del self.cache[key]
            return None

        return entry["value"]

    def set(self, key: str, value: Any, ttl: int = None):
        expires_at = time.time() + ttl if ttl else None
        self.cache[key] = {
            "value": value,
            "expires_at": expires_at,
            "created_at": time.time()
        }

    def delete(self, key: str):
        if key in self.cache:
            del self.cache[key]


class RedisCache(CacheBackend):
    """Redis 캐시"""

    def __init__(self, host: str = "localhost", port: int = 6379):
        import redis
        self.client = redis.Redis(host=host, port=port, decode_responses=True)

    def get(self, key: str) -> Optional[Any]:
        value = self.client.get(key)
        if value:
            return json.loads(value)
        return None

    def set(self, key: str, value: Any, ttl: int = None):
        serialized = json.dumps(value, ensure_ascii=False)
        if ttl:
            self.client.setex(key, ttl, serialized)
        else:
            self.client.set(key, serialized)

    def delete(self, key: str):
        self.client.delete(key)


class LLMCache:
    """LLM 응답 캐시"""

    def __init__(self, backend: CacheBackend, default_ttl: int = 3600):
        self.backend = backend
        self.default_ttl = default_ttl

    def _make_key(self, model: str, prompt: str, params: Dict = None) -> str:
        """캐시 키 생성"""
        key_data = {
            "model": model,
            "prompt": prompt,
            "params": params or {}
        }
        key_str = json.dumps(key_data, sort_keys=True)
        return f"llm:{hashlib.sha256(key_str.encode()).hexdigest()}"

    def get_or_call(
        self,
        model: str,
        prompt: str,
        llm_func: callable,
        params: Dict = None,
        ttl: int = None
    ) -> str:
        """캐시 조회 또는 LLM 호출"""

        key = self._make_key(model, prompt, params)

        # 캐시 확인
        cached = self.backend.get(key)
        if cached:
            return cached

        # LLM 호출
        result = llm_func(prompt)

        # 캐시 저장
        self.backend.set(key, result, ttl or self.default_ttl)

        return result


# 사용 예시
cache_backend = InMemoryCache()
llm_cache = LLMCache(cache_backend, default_ttl=3600)


def call_llm(prompt: str) -> str:
    # 실제 LLM 호출
    time.sleep(1)  # 시뮬레이션
    return f"응답: {prompt[:50]}"


# 캐시된 호출
# result1 = llm_cache.get_or_call("llama3.2", "안녕하세요", call_llm)
# result2 = llm_cache.get_or_call("llama3.2", "안녕하세요", call_llm)  # 캐시 히트


import hashlib
from typing import List, Tuple, Optional
import numpy as np


class SemanticCache:
    """의미 기반 캐시"""

    def __init__(
        self,
        backend: CacheBackend,
        embedding_func: callable,
        similarity_threshold: float = 0.95
    ):
        self.backend = backend
        self.embedding_func = embedding_func
        self.similarity_threshold = similarity_threshold
        self.embeddings: List[Tuple[str, np.ndarray, str]] = []  # (key, embedding, response)

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """코사인 유사도 계산"""
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    def find_similar(self, query: str) -> Optional[str]:
        """유사한 캐시 검색"""

        if not self.embeddings:
            return None

        query_embedding = self.embedding_func(query)

        best_similarity = 0
        best_response = None

        for key, embedding, response in self.embeddings:
            similarity = self._cosine_similarity(query_embedding, embedding)

            if similarity > best_similarity:
                best_similarity = similarity
                best_response = response

        if best_similarity >= self.similarity_threshold:
            return best_response

        return None

    def add(self, query: str, response: str):
        """캐시에 추가"""
        embedding = self.embedding_func(query)
        key = hashlib.sha256(query.encode()).hexdigest()
        self.embeddings.append((key, embedding, response))

    def get_or_call(self, query: str, llm_func: callable) -> str:
        """시맨틱 캐시 조회 또는 호출"""

        # 유사한 캐시 검색
        cached = self.find_similar(query)
        if cached:
            return cached

        # LLM 호출
        result = llm_func(query)

        # 캐시 추가
        self.add(query, result)

        return result


# 사용 예시 (임베딩 함수 필요)
# from langchain_ollama import OllamaEmbeddings
# embeddings = OllamaEmbeddings(model="nomic-embed-text")
#
# def get_embedding(text: str) -> np.ndarray:
#     return np.array(embeddings.embed_query(text))
#
# semantic_cache = SemanticCache(
#     backend=InMemoryCache(),
#     embedding_func=get_embedding,
#     similarity_threshold=0.92
# )
