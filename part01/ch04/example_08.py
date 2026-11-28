from langchain_core.tools import tool


@tool
def risky_tool(input: str) -> str:
    """위험할 수 있는 도구"""
    try:
        # 위험한 작업 (perform_risky_operation은 실제 작업을 대신하는 자리 표시)
        result = perform_risky_operation(input)
        return result
    except ValueError as e:
        return f"입력 오류: {e}"
    except TimeoutError:
        return "시간 초과. 다시 시도하세요."
    except Exception as e:
        return f"예상치 못한 오류: {e}"


# ToolException 사용
from langchain_core.tools import ToolException


@tool
def strict_tool(input: str) -> str:
    """엄격한 도구"""
    if not input:
        raise ToolException("입력이 비어있습니다.")

    return f"처리 완료: {input}"


# ToolException을 오류 메시지(관찰)로 바꿔 에이전트에 돌려줌
strict_tool.handle_tool_error = True
