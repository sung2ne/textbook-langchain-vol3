from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class State(TypedDict):
    score: int
    grade: str


def evaluate(state: State) -> State:
    """점수 평가"""
    return state


def assign_grade_a(state: State) -> State:
    return {"grade": "A"}


def assign_grade_b(state: State) -> State:
    return {"grade": "B"}


def assign_grade_c(state: State) -> State:
    return {"grade": "C"}


def route_by_score(state: State) -> Literal["a", "b", "c"]:
    """점수에 따른 라우팅"""
    score = state["score"]
    if score >= 90:
        return "a"
    elif score >= 70:
        return "b"
    return "c"


# 그래프 구성
graph = StateGraph(State)

graph.add_node("evaluate", evaluate)
graph.add_node("grade_a", assign_grade_a)
graph.add_node("grade_b", assign_grade_b)
graph.add_node("grade_c", assign_grade_c)

graph.set_entry_point("evaluate")

# 조건부 엣지
graph.add_conditional_edges(
    "evaluate",
    route_by_score,
    {
        "a": "grade_a",
        "b": "grade_b",
        "c": "grade_c"
    }
)

graph.add_edge("grade_a", END)
graph.add_edge("grade_b", END)
graph.add_edge("grade_c", END)

app = graph.compile()

# 테스트
print(app.invoke({"score": 95, "grade": ""}))  # {'score': 95, 'grade': 'A'}
print(app.invoke({"score": 75, "grade": ""}))  # {'score': 75, 'grade': 'B'}
print(app.invoke({"score": 50, "grade": ""}))  # {'score': 50, 'grade': 'C'}
