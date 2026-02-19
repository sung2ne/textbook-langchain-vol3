from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional
import random


class State(TypedDict):
    step: int
    result: Optional[str]
    error: Optional[str]


def risky_step(state: State) -> dict:
    """실패할 수 있는 작업"""
    if random.random() < 0.3:  # 30% 실패
        return {"error": f"Step {state['step']} 실패"}
    return {"step": state["step"] + 1, "result": f"Step {state['step']} 성공"}


def check_error(state: State):
    if state.get("error"):
        return "retry"
    if state["step"] >= 3:
        return "done"
    return "continue"


def retry_handler(state: State) -> dict:
    print(f"재시도: {state['error']}")
    return {"error": None}  # 에러 초기화


graph = StateGraph(State)

graph.add_node("process", risky_step)
graph.add_node("retry", retry_handler)

graph.set_entry_point("process")

graph.add_conditional_edges(
    "process",
    check_error,
    {
        "retry": "retry",
        "continue": "process",
        "done": END
    }
)

graph.add_edge("retry", "process")

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

config = {"configurable": {"thread_id": "recovery-thread"}}

result = app.invoke({"step": 0, "result": None, "error": None}, config)
print(f"최종 결과: {result}")
