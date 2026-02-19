from typing import List, Tuple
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
# def get_embedding(text: str) -> np.ndarray:
#     from langchain_openai import OpenAIEmbeddings
#     embeddings = OpenAIEmbeddings()
#     return np.array(embeddings.embed_query(text))
#
# semantic_cache = SemanticCache(
#     backend=InMemoryCache(),
#     embedding_func=get_embedding,
#     similarity_threshold=0.92
# )
