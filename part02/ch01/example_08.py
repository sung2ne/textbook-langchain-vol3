from langchain.callbacks.base import BaseCallbackHandler
from langchain.tools import tool


class ToolLogger(BaseCallbackHandler):
    def on_tool_start(self, tool, input_str, **kwargs):
        print(f"🔧 도구 시작: {tool}")
        print(f"   입력: {input_str}")

    def on_tool_end(self, output, **kwargs):
        print(f"📤 결과: {output}")


@tool
def greet(name: str) -> str:
    """이름으로 인사합니다."""
    return f"안녕하세요, {name}님!"


# 콜백과 함께 실행
result = greet.run("철수", callbacks=[ToolLogger()])
