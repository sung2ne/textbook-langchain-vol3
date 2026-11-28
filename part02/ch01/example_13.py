from langchain_core.tools import tool


# 기본 도구들
@tool
def fetch_data(source: str) -> str:
    """데이터를 가져옵니다."""
    return f"'{source}'에서 가져온 데이터: [1, 2, 3, 4, 5]"


@tool
def process_data(data: str) -> str:
    """데이터를 처리합니다."""
    return f"처리 완료: {data}"


@tool
def save_result(result: str) -> str:
    """결과를 저장합니다."""
    return f"저장 완료: {result}"


# 에이전트는 이 도구들을 조합해서 사용
# "데이터를 가져와서 처리하고 저장해줘"
# -> fetch_data -> process_data -> save_result
