from langgraph.graph import StateGraph, END
from typing import TypedDict, List


class State(TypedDict):
    value: int
    history: List[str]


def add_ten(state: State) -> State:
    """값에 10을 더함"""
    new_value = state["value"] + 10
    return {
        "value": new_value,
        "history": state["history"] + [f"add_ten: {new_value}"]
    }


def multiply_two(state: State) -> State:
    """값에 2를 곱함"""
    new_value = state["value"] * 2
    return {
        "value": new_value,
        "history": state["history"] + [f"multiply_two: {new_value}"]
    }


# 그래프
graph = StateGraph(State)
graph.add_node("add", add_ten)
graph.add_node("multiply", multiply_two)

graph.set_entry_point("add")
graph.add_edge("add", "multiply")
graph.add_edge("multiply", END)

app = graph.compile()

result = app.invoke({"value": 5, "history": []})
print(f"결과: {result['value']}")  # (5 + 10) * 2 = 30
print(f"히스토리: {result['history']}")
