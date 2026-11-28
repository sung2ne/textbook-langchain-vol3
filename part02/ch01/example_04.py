@tool(parse_docstring=True)
def search_product(query: str) -> str:
    """
    상품을 검색합니다.

    Args:
        query: 검색할 상품명 또는 키워드
    """
    return f"'{query}' 검색 결과: 상품 5개 발견"


print(search_product.description)  # 상품을 검색합니다.
print(search_product.args)
# {'query': {'description': '검색할 상품명 또는 키워드', 'title': 'Query', 'type': 'string'}}
