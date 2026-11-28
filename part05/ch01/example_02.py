from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class State(TypedDict):
    count: int
    history: Annotated[List[str], add]


def increment(state: State) -> dict:
    new_count = state["count"] + 1
    return {"count": new_count, "history": [f"count={new_count}"]}


graph = StateGraph(State)
graph.add_node("increment", increment)
graph.set_entry_point("increment")
graph.add_edge("increment", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "counter-thread"}}

# 첫 번째 실행
app.invoke({"count": 0, "history": []}, config)

# 상태 조회
state = app.get_state(config)
print(f"현재 상태: {state.values}")

# 두 번째 실행 (이전 상태에서 계속)
# history는 체크포인트에 이미 저장되어 있으므로 다시 넘기지 않는다
app.invoke({"count": state.values["count"]}, config)

# 상태 다시 조회
state = app.get_state(config)
print(f"업데이트된 상태: {state.values}")
