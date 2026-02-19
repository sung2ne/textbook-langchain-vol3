from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    items: List[str]
    mapped_results: Annotated[List[str], add]
    reduced_result: str


def map_items(state: State) -> dict:
    """각 항목 처리 (Map)"""
    results = []
    for item in state["items"]:
        # 각 항목을 대문자로 변환
        results.append(item.upper())
    return {"mapped_results": results}


def reduce_results(state: State) -> dict:
    """결과 합치기 (Reduce)"""
    combined = " | ".join(state["mapped_results"])
    return {"reduced_result": combined}


graph = StateGraph(State)

graph.add_node("map", map_items)
graph.add_node("reduce", reduce_results)

graph.set_entry_point("map")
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
