from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, List, Annotated, Literal
from operator import add
import traceback


class State(TypedDict):
    task: str
    result: Optional[str]
    error: Optional[str]
    error_count: int
    recovery_actions: Annotated[List[str], add]


def risky_operation(state: State) -> dict:
    """위험한 작업"""
    try:
        # 에러 카운트에 따라 다른 동작
        if state["error_count"] == 0:
            raise ValueError("첫 번째 에러: 연결 실패")
        elif state["error_count"] == 1:
            raise TimeoutError("두 번째 에러: 타임아웃")
        else:
            return {"result": "성공!", "error": None}

    except Exception as e:
        return {
            "error": f"{type(e).__name__}: {str(e)}",
            "error_count": state["error_count"] + 1
        }


def recover_connection(state: State) -> dict:
    """연결 복구"""
    return {"recovery_actions": ["연결 재설정"], "error": None}


def recover_timeout(state: State) -> dict:
    """타임아웃 복구"""
    return {"recovery_actions": ["대기 시간 증가"], "error": None}


def handle_unknown_error(state: State) -> dict:
    """알 수 없는 에러 처리"""
    return {
        "result": f"실패: {state['error']}",
        "recovery_actions": ["관리자에게 알림"]
    }


def route_error(state: State) -> Literal["retry", "recover_conn", "recover_timeout", "unknown"]:
    if not state.get("error"):
        return "retry"

    error = state["error"]
    if "ValueError" in error:
        return "recover_conn"
    elif "TimeoutError" in error:
        return "recover_timeout"

    return "unknown"


def check_success(state: State) -> Literal["done", "error"]:
    if state.get("result") and "성공" in state["result"]:
        return "done"
    return "error"


graph = StateGraph(State)

graph.add_node("execute", risky_operation)
graph.add_node("recover_conn", recover_connection)
graph.add_node("recover_timeout", recover_timeout)
graph.add_node("unknown", handle_unknown_error)

graph.set_entry_point("execute")

graph.add_conditional_edges(
    "execute",
    check_success,
    {"done": END, "error": "route"}
)

# 가상의 route 노드 대신 execute 후 직접 라우팅
graph.add_conditional_edges(
    "execute",
    route_error,
    {
        "retry": END,
        "recover_conn": "recover_conn",
        "recover_timeout": "recover_timeout",
        "unknown": "unknown"
    }
)

graph.add_edge("recover_conn", "execute")
graph.add_edge("recover_timeout", "execute")
graph.add_edge("unknown", END)

app = graph.compile()

result = app.invoke({
    "task": "데이터 동기화",
    "result": None,
    "error": None,
    "error_count": 0,
    "recovery_actions": []
})

print(f"결과: {result['result']}")
print(f"복구 액션: {result['recovery_actions']}")
print(f"에러 횟수: {result['error_count']}")
