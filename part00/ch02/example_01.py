from langchain_core.tools import tool

@tool
def search(query: str) -> str:
    """웹에서 정보를 검색합니다."""
    # 실제 검색 수행
    return f"'{query}' 검색 결과: ..."

@tool
def calculator(expression: str) -> str:
    """수학 계산을 수행합니다."""
    return str(eval(expression))

@tool
def weather(city: str) -> str:
    """도시의 현재 날씨를 조회합니다."""
    # 날씨 API 호출
    return f"{city}: 맑음, 15도"
