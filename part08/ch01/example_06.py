from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional


class RecoveryState(TypedDict):
    """복구 상태"""
    task: str
    result: Optional[str]
    error: Optional[str]
    retry_count: int
    recovered: bool


def create_recovery_workflow():
    """에러 복구 워크플로우"""

    def execute_task(state: RecoveryState) -> dict:
        """작업 실행"""
        try:
            # 실제 작업 실행
            result = "작업 완료"
            return {"result": result, "error": None}
        except Exception as e:
            return {"error": str(e), "retry_count": state["retry_count"] + 1}

    def check_error(state: RecoveryState) -> str:
        """에러 확인"""
        if state.get("error") is None:
            return "success"
        if state["retry_count"] < 3:
            return "retry"
        return "fallback"

    def retry_task(state: RecoveryState) -> dict:
        """재시도"""
        time.sleep(2 ** state["retry_count"])  # 백오프
        return {}

    def fallback_task(state: RecoveryState) -> dict:
        """폴백 처리"""
        return {
            "result": "폴백 응답",
            "recovered": True
        }

    def success_task(state: RecoveryState) -> dict:
        """성공 처리"""
        return {"recovered": False}

    # 그래프 구성
    graph = StateGraph(RecoveryState)

    graph.add_node("execute", execute_task)
    graph.add_node("retry", retry_task)
    graph.add_node("fallback", fallback_task)
    graph.add_node("success", success_task)

    graph.set_entry_point("execute")

    graph.add_conditional_edges(
        "execute",
        check_error,
        {"success": "success", "retry": "retry", "fallback": "fallback"}
    )

    graph.add_edge("retry", "execute")
    graph.add_edge("fallback", END)
    graph.add_edge("success", END)

    return graph.compile()


# 복구 워크플로우 실행
# app = create_recovery_workflow()
# result = app.invoke({
#     "task": "데이터 처리",
#     "result": None,
#     "error": None,
#     "retry_count": 0,
#     "recovered": False
# })
