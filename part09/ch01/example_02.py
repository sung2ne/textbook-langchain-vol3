from langchain_core.tools import BaseTool, StructuredTool, tool
from pydantic import BaseModel, Field
from typing import Optional, Type


# 방법 1: @tool 데코레이터
@tool
def simple_tool(input: str) -> str:
    """간단한 도구입니다."""
    return f"처리됨: {input}"


# 방법 2: StructuredTool
def complex_function(a: int, b: int) -> int:
    return a + b


structured_tool = StructuredTool.from_function(
    func=complex_function,
    name="add_numbers",
    description="두 숫자를 더합니다"
)


# 방법 3: BaseTool 상속
class CustomToolInput(BaseModel):
    query: str = Field(description="검색 쿼리")
    limit: int = Field(default=10, description="결과 수")


class CustomTool(BaseTool):
    name: str = "custom_search"  # BaseTool 필드를 덮어쓸 때는 타입 표기가 필요하다
    description: str = "커스텀 검색 도구"
    args_schema: Type[BaseModel] = CustomToolInput

    def _run(self, query: str, limit: int = 10) -> str:
        return f"검색: {query}, 제한: {limit}"
