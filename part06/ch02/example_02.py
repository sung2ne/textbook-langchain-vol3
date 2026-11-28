from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Dict, Any
from operator import add


class DynamicHierarchyState(TypedDict):
    task: str
    hierarchy: List[Dict[str, Any]]  # 계층 구조
    current_level: int
    path: Annotated[List[str], add]
    result: str


def create_hierarchy() -> List[Dict[str, Any]]:
    """계층 구조 정의"""
    return [
        {
            "level": 0,
            "name": "CEO",
            "routes": {
                "기술": "CTO",
                "인프라": "CTO",
                "비즈니스": "COO",
                "default": "COO"
            }
        },
        {
            "level": 1,
            "name": "CTO",
            "routes": {
                "개발": "개발팀장",
                "인프라": "인프라팀장",
                "default": "개발팀장"
            }
        },
        {
            "level": 1,
            "name": "COO",
            "routes": {
                "영업": "영업팀장",
                "지원": "지원팀장",
                "default": "지원팀장"
            }
        },
        {
            "level": 2,
            "name": "개발팀장",
            "routes": None  # 말단
        },
        {
            "level": 2,
            "name": "인프라팀장",
            "routes": None
        },
        {
            "level": 2,
            "name": "영업팀장",
            "routes": None
        },
        {
            "level": 2,
            "name": "지원팀장",
            "routes": None
        }
    ]


def find_node(hierarchy: List[Dict], name: str) -> Dict:
    for node in hierarchy:
        if node["name"] == name:
            return node
    return None


def get_next_node(hierarchy: List[Dict], current: str, task: str) -> str:
    """다음 노드 결정"""
    node = find_node(hierarchy, current)
    if not node or not node["routes"]:
        return None

    routes = node["routes"]
    for keyword, next_node in routes.items():
        if keyword != "default" and keyword in task:
            return next_node

    return routes.get("default")


def process_level(state: DynamicHierarchyState) -> dict:
    """현재 레벨 처리"""
    level = state["current_level"]
    path = state["path"]
    hierarchy = state["hierarchy"]

    if not path:
        # 시작: CEO부터
        return {
            "path": ["CEO"],
            "current_level": 0
        }

    current = path[-1]
    next_node = get_next_node(hierarchy, current, state["task"])

    if next_node:
        return {
            "path": [next_node],
            "current_level": level + 1
        }

    # 말단 도달
    return {
        "result": f"'{state['task']}' → {' → '.join(path)} 처리 완료",
        "current_level": -1  # 종료 표시
    }


def check_completion(state: DynamicHierarchyState):
    if state["current_level"] == -1:
        return "done"
    return "continue"


graph = StateGraph(DynamicHierarchyState)

graph.add_node("process", process_level)

graph.set_entry_point("process")

graph.add_conditional_edges(
    "process",
    check_completion,
    {"continue": "process", "done": END}
)

app = graph.compile()

# 테스트
hierarchy = create_hierarchy()

tasks = ["기술 개발 요청", "인프라 구축", "영업 지원 요청"]

for task in tasks:
    result = app.invoke({
        "task": task,
        "hierarchy": hierarchy,
        "current_level": 0,
        "path": [],
        "result": ""
    })
    print(f"작업: {task}")
    print(f"경로: {' → '.join(result['path'])}")
    print(f"결과: {result['result']}\n")
