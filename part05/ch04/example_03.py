from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, Literal


class State(TypedDict):
    query: str
    result: Optional[str]
    error: Optional[str]
    fallback_used: bool


def primary_handler(state: State) -> dict:
    """주요 처리기"""
    try:
        # 30% 확률로 실패 시뮬레이션
        import random
        if random.random() < 0.3:
            raise Exception("Primary handler failed")

        return {"result": f"Primary: {state['query']}", "error": None}
    except Exception as e:
        return {"error": str(e)}


def fallback_handler(state: State) -> dict:
    """폴백 처리기"""
    return {
        "result": f"Fallback: {state['query']}",
        "error": None,
        "fallback_used": True
    }


def check_error(state: State) -> Literal["success", "fallback"]:
    if state.get("error"):
        return "fallback"
    return "success"


graph = StateGraph(State)

graph.add_node("primary", primary_handler)
graph.add_node("fallback", fallback_handler)

graph.set_entry_point("primary")

graph.add_conditional_edges(
    "primary",
    check_error,
    {"success": END, "fallback": "fallback"}
)

graph.add_edge("fallback", END)

app = graph.compile()

# 여러 번 실행해서 폴백 확인
for i in range(5):
    result = app.invoke({
        "query": f"query_{i}",
        "result": None,
        "error": None,
        "fallback_used": False
    })
    print(f"결과: {result['result']}, 폴백: {result['fallback_used']}")
