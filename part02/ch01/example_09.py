from langchain.tools import tool, ToolException


@tool
def divide(a: float, b: float) -> str:
    """두 숫자를 나눕니다."""
    if b == 0:
        raise ToolException("0으로 나눌 수 없습니다.")
    return str(a / b)


# 오류가 발생하면 에이전트가 다시 시도하거나 다른 방법 찾음
