from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END


class PartialState(TypedDict):
    name: str
    age: int
    email: Optional[str]


def set_name(state: PartialState) -> dict:
    """이름만 설정 (부분 업데이트)"""
    return {"name": "철수"}  # 다른 필드는 그대로 유지


def set_age(state: PartialState) -> dict:
    """나이만 설정"""
    return {"age": 25}


def set_email(state: PartialState) -> dict:
    """이메일 설정"""
    return {"email": f"{state['name']}@example.com"}


graph = StateGraph(PartialState)
graph.add_node("name", set_name)
graph.add_node("age", set_age)
graph.add_node("email", set_email)

graph.set_entry_point("name")
graph.add_edge("name", "age")
graph.add_edge("age", "email")
graph.add_edge("email", END)

app = graph.compile()

result = app.invoke({"name": "", "age": 0, "email": None})
print(result)
# {'name': '철수', 'age': 25, 'email': '철수@example.com'}
