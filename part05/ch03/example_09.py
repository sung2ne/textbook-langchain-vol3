from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Optional, List, Annotated, Literal
from operator import add
from datetime import datetime


class ApprovalState(TypedDict):
    # 기본 정보
    request_id: str
    request_type: str
    description: str

    # 상태
    status: str  # pending, approved, rejected, escalated
    current_approver: Optional[str]

    # 이력
    approvers: List[str]
    comments: Annotated[List[str], add]
    timestamps: Annotated[List[str], add]

    # 결과
    final_decision: Optional[str]


def initialize_request(state: ApprovalState) -> dict:
    approvers = []
    if state["request_type"] == "budget":
        approvers = ["팀장", "재무팀", "임원"]
    elif state["request_type"] == "technical":
        approvers = ["기술리드", "아키텍트"]
    else:
        approvers = ["관리자"]

    return {
        "status": "pending",
        "current_approver": approvers[0] if approvers else None,
        "approvers": approvers,
        "timestamps": [f"요청 생성: {datetime.now().strftime('%H:%M:%S')}"]
    }


def process_approval(state: ApprovalState) -> dict:
    approvers = state["approvers"]
    current = state["current_approver"]

    if current in approvers:
        idx = approvers.index(current)
        if idx < len(approvers) - 1:
            # 다음 승인자로
            return {
                "current_approver": approvers[idx + 1],
                "timestamps": [f"{current} 승인: {datetime.now().strftime('%H:%M:%S')}"]
            }
        else:
            # 마지막 승인자
            return {
                "status": "approved",
                "final_decision": "승인",
                "timestamps": [f"최종 승인: {datetime.now().strftime('%H:%M:%S')}"]
            }

    return state


def handle_rejection(state: ApprovalState) -> dict:
    return {
        "status": "rejected",
        "final_decision": f"거부됨 ({state['current_approver']})",
        "timestamps": [f"거부: {datetime.now().strftime('%H:%M:%S')}"]
    }


def handle_escalation(state: ApprovalState) -> dict:
    return {
        "status": "escalated",
        "current_approver": "상위 관리자",
        "timestamps": [f"에스컬레이션: {datetime.now().strftime('%H:%M:%S')}"]
    }


def route_decision(state: ApprovalState) -> Literal["approve", "reject", "escalate", "wait"]:
    status = state["status"]
    if status == "approved":
        return "approve"
    if status == "rejected":
        return "reject"
    if status == "escalated":
        return "escalate"
    return "wait"


graph = StateGraph(ApprovalState)

graph.add_node("init", initialize_request)
graph.add_node("approve", process_approval)
graph.add_node("reject", handle_rejection)
graph.add_node("escalate", handle_escalation)

graph.set_entry_point("init")

graph.add_conditional_edges(
    "init",
    route_decision,
    {
        "approve": "approve",
        "reject": "reject",
        "escalate": "escalate",
        "wait": END
    }
)

# approve 후에도 다음 승인자 확인
graph.add_conditional_edges(
    "approve",
    route_decision,
    {
        "approve": "approve",
        "reject": "reject",
        "escalate": "escalate",
        "wait": END
    }
)

graph.add_edge("reject", END)
graph.add_edge("escalate", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 예산 요청 시뮬레이션
config = {"configurable": {"thread_id": "budget-request-001"}}

result = app.invoke({
    "request_id": "REQ-001",
    "request_type": "budget",
    "description": "신규 서버 구매 요청",
    "status": "",
    "current_approver": None,
    "approvers": [],
    "comments": [],
    "timestamps": [],
    "final_decision": None
}, config)

print(f"요청 ID: {result['request_id']}")
print(f"현재 승인자: {result['current_approver']}")
print(f"승인 라인: {result['approvers']}")

# 각 단계별 승인 시뮬레이션
while result["status"] == "pending":
    current = result["current_approver"]
    print(f"\n{current} 승인 중...")

    # 코멘트 추가
    app.update_state(config, {"comments": [f"{current}: 검토 완료"]})

    # 승인 처리
    result = app.invoke(None, config)

    if result["status"] == "approved":
        print(f"\n=== 최종 결과 ===")
        print(f"결정: {result['final_decision']}")
        print(f"이력: {result['timestamps']}")
        print(f"코멘트: {result['comments']}")
