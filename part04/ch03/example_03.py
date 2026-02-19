from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class RetryState(TypedDict):
    attempts: int
    max_attempts: int
    success: bool
    result: str


def attempt_task(state: RetryState) -> RetryState:
    """작업 시도"""
    import random

    # 랜덤 성공/실패 (실제로는 실제 작업)
    success = random.random() > 0.5

    return {
        "attempts": state["attempts"] + 1,
        "success": success,
        "result": "성공" if success else f"시도 {state['attempts'] + 1} 실패"
    }


def should_retry(state: RetryState) -> Literal["retry", "success", "fail"]:
    """재시도 여부 결정"""
    if state["success"]:
        return "success"

    if state["attempts"] >= state["max_attempts"]:
        return "fail"

    return "retry"


def handle_success(state: RetryState) -> RetryState:
    return {"result": f"성공! (시도 횟수: {state['attempts']})"}


def handle_failure(state: RetryState) -> RetryState:
    return {"result": f"실패. 최대 시도 횟수 초과 ({state['max_attempts']}회)"}


graph = StateGraph(RetryState)

graph.add_node("attempt", attempt_task)
graph.add_node("success", handle_success)
graph.add_node("failure", handle_failure)

graph.set_entry_point("attempt")

graph.add_conditional_edges(
    "attempt",
    should_retry,
    {
        "retry": "attempt",  # 자기 자신으로 돌아감
        "success": "success",
        "fail": "failure"
    }
)

graph.add_edge("success", END)
graph.add_edge("failure", END)

app = graph.compile()

result = app.invoke({
    "attempts": 0,
    "max_attempts": 3,
    "success": False,
    "result": ""
})
print(result)
