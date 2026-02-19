from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Optional, List, Annotated, Literal
from operator import add


class State(TypedDict):
    content: str
    revision_requests: Annotated[List[str], add]
    revision_count: int
    status: str  # draft, review, approved
    final_content: Optional[str]


def create_draft(state: State) -> dict:
    return {"status": "draft", "content": state["content"]}


def submit_for_review(state: State) -> dict:
    return {"status": "review"}


def apply_revisions(state: State) -> dict:
    """수정 요청 반영"""
    revisions = state["revision_requests"]
    updated = state["content"]

    if revisions:
        updated = f"{updated} [수정됨: {', '.join(revisions)}]"

    return {
        "content": updated,
        "revision_count": state["revision_count"] + 1,
        "revision_requests": [],  # 리셋 (Annotated라 주의)
        "status": "review"
    }


def finalize(state: State) -> dict:
    return {"final_content": state["content"], "status": "approved"}


def route_review(state: State) -> Literal["revise", "approve", "wait"]:
    if state["status"] == "approved":
        return "approve"
    if state["revision_requests"]:
        return "revise"
    return "wait"


graph = StateGraph(State)

graph.add_node("draft", create_draft)
graph.add_node("review", submit_for_review)
graph.add_node("revise", apply_revisions)
graph.add_node("finalize", finalize)

graph.set_entry_point("draft")
graph.add_edge("draft", "review")

graph.add_conditional_edges(
    "review",
    route_review,
    {
        "revise": "revise",
        "approve": "finalize",
        "wait": END
    }
)

graph.add_edge("revise", "review")
graph.add_edge("finalize", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "revision-thread"}}

# 초안 작성
result = app.invoke({
    "content": "초기 문서 내용",
    "revision_requests": [],
    "revision_count": 0,
    "status": "",
    "final_content": None
}, config)

print(f"상태: {result['status']}")
print(f"내용: {result['content']}")

# 수정 요청
app.update_state(config, {"revision_requests": ["오타 수정", "그림 추가"]})
result = app.invoke(None, config)

print(f"\n수정 후:")
print(f"수정 횟수: {result['revision_count']}")
print(f"내용: {result['content']}")

# 승인
app.update_state(config, {"status": "approved"})
result = app.invoke(None, config)

print(f"\n최종:")
print(f"상태: {result['status']}")
print(f"최종 내용: {result['final_content']}")
