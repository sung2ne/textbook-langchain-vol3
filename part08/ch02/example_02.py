from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult
from typing import Any, Dict, List, Optional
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

        # 토큰 사용량 추출 (응답 메시지의 표준 필드 usage_metadata)
        usage = {}
        if response.generations and response.generations[0]:
            message = getattr(response.generations[0][0], "message", None)
            usage = getattr(message, "usage_metadata", None) or {}
        self.prompt_tokens = usage.get("input_tokens", 0)
        self.completion_tokens = usage.get("output_tokens", 0)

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
        self.tool_start_times: Dict[Any, float] = {}  # 실행(run_id)별 시작 시각

    def on_tool_start(
        self,
        serialized: Dict[str, Any],
        input_str: str,
        **kwargs
    ):
        """도구 시작"""
        tool_name = serialized.get("name", "unknown")
        self.tool_start_times[kwargs["run_id"]] = time.time()

        self.logger.info(
            f"도구 실행 시작: {tool_name}",
            metadata={
                "tool": tool_name,
                "input_length": len(input_str)
            }
        )

    def on_tool_end(self, output: Any, **kwargs):
        """도구 종료"""
        # 같은 실행(run_id)의 시작 시각으로 계산 (도구가 동시에 돌아도 맞는다)
        tool_name = kwargs.get("name", "unknown")
        start_time = self.tool_start_times.pop(kwargs["run_id"], time.time())
        duration = time.time() - start_time
        # 에이전트가 부르면 output은 문자열이 아니라 ToolMessage다
        output_text = str(getattr(output, "content", output))

        self.logger.info(
            f"도구 실행 완료: {tool_name}",
            metadata={
                "tool": tool_name,
                "duration_ms": int(duration * 1000),
                "output_length": len(output_text)
            }
        )

    def on_tool_error(self, error: Exception, **kwargs):
        """도구 에러"""
        self.tool_start_times.pop(kwargs["run_id"], None)  # 실패한 실행의 시작 시각도 지운다
        self.logger.error("도구 실행 실패", error=error)


# 콜백 사용 예시
# from langchain.agents import create_agent
# from langchain_core.tools import tool
# from langchain_ollama import ChatOllama
#
# @tool
# def word_length(word: str) -> int:
#     """단어의 글자 수를 센다"""
#     return len(word)
#
# logger = StructuredLogger("agent")
# callbacks = [LLMMetricsCallback(logger), ToolMetricsCallback(logger)]
# agent = create_agent(ChatOllama(model="llama3.2"), tools=[word_length])
# agent.invoke(
#     {"messages": [("user", "LangGraph는 몇 글자인가요?")]},
#     config={"callbacks": callbacks}  # 안쪽의 LLM 호출과 도구 호출까지 전달된다
# )
