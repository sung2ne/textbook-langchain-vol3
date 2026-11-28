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


def general(state: SupervisorState) -> dict:
    """그 밖의 작업 담당"""
    return {"results": ["일반 처리 완료"]}


# 그래프 구성 (import는 위 LangGraph 블록을 이어 쓴다)
graph = StateGraph(SupervisorState)
graph.add_node("supervisor", supervisor)
graph.add_node("researcher", researcher)
graph.add_node("coder", coder)
graph.add_node("general", general)

graph.set_entry_point("supervisor")
graph.add_conditional_edges(
    "supervisor",
    lambda s: s["current_worker"],
    {"researcher": "researcher", "coder": "coder", "general": "general"}
)
for worker in ["researcher", "coder", "general"]:
    graph.add_edge(worker, END)

app = graph.compile()
result = app.invoke({"task": "자료 검색", "current_worker": "", "results": []})
print(result["results"])  # ['연구 완료']
