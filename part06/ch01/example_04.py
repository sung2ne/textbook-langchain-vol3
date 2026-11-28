from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Literal, Optional
from operator import add


class FeedbackState(TypedDict):
    task: str
    worker_output: str
    supervisor_feedback: Optional[str]
    iteration: int
    max_iterations: int
    is_approved: bool
    final_result: str


def supervisor_review(state: FeedbackState) -> dict:
    """슈퍼바이저가 결과 검토"""
    output = state["worker_output"]
    iteration = state["iteration"]

    # 첫 번째 결과는 피드백
    if iteration < 2 and len(output) < 50:
        return {
            "supervisor_feedback": "결과가 너무 짧습니다. 더 상세히 작성해주세요.",
            "is_approved": False
        }

    return {"is_approved": True, "supervisor_feedback": None}


def worker(state: FeedbackState) -> dict:
    """워커가 작업 수행"""
    iteration = state["iteration"]
    feedback = state.get("supervisor_feedback", "")

    if feedback:
        # 피드백 반영
        output = f"[버전 {iteration + 1}] {state['task']} - 상세 결과: 피드백('{feedback}')을 반영하여 개선했습니다."
    else:
        # 초기 작업
        output = f"[버전 {iteration + 1}] {state['task']} 완료"

    return {
        "worker_output": output,
        "iteration": iteration + 1
    }


def finalize(state: FeedbackState) -> dict:
    return {"final_result": state["worker_output"]}


def route_approval(state: FeedbackState) -> Literal["revise", "approve"]:
    if state["is_approved"]:
        return "approve"
    if state["iteration"] >= state["max_iterations"]:
        return "approve"  # 최대 반복 도달
    return "revise"


graph = StateGraph(FeedbackState)

graph.add_node("worker", worker)
graph.add_node("supervisor", supervisor_review)
graph.add_node("finalize", finalize)

graph.set_entry_point("worker")
graph.add_edge("worker", "supervisor")

graph.add_conditional_edges(
    "supervisor",
    route_approval,
    {"revise": "worker", "approve": "finalize"}
)

graph.add_edge("finalize", END)

app = graph.compile()

result = app.invoke({
    "task": "프로젝트 요약 작성",
    "worker_output": "",
    "supervisor_feedback": None,
    "iteration": 0,
    "max_iterations": 3,
    "is_approved": False,
    "final_result": ""
})

print(f"최종 반복: {result['iteration']}")
print(f"최종 결과: {result['final_result']}")
