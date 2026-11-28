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

# 히스토리에서 특정 체크포인트 찾기 (최신 것부터 나온다)
history = list(app.get_state_history(config))

# 두 번째 실행에서 process를 실행하기 직전의 체크포인트
target = next(s for s in history if s.next == ("process",))
old_config = target.config
old_state = app.get_state(old_config)
print(f"그 시점의 상태: {old_state.values}")

# 그 체크포인트부터 다시 실행 (시간 여행)
result = app.invoke(None, old_config)
print(f"다시 실행한 결과: {result}")
