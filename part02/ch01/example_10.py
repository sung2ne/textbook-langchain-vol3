from langchain_core.tools import tool, ToolException


@tool
def divide(a: float, b: float) -> str:
    """두 숫자를 나눕니다."""
    if b == 0:
        raise ToolException("0으로 나눌 수 없습니다.")
    return str(a / b)


# 기본값(handle_tool_error=False)이면 ToolException이 그대로 올라가 에이전트 실행이 멈춘다.
# True로 두면 예외 메시지가 도구 결과로 돌아가 에이전트가 보고 다시 시도하거나 다른 방법을 찾을 수 있다.
divide.handle_tool_error = True
print(divide.run({"a": 10, "b": 0}))  # 0으로 나눌 수 없습니다.
