from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List, Annotated, Optional
from operator import add


class State(TypedDict):
    document: str
    review_stages: List[str]
    current_stage: int
    approvals: Annotated[List[str], add]
    final_status: Optional[str]


def prepare_review(state: State) -> dict:
    return {"current_stage": 0}


def review_stage(state: State) -> dict:
    stage = state["review_stages"][state["current_stage"]]
    return {"approvals": [f"{stage}: 대기 중"]}


def check_review_status(state: State):
    # 모든 단계 완료?
    if state["current_stage"] >= len(state["review_stages"]) - 1:
        return "complete"
    return "next"


def next_stage(state: State) -> dict:
    return {"current_stage": state["current_stage"] + 1}


def complete_review(state: State) -> dict:
    return {"final_status": "모든 검토 완료"}


graph = StateGraph(State)

graph.add_node("prepare", prepare_review)
graph.add_node("review", review_stage)
graph.add_node("next", next_stage)
graph.add_node("complete", complete_review)

graph.set_entry_point("prepare")
graph.add_edge("prepare", "review")

graph.add_conditional_edges(
    "review",
    check_review_status,
    {"next": "next", "complete": "complete"}
)

graph.add_edge("next", "review")
graph.add_edge("complete", END)

memory = MemorySaver()
app = graph.compile(
    checkpointer=memory,
    interrupt_after=["review"]
)

config = {"configurable": {"thread_id": "multi-review"}}

# 초기 실행
result = app.invoke({
    "document": "계약서",
    "review_stages": ["법무팀", "재무팀", "경영진"],
    "current_stage": 0,
    "approvals": [],
    "final_status": None
}, config)

print(f"현재 단계: {result['review_stages'][result['current_stage']]}")
print(f"승인 내역: {result['approvals']}")

# 각 단계별 승인 (실제로는 각 검토자가 수행)
while result.get("final_status") is None:
    # 현재 단계 승인 업데이트
    current = result["review_stages"][result["current_stage"]]
    app.update_state(config, {"approvals": [f"{current}: 승인"]})

    # 다음 단계로
    result = app.invoke(None, config)

    if result.get("final_status"):
        print(f"\n최종: {result['final_status']}")
    else:
        print(f"다음 단계: {result['review_stages'][result['current_stage']]}")
