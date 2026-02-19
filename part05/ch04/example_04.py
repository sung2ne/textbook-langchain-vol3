from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, Literal
import random


class State(TypedDict):
    task: str
    attempts: int
    max_attempts: int
    result: Optional[str]
    error: Optional[str]


def execute_task(state: State) -> dict:
    """불안정한 작업 실행"""
    attempts = state["attempts"] + 1

    # 시도 횟수가 많을수록 성공 확률 증가
    success_rate = min(0.3 * attempts, 0.9)

    if random.random() < success_rate:
        return {
            "attempts": attempts,
            "result": f"성공 (시도 {attempts}회)",
            "error": None
        }

    return {
        "attempts": attempts,
        "error": f"실패 (시도 {attempts}회)"
    }


def should_retry(state: State) -> Literal["retry", "success", "give_up"]:
    if state.get("result"):
        return "success"

    if state["attempts"] >= state["max_attempts"]:
        return "give_up"

    return "retry"


def handle_failure(state: State) -> dict:
    return {"result": f"최종 실패: {state['max_attempts']}회 시도 후 포기"}


graph = StateGraph(State)

graph.add_node("execute", execute_task)
graph.add_node("failure", handle_failure)

graph.set_entry_point("execute")

graph.add_conditional_edges(
    "execute",
    should_retry,
    {
        "retry": "execute",
        "success": END,
        "give_up": "failure"
    }
)

graph.add_edge("failure", END)

app = graph.compile()

result = app.invoke({
    "task": "불안정한 API 호출",
    "attempts": 0,
    "max_attempts": 5,
    "result": None,
    "error": None
})

print(f"결과: {result['result']}")
print(f"총 시도: {result['attempts']}회")
