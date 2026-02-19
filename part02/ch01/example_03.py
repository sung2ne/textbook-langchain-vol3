@tool
def search_product(query: str) -> str:
    """
    상품을 검색합니다.

    Args:
        query: 검색할 상품명 또는 키워드

    Returns:
        검색 결과 목록

    Examples:
        search_product("노트북")
        search_product("무선 이어폰")
    """
    # 실제 검색 로직
    return f"'{query}' 검색 결과: 상품 5개 발견"
