from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    items: List[str]
    mapped_results: Annotated[List[str], add]
    reduced_result: str


class ItemState(TypedDict):
    item: str


def distribute(state: State) -> list:
    """항목마다 map 노드 실행을 하나씩 만든다"""
    return [Send("map", {"item": item}) for item in state["items"]]


def map_item(state: ItemState) -> dict:
    """항목 하나 처리 (Map)"""
    # 각 항목을 대문자로 변환
    return {"mapped_results": [state["item"].upper()]}


def reduce_results(state: State) -> dict:
    """결과 합치기 (Reduce)"""
    combined = " | ".join(state["mapped_results"])
    return {"reduced_result": combined}


graph = StateGraph(State)

graph.add_node("map", map_item)
graph.add_node("reduce", reduce_results)

graph.add_conditional_edges(START, distribute, ["map"])
graph.add_edge("map", "reduce")
graph.add_edge("reduce", END)

app = graph.compile()

result = app.invoke({
    "items": ["apple", "banana", "cherry"],
    "mapped_results": [],
    "reduced_result": ""
})

print(result["reduced_result"])
# APPLE | BANANA | CHERRY
