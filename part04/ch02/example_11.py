from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional


class ErrorState(TypedDict):
    input_value: int
    result: Optional[int]
    error: Optional[str]


def risky_operation(state: ErrorState) -> ErrorState:
    """오류가 발생할 수 있는 작업"""
    try:
        if state["input_value"] < 0:
            raise ValueError("음수는 처리할 수 없습니다")

        result = state["input_value"] * 2
        return {"result": result, "error": None}

    except Exception as e:
        return {"result": None, "error": str(e)}


def handle_error(state: ErrorState) -> ErrorState:
    """에러 처리"""
    return {"result": 0, "error": f"처리됨: {state['error']}"}


def should_handle_error(state: ErrorState):
    """에러 발생 여부 확인"""
    if state.get("error"):
        return "error_handler"
    return "end"


graph = StateGraph(ErrorState)

graph.add_node("process", risky_operation)
graph.add_node("error_handler", handle_error)

graph.set_entry_point("process")

graph.add_conditional_edges(
    "process",
    should_handle_error,
    {
        "error_handler": "error_handler",
        "end": END
    }
)

graph.add_edge("error_handler", END)

app = graph.compile()

# 정상 케이스
print(app.invoke({"input_value": 10, "result": None, "error": None}))
# {'input_value': 10, 'result': 20, 'error': None}

# 에러 케이스
print(app.invoke({"input_value": -5, "result": None, "error": None}))
# {'input_value': -5, 'result': 0, 'error': '처리됨: 음수는 처리할 수 없습니다'}
