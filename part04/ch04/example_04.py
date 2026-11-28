from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field


class SearchInput(BaseModel):
    query: str = Field(description="검색어")


class CalculatorInput(BaseModel):
    a: float = Field(description="첫 번째 숫자")
    b: float = Field(description="두 번째 숫자")
    operation: str = Field(description="연산 (add, subtract, multiply, divide)")


def structured_search(query: str) -> str:
    """구조화된 검색"""
    return f"검색 결과: {query}"


def structured_calculator(a: float, b: float, operation: str) -> str:
    """구조화된 계산기"""
    ops = {
        "add": a + b,
        "subtract": a - b,
        "multiply": a * b,
        "divide": a / b if b != 0 else "0으로 나눌 수 없음"
    }
    result = ops.get(operation, "알 수 없는 연산")
    return f"{a} {operation} {b} = {result}"


structured_tools = [
    StructuredTool.from_function(
        func=structured_search,
        name="search",
        description="정보 검색",
        args_schema=SearchInput
    ),
    StructuredTool.from_function(
        func=structured_calculator,
        name="calculator",
        description="수학 계산",
        args_schema=CalculatorInput
    )
]
