from langgraph.graph import StateGraph, END
from typing import TypedDict


class ChainState(TypedDict):
    value: str


def step1(state: ChainState) -> ChainState:
    return {"value": state["value"] + " -> Step1"}


def step2(state: ChainState) -> ChainState:
    return {"value": state["value"] + " -> Step2"}


def step3(state: ChainState) -> ChainState:
    return {"value": state["value"] + " -> Step3"}


# 순차 체이닝
graph = StateGraph(ChainState)

for i, node in enumerate([step1, step2, step3], 1):
    graph.add_node(f"step{i}", node)

graph.set_entry_point("step1")
graph.add_edge("step1", "step2")
graph.add_edge("step2", "step3")
graph.add_edge("step3", END)

app = graph.compile()

result = app.invoke({"value": "Start"})
print(result["value"])
# Start -> Step1 -> Step2 -> Step3
