from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    value: int
    log: Annotated[List[str], add]


def process(state: State) -> dict:
    new_value = state["value"] + 10
    return {"value": new_value, "log": [f"processed: {new_value}"]}


graph = StateGraph(State)
graph.add_node("process", process)
graph.set_entry_point("process")
graph.add_edge("process", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "restore-thread"}}

# 실행
app.invoke({"value": 0, "log": []}, config)
app.invoke({"value": 100, "log": []}, config)

# 히스토리에서 특정 체크포인트 찾기
history = list(app.get_state_history(config))

# 이전 상태로 복구
if len(history) > 1:
    old_config = history[1].config
    old_state = app.get_state(old_config)
    print(f"복구된 상태: {old_state.values}")
