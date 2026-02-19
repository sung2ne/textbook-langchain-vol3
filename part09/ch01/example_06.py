# 슈퍼바이저 패턴
class SupervisorState(TypedDict):
    task: str
    current_worker: str
    results: Annotated[list, add]


def supervisor(state: SupervisorState) -> dict:
    """작업 분배"""
    task = state["task"].lower()

    if "검색" in task:
        return {"current_worker": "researcher"}
    elif "코드" in task:
        return {"current_worker": "coder"}
    return {"current_worker": "general"}


def researcher(state: SupervisorState) -> dict:
    """연구 담당"""
    return {"results": ["연구 완료"]}


def coder(state: SupervisorState) -> dict:
    """코딩 담당"""
    return {"results": ["코드 작성 완료"]}


# 그래프 구성
graph = StateGraph(SupervisorState)
graph.add_node("supervisor", supervisor)
graph.add_node("researcher", researcher)
graph.add_node("coder", coder)

graph.set_entry_point("supervisor")
graph.add_conditional_edges(
    "supervisor",
    lambda s: s["current_worker"],
    {"researcher": "researcher", "coder": "coder"}
)
