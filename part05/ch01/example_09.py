from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict


class State(TypedDict):
    value: int
    important: bool


def process(state: State) -> dict:
    # 중요한 경우에만 표시
    is_important = state["value"] > 100
    return {"value": state["value"] * 2, "important": is_important}


def check_importance(state: State):
    if state["important"]:
        return "save"
    return "skip"


def save_checkpoint(state: State) -> dict:
    print(f"중요 상태 저장: {state['value']}")
    return state


def skip_save(state: State) -> dict:
    return state


graph = StateGraph(State)

graph.add_node("process", process)
graph.add_node("save", save_checkpoint)
graph.add_node("skip", skip_save)

graph.set_entry_point("process")
graph.add_conditional_edges(
    "process",
    check_importance,
    {"save": "save", "skip": "skip"}
)
graph.add_edge("save", END)
graph.add_edge("skip", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 테스트
config = {"configurable": {"thread_id": "conditional-thread"}}

print(app.invoke({"value": 50, "important": False}, config))
print(app.invoke({"value": 150, "important": False}, config))
