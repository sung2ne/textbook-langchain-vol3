from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict


class State(TypedDict):
    value: int


def double(state: State) -> dict:
    return {"value": state["value"] * 2}


graph = StateGraph(State)
graph.add_node("double", double)
graph.set_entry_point("double")
graph.add_edge("double", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "history-thread"}}

# 여러 번 실행
for i in range(3):
    result = app.invoke({"value": i + 1}, config)
    print(f"실행 {i + 1}: {result}")

# 히스토리 조회
for state in app.get_state_history(config):
    print(f"체크포인트: {state.config}")
    print(f"값: {state.values}")
    print("-" * 30)
