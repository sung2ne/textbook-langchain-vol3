from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Literal
from operator import add


class SupervisorState(TypedDict):
    task: str
    current_worker: str
    worker_outputs: Annotated[List[str], add]
    final_result: str


# 슈퍼바이저: 작업 배분
def supervisor(state: SupervisorState) -> dict:
    """작업을 분석하고 적절한 워커 선택"""
    task = state["task"].lower()

    if "검색" in task or "찾아" in task:
        return {"current_worker": "researcher"}
    elif "코드" in task or "프로그램" in task:
        return {"current_worker": "coder"}
    elif "작성" in task or "글" in task:
        return {"current_worker": "writer"}
    else:
        return {"current_worker": "general"}


# 워커들
def researcher(state: SupervisorState) -> dict:
    return {"worker_outputs": [f"[연구] '{state['task']}' 조사 완료"]}


def coder(state: SupervisorState) -> dict:
    return {"worker_outputs": [f"[코딩] '{state['task']}' 구현 완료"]}


def writer(state: SupervisorState) -> dict:
    return {"worker_outputs": [f"[작성] '{state['task']}' 문서화 완료"]}


def general(state: SupervisorState) -> dict:
    return {"worker_outputs": [f"[일반] '{state['task']}' 처리 완료"]}


# 결과 취합
def aggregator(state: SupervisorState) -> dict:
    return {"final_result": "\n".join(state["worker_outputs"])}


# 라우팅
def route_to_worker(state: SupervisorState) -> str:
    return state["current_worker"]


# 그래프 구성
graph = StateGraph(SupervisorState)

graph.add_node("supervisor", supervisor)
graph.add_node("researcher", researcher)
graph.add_node("coder", coder)
graph.add_node("writer", writer)
graph.add_node("general", general)
graph.add_node("aggregator", aggregator)

graph.set_entry_point("supervisor")

graph.add_conditional_edges(
    "supervisor",
    route_to_worker,
    {
        "researcher": "researcher",
        "coder": "coder",
        "writer": "writer",
        "general": "general"
    }
)

# 모든 워커는 결과 취합으로
for worker in ["researcher", "coder", "writer", "general"]:
    graph.add_edge(worker, "aggregator")

graph.add_edge("aggregator", END)

app = graph.compile()

# 테스트
tasks = [
    "Python 정렬 알고리즘 코드 작성",
    "LangChain 최신 기능 검색",
    "프로젝트 README 작성",
    "오늘 날씨 알려줘"
]

for task in tasks:
    result = app.invoke({
        "task": task,
        "current_worker": "",
        "worker_outputs": [],
        "final_result": ""
    })
    print(f"작업: {task}")
    print(f"결과: {result['final_result']}\n")
