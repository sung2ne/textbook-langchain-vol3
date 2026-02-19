from langgraph.graph import StateGraph, END
from typing import TypedDict, List


class DynamicState(TypedDict):
    input_data: dict
    handlers_to_call: List[str]
    current_index: int
    results: List[str]


def dispatcher(state: DynamicState) -> DynamicState:
    """핸들러 목록 결정"""
    data = state["input_data"]
    handlers = []

    # 데이터에 따라 동적으로 핸들러 결정
    if data.get("needs_validation"):
        handlers.append("validate")
    if data.get("needs_transform"):
        handlers.append("transform")
    if data.get("needs_save"):
        handlers.append("save")

    return {
        "handlers_to_call": handlers,
        "current_index": 0
    }


def validate_handler(state: DynamicState) -> DynamicState:
    return {"results": state["results"] + ["validated"]}


def transform_handler(state: DynamicState) -> DynamicState:
    return {"results": state["results"] + ["transformed"]}


def save_handler(state: DynamicState) -> DynamicState:
    return {"results": state["results"] + ["saved"]}


def next_step(state: DynamicState) -> DynamicState:
    return {"current_index": state["current_index"] + 1}


def route_to_handler(state: DynamicState):
    """다음 핸들러로 라우팅"""
    handlers = state["handlers_to_call"]
    idx = state["current_index"]

    if idx >= len(handlers):
        return "end"

    return handlers[idx]


graph = StateGraph(DynamicState)

graph.add_node("dispatch", dispatcher)
graph.add_node("validate", validate_handler)
graph.add_node("transform", transform_handler)
graph.add_node("save", save_handler)
graph.add_node("next", next_step)

graph.set_entry_point("dispatch")

graph.add_conditional_edges(
    "dispatch",
    route_to_handler,
    {
        "validate": "validate",
        "transform": "transform",
        "save": "save",
        "end": END
    }
)

# 각 핸들러 후 다음으로
for handler in ["validate", "transform", "save"]:
    graph.add_edge(handler, "next")

graph.add_conditional_edges(
    "next",
    route_to_handler,
    {
        "validate": "validate",
        "transform": "transform",
        "save": "save",
        "end": END
    }
)

app = graph.compile()

result = app.invoke({
    "input_data": {
        "needs_validation": True,
        "needs_transform": True,
        "needs_save": True
    },
    "handlers_to_call": [],
    "current_index": 0,
    "results": []
})
print(result["results"])  # ['validated', 'transformed', 'saved']
