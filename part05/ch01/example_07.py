from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict


class ConversationState(TypedDict):
    user_id: str
    message_count: int


def handle_message(state: ConversationState) -> dict:
    return {"message_count": state["message_count"] + 1}


graph = StateGraph(ConversationState)
graph.add_node("handle", handle_message)
graph.set_entry_point("handle")
graph.add_edge("handle", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 사용자별 독립 스레드
users = ["user_1", "user_2", "user_3"]

for user in users:
    config = {"configurable": {"thread_id": f"thread-{user}"}}

    # 각 사용자별 3번 실행
    for _ in range(3):
        app.invoke({"user_id": user, "message_count": 0}, config)

    state = app.get_state(config)
    print(f"{user}: {state.values['message_count']} 메시지")
