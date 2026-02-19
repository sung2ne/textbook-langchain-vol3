from typing import TypedDict, List


class UserInfo(TypedDict):
    name: str
    email: str


class TaskInfo(TypedDict):
    id: int
    title: str
    completed: bool


class NestedState(TypedDict):
    user: UserInfo
    tasks: List[TaskInfo]
    current_task_index: int


def add_task(state: NestedState) -> dict:
    """태스크 추가"""
    new_task: TaskInfo = {
        "id": len(state["tasks"]) + 1,
        "title": f"Task {len(state['tasks']) + 1}",
        "completed": False
    }
    return {"tasks": state["tasks"] + [new_task]}


def complete_current_task(state: NestedState) -> dict:
    """현재 태스크 완료"""
    tasks = state["tasks"].copy()
    idx = state["current_task_index"]

    if 0 <= idx < len(tasks):
        tasks[idx] = {**tasks[idx], "completed": True}

    return {"tasks": tasks}
