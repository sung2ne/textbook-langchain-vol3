from typing import TypedDict, List, Optional, Annotated
from langgraph.graph import StateGraph


# 기본 상태
class BasicState(TypedDict):
    message: str
    count: int


# 복잡한 상태
class ComplexState(TypedDict):
    messages: List[str]
    current_step: str
    data: dict
    error: Optional[str]
    completed: bool
