from langchain.tools import tool


@tool
def risky_tool(input: str) -> str:
    """위험할 수 있는 도구"""
    try:
        # 위험한 작업
        result = perform_risky_operation(input)
        return result
    except ValueError as e:
        return f"입력 오류: {e}"
    except TimeoutError:
        return "시간 초과. 다시 시도하세요."
    except Exception as e:
        return f"예상치 못한 오류: {e}"


# ToolException 사용
from langchain.tools import ToolException


@tool
def strict_tool(input: str) -> str:
    """엄격한 도구"""
    if not input:
        raise ToolException("입력이 비어있습니다.")

    return f"처리 완료: {input}"
