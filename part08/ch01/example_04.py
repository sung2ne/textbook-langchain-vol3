import os
from typing import Callable, List, Any


class FallbackChain:
    """폴백 체인"""

    def __init__(self, handlers: List[Callable]):
        self.handlers = handlers

    def execute(self, *args, **kwargs) -> Any:
        """핸들러 체인 실행"""

        last_exception = None

        for i, handler in enumerate(self.handlers):
            try:
                result = handler(*args, **kwargs)
                if i > 0:
                    print(f"폴백 {i}번 핸들러로 처리됨")
                return result
            except Exception as e:
                last_exception = e
                print(f"핸들러 {i} 실패: {e}")
                continue

        # 모든 핸들러 실패
        raise AgentError(
            category=ErrorCategory.INTERNAL,
            severity=ErrorSeverity.HIGH,
            message="모든 폴백 핸들러가 실패했습니다",
            original_error=last_exception
        )


# 폴백 핸들러 예시
def primary_llm_handler(prompt: str) -> str:
    """주 LLM 핸들러 (OpenAI)"""
    from langchain_openai import ChatOpenAI
    llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-6-luna"))
    return llm.invoke(prompt).content


def secondary_llm_handler(prompt: str) -> str:
    """보조 LLM 핸들러 (로컬 Ollama)"""
    from langchain_ollama import ChatOllama
    llm = ChatOllama(model="llama3.2")
    return llm.invoke(prompt).content


def cached_response_handler(prompt: str) -> str:
    """캐시된 응답 핸들러"""
    # 캐시에서 유사한 응답 검색
    cache = {}  # 실제로는 Redis 등 사용
    if prompt in cache:
        return cache[prompt]
    raise ValueError("캐시에 없음")


def default_response_handler(prompt: str) -> str:
    """기본 응답 핸들러"""
    return "죄송합니다. 현재 서비스를 이용할 수 없습니다. 잠시 후 다시 시도해주세요."


# 폴백 체인 사용
fallback = FallbackChain([
    primary_llm_handler,
    secondary_llm_handler,
    cached_response_handler,
    default_response_handler
])

# response = fallback.execute("안녕하세요")
