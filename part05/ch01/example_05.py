from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, END
from typing import TypedDict
import sqlite3


class State(TypedDict):
    data: str
    processed: bool


def process_data(state: State) -> dict:
    return {"data": state["data"].upper(), "processed": True}


graph = StateGraph(State)
graph.add_node("process", process_data)
graph.set_entry_point("process")
graph.add_edge("process", END)

# SQLite 체크포인터 (영구 저장)
# langgraph가 체크포인트를 다른 스레드에서 저장하므로 check_same_thread=False가 필요하다
conn = sqlite3.connect("checkpoints.db", check_same_thread=False)
memory = SqliteSaver(conn)

app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "persistent-thread"}}

# 실행
result = app.invoke({"data": "hello", "processed": False}, config)
print(result)

# 상태는 checkpoints.db 파일에 남으므로 프로그램을 재시작한 뒤에도 읽을 수 있다
state = app.get_state(config)
print(f"저장된 상태: {state.values}")

conn.close()
