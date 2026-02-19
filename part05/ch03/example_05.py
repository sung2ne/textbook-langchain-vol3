from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Optional, Literal
from enum import Enum


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class State(TypedDict):
    proposal: str
    status: str
    reviewer_comment: Optional[str]
    result: Optional[str]


def submit_proposal(state: State) -> dict:
    return {"status": ApprovalStatus.PENDING.value}


def process_approved(state: State) -> dict:
    return {"result": f"승인됨: {state['proposal']}"}


def process_rejected(state: State) -> dict:
    return {"result": f"거부됨: {state['proposal']} - 사유: {state['reviewer_comment']}"}


def route_by_status(state: State) -> Literal["approved", "rejected", "pending"]:
    status = state["status"]
    if status == ApprovalStatus.APPROVED.value:
        return "approved"
    elif status == ApprovalStatus.REJECTED.value:
        return "rejected"
    return "pending"


graph = StateGraph(State)

graph.add_node("submit", submit_proposal)
graph.add_node("approved", process_approved)
graph.add_node("rejected", process_rejected)

graph.set_entry_point("submit")

graph.add_conditional_edges(
    "submit",
    route_by_status,
    {
        "approved": "approved",
        "rejected": "rejected",
        "pending": END  # 대기
    }
)

graph.add_edge("approved", END)
graph.add_edge("rejected", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "approval-workflow"}}

# 제안 제출
result = app.invoke({
    "proposal": "신규 서버 구매",
    "status": "",
    "reviewer_comment": None,
    "result": None
}, config)
print(f"상태: {result['status']}")

# 시나리오 1: 승인
app.update_state(config, {
    "status": ApprovalStatus.APPROVED.value,
    "reviewer_comment": "예산 내 승인"
})
result = app.invoke(None, config)
print(f"결과: {result['result']}")
