from langchain.callbacks.base import BaseCallbackHandler
from langchain_core.outputs import LLMResult
from typing import Any, Dict, List
import time


class LLMMetricsCallback(BaseCallbackHandler):
    """LLM 메트릭 수집 콜백"""

    def __init__(self, logger: StructuredLogger):
        self.logger = logger
        self.start_time: Optional[float] = None
        self.prompt_tokens = 0
        self.completion_tokens = 0

    def on_llm_start(
        self,
        serialized: Dict[str, Any],
        prompts: List[str],
        **kwargs
    ):
        """LLM 시작"""
        self.start_time = time.time()

        self.logger.info(
            "LLM 호출 시작",
            metadata={
                "model": serialized.get("name", "unknown"),
                "prompt_count": len(prompts),
                "prompt_length": sum(len(p) for p in prompts)
            }
        )

    def on_llm_end(self, response: LLMResult, **kwargs):
        """LLM 종료"""
        duration = time.time() - self.start_time if self.start_time else 0

        # 토큰 사용량 추출
        if response.llm_output:
            token_usage = response.llm_output.get("token_usage", {})
            self.prompt_tokens = token_usage.get("prompt_tokens", 0)
            self.completion_tokens = token_usage.get("completion_tokens", 0)

        self.logger.info(
            "LLM 호출 완료",
            metadata={
                "duration_ms": int(duration * 1000),
                "prompt_tokens": self.prompt_tokens,
                "completion_tokens": self.completion_tokens,
                "total_tokens": self.prompt_tokens + self.completion_tokens
            }
        )

    def on_llm_error(self, error: Exception, **kwargs):
        """LLM 에러"""
        duration = time.time() - self.start_time if self.start_time else 0

        self.logger.error(
            "LLM 호출 실패",
            error=error,
            metadata={"duration_ms": int(duration * 1000)}
        )


class ToolMetricsCallback(BaseCallbackHandler):
    """도구 메트릭 수집 콜백"""

    def __init__(self, logger: StructuredLogger):
        self.logger = logger
        self.tool_start_times: Dict[str, float] = {}

    def on_tool_start(
        self,
        serialized: Dict[str, Any],
        input_str: str,
        **kwargs
    ):
        """도구 시작"""
        tool_name = serialized.get("name", "unknown")
        self.tool_start_times[tool_name] = time.time()

        self.logger.info(
            f"도구 실행 시작: {tool_name}",
            metadata={
                "tool": tool_name,
                "input_length": len(input_str)
            }
        )

    def on_tool_end(self, output: str, **kwargs):
        """도구 종료"""
        # 마지막 도구의 실행 시간 계산
        tool_name = list(self.tool_start_times.keys())[-1] if self.tool_start_times else "unknown"
        start_time = self.tool_start_times.pop(tool_name, time.time())
        duration = time.time() - start_time

        self.logger.info(
            f"도구 실행 완료: {tool_name}",
            metadata={
                "tool": tool_name,
                "duration_ms": int(duration * 1000),
                "output_length": len(output)
            }
        )

    def on_tool_error(self, error: Exception, **kwargs):
        """도구 에러"""
        self.logger.error("도구 실행 실패", error=error)


# 콜백 사용 예시
# from langchain_openai import ChatOpenAI
#
# logger = StructuredLogger("agent")
# llm = ChatOpenAI(
#     model="gpt-4o-mini",
#     callbacks=[LLMMetricsCallback(logger), ToolMetricsCallback(logger)]
# )
