from langchain_core.tools import StructuredTool, ToolException


def safe_divide(a: float, b: float) -> str:
    """나눗셈을 수행합니다."""
    if b == 0:
        # handle_tool_error는 ToolException만 받는다(ValueError 등은 그대로 올라간다)
        raise ToolException("0으로 나눌 수 없습니다.")
    return str(a / b)


def handle_error(error) -> str:
    """오류 처리"""
    return f"계산 오류: {error}"


divide_tool = StructuredTool.from_function(
    func=safe_divide,
    name="divide",
    description="두 숫자를 나눕니다.",
    handle_tool_error=handle_error
)

# 0으로 나눠도 오류 대신 메시지 반환
result = divide_tool.run({"a": 10, "b": 0})
print(result)  # 계산 오류: 0으로 나눌 수 없습니다.
