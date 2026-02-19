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
conn = sqlite3.connect("checkpoints.db")
memory = SqliteSaver(conn)

app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "persistent-thread"}}

# 실행
result = app.invoke({"data": "hello", "processed": False}, config)
print(result)

# 프로그램 재시작 후에도 상태 유지
state = app.get_state(config)
print(f"저장된 상태: {state.values}")

conn.close()
