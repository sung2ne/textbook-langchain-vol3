from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Literal
from operator import add


class MultiWorkerState(TypedDict):
    task: str
    required_workers: List[str]
    current_index: int
    results: Annotated[List[str], add]
    final_summary: str


def supervisor(state: MultiWorkerState) -> dict:
    """여러 워커가 필요한 경우 목록 생성"""
    task = state["task"].lower()
    workers = []

    # 복합 작업은 여러 워커 필요
    if "분석" in task and "보고서" in task:
        workers = ["analyst", "writer"]
    elif "검색" in task and "정리" in task:
        workers = ["researcher", "writer"]
    elif "코드" in task and "문서" in task:
        workers = ["coder", "writer"]
    else:
        # 단일 워커
        if "코드" in task:
            workers = ["coder"]
        elif "검색" in task:
            workers = ["researcher"]
        else:
            workers = ["general"]

    return {"required_workers": workers, "current_index": 0}


def get_current_worker(state: MultiWorkerState) -> str:
    """현재 실행할 워커"""
    idx = state["current_index"]
    if idx < len(state["required_workers"]):
        return state["required_workers"][idx]
    return "done"


def researcher(state: MultiWorkerState) -> dict:
    return {
        "results": ["[연구] 정보 수집 완료"],
        "current_index": state["current_index"] + 1
    }


def coder(state: MultiWorkerState) -> dict:
    return {
        "results": ["[코딩] 구현 완료"],
        "current_index": state["current_index"] + 1
    }


def analyst(state: MultiWorkerState) -> dict:
    return {
        "results": ["[분석] 데이터 분석 완료"],
        "current_index": state["current_index"] + 1
    }


def writer(state: MultiWorkerState) -> dict:
    return {
        "results": ["[작성] 문서화 완료"],
        "current_index": state["current_index"] + 1
    }


def general(state: MultiWorkerState) -> dict:
    return {
        "results": ["[일반] 처리 완료"],
        "current_index": state["current_index"] + 1
    }


def summarize(state: MultiWorkerState) -> dict:
    return {"final_summary": " → ".join(state["results"])}


def route_next_worker(state: MultiWorkerState) -> str:
    return get_current_worker(state)


graph = StateGraph(MultiWorkerState)

graph.add_node("supervisor", supervisor)
graph.add_node("researcher", researcher)
graph.add_node("coder", coder)
graph.add_node("analyst", analyst)
graph.add_node("writer", writer)
graph.add_node("general", general)
graph.add_node("summarize", summarize)

graph.set_entry_point("supervisor")

# 슈퍼바이저 → 첫 워커
graph.add_conditional_edges(
    "supervisor",
    route_next_worker,
    {
        "researcher": "researcher",
        "coder": "coder",
        "analyst": "analyst",
        "writer": "writer",
        "general": "general",
        "done": "summarize"
    }
)

# 각 워커 → 다음 워커 또는 요약
for worker in ["researcher", "coder", "analyst", "writer", "general"]:
    graph.add_conditional_edges(
        worker,
        route_next_worker,
        {
            "researcher": "researcher",
            "coder": "coder",
            "analyst": "analyst",
            "writer": "writer",
            "general": "general",
            "done": "summarize"
        }
    )

graph.add_edge("summarize", END)

app = graph.compile()

# 테스트: 복합 작업
result = app.invoke({
    "task": "데이터 분석 후 보고서 작성",
    "required_workers": [],
    "current_index": 0,
    "results": [],
    "final_summary": ""
})

print(f"작업: {result['task']}")
print(f"워커: {result['required_workers']}")
print(f"요약: {result['final_summary']}")
