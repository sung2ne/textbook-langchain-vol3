from langgraph.graph import StateGraph, END
from typing import TypedDict, Literal


class TaskState(TypedDict):
    task_type: str
    priority: str
    data: str
    result: str


def classify(state: TaskState) -> TaskState:
    """작업 분류"""
    return state


def handle_urgent(state: TaskState) -> TaskState:
    return {"result": f"긴급 처리: {state['data']}"}


def handle_normal(state: TaskState) -> TaskState:
    return {"result": f"일반 처리: {state['data']}"}


def handle_low(state: TaskState) -> TaskState:
    return {"result": f"낮은 우선순위: {state['data']}"}


def handle_special(state: TaskState) -> TaskState:
    return {"result": f"특별 처리: {state['data']}"}


def route_task(state: TaskState) -> Literal["urgent", "normal", "low", "special"]:
    """작업 라우팅"""
    # 특별 타입 우선
    if state["task_type"] == "special":
        return "special"

    # 우선순위 기반
    priority = state["priority"]
    if priority == "high":
        return "urgent"
    elif priority == "medium":
        return "normal"
    return "low"


graph = StateGraph(TaskState)

graph.add_node("classify", classify)
graph.add_node("urgent", handle_urgent)
graph.add_node("normal", handle_normal)
graph.add_node("low", handle_low)
graph.add_node("special", handle_special)

graph.set_entry_point("classify")

graph.add_conditional_edges(
    "classify",
    route_task,
    {
        "urgent": "urgent",
        "normal": "normal",
        "low": "low",
        "special": "special"
    }
)

for node in ["urgent", "normal", "low", "special"]:
    graph.add_edge(node, END)

app = graph.compile()

# 테스트
print(app.invoke({"task_type": "normal", "priority": "high", "data": "중요 작업", "result": ""}))
print(app.invoke({"task_type": "special", "priority": "low", "data": "특별 작업", "result": ""}))
