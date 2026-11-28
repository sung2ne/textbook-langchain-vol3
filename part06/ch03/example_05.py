from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Optional
from operator import add


class FeedbackCollabState(TypedDict):
    task: str
    draft: str
    reviews: Annotated[List[str], add]
    revision_count: int
    max_revisions: int
    is_approved: bool
    final_output: str


def creator(state: FeedbackCollabState) -> dict:
    """생성자: 초안 작성 또는 수정"""
    revision = state["revision_count"]
    if not state["draft"]:
        draft = f"초안: {state['task']}에 대한 내용"
    else:
        # 리뷰 반영
        reviews = state["reviews"]
        revision += 1
        draft = f"{state['draft']} [수정 {revision}차: 피드백 반영]"

    return {"draft": draft, "revision_count": revision}


def reviewer_a(state: FeedbackCollabState) -> dict:
    """리뷰어 A"""
    draft = state["draft"]
    revision = state["revision_count"]

    if revision < 1:
        return {"reviews": ["리뷰어A: 내용 보강 필요"], "is_approved": False}

    return {"reviews": ["리뷰어A: 승인"], "is_approved": True}


def reviewer_b(state: FeedbackCollabState) -> dict:
    """리뷰어 B"""
    revision = state["revision_count"]

    if revision < 1:
        return {"reviews": ["리뷰어B: 형식 수정 필요"], "is_approved": False}

    return {"reviews": ["리뷰어B: 승인"], "is_approved": True}


def check_approval(state: FeedbackCollabState) -> dict:
    """승인 확인"""
    reviews = state["reviews"]

    # 모든 리뷰어가 승인했는지 확인
    approved = all("승인" in r for r in reviews[-2:])  # 최근 2개 리뷰

    return {"is_approved": approved}


def finalize(state: FeedbackCollabState) -> dict:
    return {"final_output": f"최종본: {state['draft']}"}


def route_approval(state: FeedbackCollabState):
    if state["is_approved"]:
        return "finalize"
    if state["revision_count"] >= state["max_revisions"]:
        return "finalize"  # 최대 수정 횟수 도달
    return "revise"


graph = StateGraph(FeedbackCollabState)

graph.add_node("creator", creator)
graph.add_node("reviewer_a", reviewer_a)
graph.add_node("reviewer_b", reviewer_b)
graph.add_node("check", check_approval)
graph.add_node("finalize", finalize)

graph.set_entry_point("creator")
graph.add_edge("creator", "reviewer_a")
graph.add_edge("reviewer_a", "reviewer_b")
graph.add_edge("reviewer_b", "check")

graph.add_conditional_edges(
    "check",
    route_approval,
    {"revise": "creator", "finalize": "finalize"}
)

graph.add_edge("finalize", END)

app = graph.compile()

result = app.invoke({
    "task": "분기 보고서 작성",
    "draft": "",
    "reviews": [],
    "revision_count": 0,
    "max_revisions": 3,
    "is_approved": False,
    "final_output": ""
})

print(f"작업: {result['task']}")
print(f"수정 횟수: {result['revision_count']}")
print(f"승인 여부: {result['is_approved']}")
print(f"\n리뷰 히스토리:")
for r in result["reviews"]:
    print(f"  - {r}")
print(f"\n{result['final_output']}")
