from langgraph.graph import StateGraph, END
from langchain_core.tools import tool
from typing import TypedDict, List, Annotated
from operator import add


# 도구 정의
@tool
def search_web(query: str) -> str:
    """웹 검색"""
    return f"검색 결과: '{query}'에 대한 정보"


@tool
def run_code(code: str) -> str:
    """코드 실행"""
    return f"실행 결과: {code}"


@tool
def analyze_data(data: str) -> str:
    """데이터 분석"""
    return f"분석 결과: {data}"


class ToolWorkerState(TypedDict):
    task: str
    selected_worker: str
    tool_results: Annotated[List[str], add]
    final_output: str


def supervisor(state: ToolWorkerState) -> dict:
    task = state["task"].lower()

    if "검색" in task:
        return {"selected_worker": "search_worker"}
    elif "코드" in task or "실행" in task:
        return {"selected_worker": "code_worker"}
    elif "분석" in task:
        return {"selected_worker": "data_worker"}

    return {"selected_worker": "general_worker"}


def search_worker(state: ToolWorkerState) -> dict:
    """검색 도구를 사용하는 워커"""
    result = search_web.invoke({"query": state["task"]})
    return {"tool_results": [result]}


def code_worker(state: ToolWorkerState) -> dict:
    """코드 실행 도구를 사용하는 워커"""
    result = run_code.invoke({"code": state["task"]})
    return {"tool_results": [result]}


def data_worker(state: ToolWorkerState) -> dict:
    """분석 도구를 사용하는 워커"""
    result = analyze_data.invoke({"data": state["task"]})
    return {"tool_results": [result]}


def general_worker(state: ToolWorkerState) -> dict:
    return {"tool_results": [f"일반 처리: {state['task']}"]}


def aggregate(state: ToolWorkerState) -> dict:
    return {"final_output": "\n".join(state["tool_results"])}


def route_worker(state: ToolWorkerState) -> str:
    return state["selected_worker"]


graph = StateGraph(ToolWorkerState)

graph.add_node("supervisor", supervisor)
graph.add_node("search_worker", search_worker)
graph.add_node("code_worker", code_worker)
graph.add_node("data_worker", data_worker)
graph.add_node("general_worker", general_worker)
graph.add_node("aggregate", aggregate)

graph.set_entry_point("supervisor")

graph.add_conditional_edges(
    "supervisor",
    route_worker,
    {
        "search_worker": "search_worker",
        "code_worker": "code_worker",
        "data_worker": "data_worker",
        "general_worker": "general_worker"
    }
)

for worker in ["search_worker", "code_worker", "data_worker", "general_worker"]:
    graph.add_edge(worker, "aggregate")

graph.add_edge("aggregate", END)

app = graph.compile()

# 테스트
result = app.invoke({
    "task": "Python 정렬 알고리즘 검색",
    "selected_worker": "",
    "tool_results": [],
    "final_output": ""
})

print(result["final_output"])
