from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    items: Annotated[List[str], add]
    reviewed: bool


def process(state: State) -> dict:
    return {"items": ["자동 처리됨"]}


graph = StateGraph(State)
graph.add_node("process", process)
graph.set_entry_point("process")
graph.add_edge("process", END)

memory = MemorySaver()
app = graph.compile(
    checkpointer=memory,
    interrupt_after=["process"]
)

config = {"configurable": {"thread_id": "update-state-thread"}}

# 1단계: 처리
result = app.invoke({"items": [], "reviewed": False}, config)
print(f"처리 후: {result['items']}")

# 상태 직접 업데이트 (사람이 항목 추가)
app.update_state(
    config,
    {"items": ["사람이 추가"], "reviewed": True}
)

# 업데이트된 상태 확인
state = app.get_state(config)
print(f"업데이트 후: {state.values['items']}")
print(f"검토됨: {state.values['reviewed']}")
