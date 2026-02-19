from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict, Any
from operator import add


class DynamicState(TypedDict):
    task: str
    subtasks: List[Dict[str, Any]]
    current_subtask_index: int
    results: Annotated[List[str], add]
    final_output: str


def task_decomposer(state: DynamicState) -> dict:
    """작업을 하위 작업으로 분해"""
    task = state["task"]

    # 간단한 분해 로직 (실제로는 LLM 사용)
    subtasks = []

    if "보고서" in task:
        subtasks = [
            {"type": "research", "description": "정보 수집"},
            {"type": "analyze", "description": "데이터 분석"},
            {"type": "write", "description": "보고서 작성"}
        ]
    elif "앱" in task or "프로그램" in task:
        subtasks = [
            {"type": "design", "description": "설계"},
            {"type": "code", "description": "구현"},
            {"type": "test", "description": "테스트"}
        ]
    else:
        subtasks = [{"type": "general", "description": task}]

    return {"subtasks": subtasks, "current_subtask_index": 0}


def execute_subtask(state: DynamicState) -> dict:
    """현재 하위 작업 실행"""
    idx = state["current_subtask_index"]
    subtask = state["subtasks"][idx]

    result = f"[{subtask['type']}] {subtask['description']} 완료"

    return {
        "results": [result],
        "current_subtask_index": idx + 1
    }


def check_completion(state: DynamicState):
    if state["current_subtask_index"] >= len(state["subtasks"]):
        return "complete"
    return "continue"


def summarize(state: DynamicState) -> dict:
    return {"final_output": " → ".join(state["results"])}


graph = StateGraph(DynamicState)

graph.add_node("decompose", task_decomposer)
graph.add_node("execute", execute_subtask)
graph.add_node("summarize", summarize)

graph.set_entry_point("decompose")
graph.add_edge("decompose", "execute")

graph.add_conditional_edges(
    "execute",
    check_completion,
    {"continue": "execute", "complete": "summarize"}
)

graph.add_edge("summarize", END)

app = graph.compile()

result = app.invoke({
    "task": "분기 매출 보고서 작성",
    "subtasks": [],
    "current_subtask_index": 0,
    "results": [],
    "final_output": ""
})

print(f"하위 작업: {[s['type'] for s in result['subtasks']]}")
print(f"결과: {result['final_output']}")
