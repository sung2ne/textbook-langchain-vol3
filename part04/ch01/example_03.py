from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class State(TypedDict):
    value: int
    path: str


def check_value(state: State) -> State:
    """값 확인"""
    return {"value": state["value"], "path": "checking"}


def positive_handler(state: State) -> State:
    """양수 처리"""
    return {"value": state["value"] * 2, "path": "positive"}


def negative_handler(state: State) -> State:
    """음수 처리"""
    return {"value": state["value"] * -1, "path": "negative"}


def route_by_value(state: State) -> Literal["positive", "negative"]:
    """라우팅 함수"""
    if state["value"] >= 0:
        return "positive"
    return "negative"


# 그래프 생성
graph = StateGraph(State)

# 노드 추가
graph.add_node("check", check_value)
graph.add_node("positive", positive_handler)
graph.add_node("negative", negative_handler)

# 엣지 추가
graph.set_entry_point("check")

# 조건부 엣지
graph.add_conditional_edges(
    "check",  # 출발 노드
    route_by_value,  # 라우팅 함수
    {
        "positive": "positive",  # 반환값 → 대상 노드
        "negative": "negative"
    }
)

graph.add_edge("positive", END)
graph.add_edge("negative", END)

app = graph.compile()

# 테스트
print(app.invoke({"value": 5, "path": ""}))
# {'value': 10, 'path': 'positive'}

print(app.invoke({"value": -3, "path": ""}))
# {'value': 3, 'path': 'negative'}
