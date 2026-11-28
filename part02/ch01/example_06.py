from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


# 입력 스키마 정의
class BookSearchInput(BaseModel):
    title: str = Field(description="책 제목")
    author: str = Field(default="", description="저자 (선택)")
    max_results: int = Field(default=5, description="최대 결과 수")


def search_books(title: str, author: str = "", max_results: int = 5) -> str:
    """책을 검색합니다."""
    results = []
    results.append(f"'{title}' 검색")
    if author:
        results.append(f"저자: {author}")
    results.append(f"최대 {max_results}개 결과")
    return ", ".join(results)


# 도구 생성
book_search = StructuredTool.from_function(
    func=search_books,
    name="book_search",
    description="책을 검색합니다. 제목 필수, 저자와 결과 수는 선택.",
    args_schema=BookSearchInput
)

# 사용
result = book_search.run({
    "title": "파이썬",
    "author": "홍길동",
    "max_results": 3
})
print(result)
