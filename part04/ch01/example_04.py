from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class CountState(TypedDict):
    count: int
    max_count: int


def increment(state: CountState) -> CountState:
    """카운트 증가"""
    return {"count": state["count"] + 1, "max_count": state["max_count"]}


def should_continue(state: CountState) -> Literal["continue", "end"]:
    """계속 여부 판단"""
    if state["count"] < state["max_count"]:
        return "continue"
    return "end"


# 그래프
graph = StateGraph(CountState)

graph.add_node("increment", increment)

graph.set_entry_point("increment")

# 순환 엣지
graph.add_conditional_edges(
    "increment",
    should_continue,
    {
        "continue": "increment",  # 자기 자신으로
        "end": END
    }
)

app = graph.compile()

result = app.invoke({"count": 0, "max_count": 5})
print(result)
# {'count': 5, 'max_count': 5}
