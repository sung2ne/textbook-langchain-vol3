from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Optional
from datetime import datetime, timedelta


class State(TypedDict):
    request: str
    submitted_at: str
    approved_at: Optional[str]
    status: str
    result: Optional[str]


def submit_request(state: State) -> dict:
    return {
        "submitted_at": datetime.now().isoformat(),
        "status": "pending"
    }


def check_timeout(state: State):
    if state["status"] == "approved":
        return "process"

    if state["status"] == "rejected":
        return "reject"

    # 타임아웃 체크 (예: 1시간)
    submitted = datetime.fromisoformat(state["submitted_at"])
    if datetime.now() - submitted > timedelta(hours=1):
        return "timeout"

    return "wait"


def process_request(state: State) -> dict:
    return {"result": f"처리됨: {state['request']}"}


def handle_timeout(state: State) -> dict:
    return {"status": "timeout", "result": "시간 초과로 자동 거부"}


def handle_rejection(state: State) -> dict:
    return {"result": "검토자에 의해 거부됨"}


graph = StateGraph(State)

graph.add_node("submit", submit_request)
graph.add_node("process", process_request)
graph.add_node("timeout", handle_timeout)
graph.add_node("reject", handle_rejection)

graph.set_entry_point("submit")

graph.add_conditional_edges(
    "submit",
    check_timeout,
    {
        "process": "process",
        "timeout": "timeout",
        "reject": "reject",
        "wait": END
    }
)

graph.add_edge("process", END)
graph.add_edge("timeout", END)
graph.add_edge("reject", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "timeout-thread"}}

# 요청 제출
result = app.invoke({
    "request": "리소스 할당",
    "submitted_at": "",
    "approved_at": None,
    "status": "",
    "result": None
}, config)

print(f"제출 시간: {result['submitted_at']}")
print(f"상태: {result['status']}")

# 승인 시뮬레이션
app.update_state(config, {
    "status": "approved",
    "approved_at": datetime.now().isoformat()
})

result = app.invoke(None, config)
print(f"결과: {result['result']}")
