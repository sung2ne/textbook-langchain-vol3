from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict


class State(TypedDict):
    value: int


def increment(state: State) -> dict:
    return {"value": state["value"] + 1}


graph = StateGraph(State)
graph.add_node("increment", increment)
graph.set_entry_point("increment")
graph.add_edge("increment", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "cleanup-thread"}}

# 많은 체크포인트 생성
for i in range(10):
    app.invoke({"value": i}, config)

# 히스토리 조회
history = list(app.get_state_history(config))
print(f"체크포인트 수: {len(history)}")

# 특정 개수만 유지 (수동 정리)
# MemorySaver는 자동 정리 미지원
# 프로덕션에서는 TTL 있는 저장소 사용 권장
