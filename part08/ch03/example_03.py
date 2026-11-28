import os
from typing import Generator, AsyncGenerator, Optional


class StreamingLLM:
    """스트리밍 LLM 래퍼"""

    def __init__(self, model_name: Optional[str] = None):
        from langchain_openai import ChatOpenAI
        self.llm = ChatOpenAI(
            model=model_name or os.getenv("OPENAI_MODEL", "gpt-6-luna"),
            streaming=True
        )

    def stream(self, prompt: str) -> Generator[str, None, None]:
        """동기 스트리밍"""

        for chunk in self.llm.stream(prompt):
            if hasattr(chunk, 'content'):
                yield chunk.content

    async def astream(self, prompt: str) -> AsyncGenerator[str, None]:
        """비동기 스트리밍"""

        async for chunk in self.llm.astream(prompt):
            if hasattr(chunk, 'content'):
                yield chunk.content


class StreamingResponse:
    """스트리밍 응답 처리"""

    def __init__(self):
        self.buffer = ""
        self.complete = False

    def process_stream(self, stream: Generator[str, None, None]) -> Generator[str, None, None]:
        """스트림 처리"""

        for chunk in stream:
            self.buffer += chunk
            yield chunk

        self.complete = True

    def get_partial(self) -> str:
        """현재까지 수신된 내용"""
        return self.buffer


# 사용 예시
# streaming_llm = StreamingLLM()
#
# for chunk in streaming_llm.stream("안녕하세요"):
#     print(chunk, end="", flush=True)
