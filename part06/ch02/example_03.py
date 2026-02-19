from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Optional
from operator import add


class DelegationState(TypedDict):
    task: str
    delegations: Annotated[List[str], add]
    current_handler: str
    escalation_count: int
    max_escalations: int
    resolved: bool
    result: str


def tier1_support(state: DelegationState) -> dict:
    """1차 지원: 간단한 문제 처리"""
    task = state["task"].lower()

    # 간단한 문제는 직접 처리
    if "비밀번호" in task or "로그인" in task:
        return {
            "resolved": True,
            "result": "1차 지원: 비밀번호 재설정 완료",
            "delegations": ["1차 지원 처리"]
        }

    # 복잡한 문제는 위임
    return {
        "resolved": False,
        "current_handler": "tier2",
        "escalation_count": state["escalation_count"] + 1,
        "delegations": ["1차 지원 → 2차 지원으로 위임"]
    }


def tier2_support(state: DelegationState) -> dict:
    """2차 지원: 기술적 문제 처리"""
    task = state["task"].lower()

    if "설정" in task or "설치" in task:
        return {
            "resolved": True,
            "result": "2차 지원: 기술 설정 완료",
            "delegations": ["2차 지원 처리"]
        }

    return {
        "resolved": False,
        "current_handler": "tier3",
        "escalation_count": state["escalation_count"] + 1,
        "delegations": ["2차 지원 → 3차 지원으로 위임"]
    }


def tier3_support(state: DelegationState) -> dict:
    """3차 지원: 전문가 처리"""
    return {
        "resolved": True,
        "result": f"3차 지원: '{state['task']}' 전문가 해결",
        "delegations": ["3차 지원(전문가) 처리"]
    }


def route_handler(state: DelegationState):
    if state["resolved"]:
        return "done"

    if state["escalation_count"] >= state["max_escalations"]:
        return "tier3"  # 강제 에스컬레이션

    return state["current_handler"]


graph = StateGraph(DelegationState)

graph.add_node("tier1", tier1_support)
graph.add_node("tier2", tier2_support)
graph.add_node("tier3", tier3_support)

graph.set_entry_point("tier1")

graph.add_conditional_edges(
    "tier1",
    route_handler,
    {"tier2": "tier2", "tier3": "tier3", "done": END}
)

graph.add_conditional_edges(
    "tier2",
    route_handler,
    {"tier3": "tier3", "done": END}
)

graph.add_edge("tier3", END)

app = graph.compile()

# 테스트
issues = [
    "비밀번호를 잊어버렸어요",
    "프로그램 설치가 안됩니다",
    "시스템 전체가 느려졌어요"
]

for issue in issues:
    result = app.invoke({
        "task": issue,
        "delegations": [],
        "current_handler": "tier1",
        "escalation_count": 0,
        "max_escalations": 3,
        "resolved": False,
        "result": ""
    })
    print(f"문제: {issue}")
    print(f"처리 경로: {' → '.join(result['delegations'])}")
    print(f"결과: {result['result']}\n")
