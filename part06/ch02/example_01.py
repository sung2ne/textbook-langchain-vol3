from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated, Literal
from operator import add


class HierarchyState(TypedDict):
    task: str
    department: str
    worker: str
    results: Annotated[List[str], add]
    final_output: str


# 최고 관리자
def ceo(state: HierarchyState) -> dict:
    """최고 관리자: 부서 배분"""
    task = state["task"].lower()

    if "기술" in task or "개발" in task or "코드" in task or "서버" in task:
        return {"department": "tech", "results": ["CEO: 기술부서로 배정"]}
    elif "마케팅" in task or "홍보" in task or "광고" in task:
        return {"department": "marketing", "results": ["CEO: 마케팅부서로 배정"]}
    elif "재무" in task or "예산" in task or "비용" in task:
        return {"department": "finance", "results": ["CEO: 재무부서로 배정"]}
    else:
        return {"department": "operations", "results": ["CEO: 운영부서로 배정"]}


# 부서장들
def tech_manager(state: HierarchyState) -> dict:
    """기술부서장: 실무자 배분"""
    task = state["task"].lower()

    if "프론트" in task or "ui" in task:
        return {"worker": "frontend", "results": ["기술부서장: 프론트엔드 팀으로"]}
    elif "백엔드" in task or "서버" in task or "api" in task:
        return {"worker": "backend", "results": ["기술부서장: 백엔드 팀으로"]}
    else:
        return {"worker": "fullstack", "results": ["기술부서장: 풀스택 팀으로"]}


def marketing_manager(state: HierarchyState) -> dict:
    """마케팅부서장"""
    task = state["task"].lower()

    if "sns" in task or "소셜" in task:
        return {"worker": "social", "results": ["마케팅부서장: 소셜미디어 팀으로"]}
    else:
        return {"worker": "content", "results": ["마케팅부서장: 콘텐츠 팀으로"]}


def finance_manager(state: HierarchyState) -> dict:
    """재무부서장"""
    return {"worker": "accounting", "results": ["재무부서장: 회계 팀으로"]}


def operations_manager(state: HierarchyState) -> dict:
    """운영부서장"""
    return {"worker": "general", "results": ["운영부서장: 일반 업무 팀으로"]}


# 실무자들
def frontend_worker(state: HierarchyState) -> dict:
    return {"results": [f"프론트엔드: '{state['task']}' 완료"]}


def backend_worker(state: HierarchyState) -> dict:
    return {"results": [f"백엔드: '{state['task']}' 완료"]}


def fullstack_worker(state: HierarchyState) -> dict:
    return {"results": [f"풀스택: '{state['task']}' 완료"]}


def social_worker(state: HierarchyState) -> dict:
    return {"results": [f"소셜미디어: '{state['task']}' 완료"]}


def content_worker(state: HierarchyState) -> dict:
    return {"results": [f"콘텐츠: '{state['task']}' 완료"]}


def accounting_worker(state: HierarchyState) -> dict:
    return {"results": [f"회계: '{state['task']}' 완료"]}


def general_worker(state: HierarchyState) -> dict:
    return {"results": [f"일반: '{state['task']}' 완료"]}


def summarize(state: HierarchyState) -> dict:
    return {"final_output": " → ".join(state["results"])}


# 라우팅
def route_department(state: HierarchyState) -> str:
    return state["department"]


def route_worker(state: HierarchyState) -> str:
    return state["worker"]


# 그래프 구성
graph = StateGraph(HierarchyState)

# 계층 1: CEO
graph.add_node("ceo", ceo)

# 계층 2: 부서장
graph.add_node("tech", tech_manager)
graph.add_node("marketing", marketing_manager)
graph.add_node("finance", finance_manager)
graph.add_node("operations", operations_manager)

# 계층 3: 실무자
graph.add_node("frontend", frontend_worker)
graph.add_node("backend", backend_worker)
graph.add_node("fullstack", fullstack_worker)
graph.add_node("social", social_worker)
graph.add_node("content", content_worker)
graph.add_node("accounting", accounting_worker)
graph.add_node("general", general_worker)

# 집계
graph.add_node("summarize", summarize)

# 연결
graph.set_entry_point("ceo")

# CEO → 부서장
graph.add_conditional_edges(
    "ceo",
    route_department,
    {
        "tech": "tech",
        "marketing": "marketing",
        "finance": "finance",
        "operations": "operations"
    }
)

# 기술부서장 → 실무자
graph.add_conditional_edges(
    "tech",
    route_worker,
    {
        "frontend": "frontend",
        "backend": "backend",
        "fullstack": "fullstack"
    }
)

# 마케팅부서장 → 실무자
graph.add_conditional_edges(
    "marketing",
    route_worker,
    {"social": "social", "content": "content"}
)

# 재무부서장 → 실무자
graph.add_edge("finance", "accounting")

# 운영부서장 → 실무자
graph.add_edge("operations", "general")

# 모든 실무자 → 집계
for worker in ["frontend", "backend", "fullstack", "social", "content", "accounting", "general"]:
    graph.add_edge(worker, "summarize")

graph.add_edge("summarize", END)

app = graph.compile()

# 테스트
tasks = [
    "신규 웹사이트 UI 개발",
    "REST API 서버 구축",
    "SNS 마케팅 캠페인",
    "분기 예산 보고서 작성"
]

for task in tasks:
    result = app.invoke({
        "task": task,
        "department": "",
        "worker": "",
        "results": [],
        "final_output": ""
    })
    print(f"작업: {task}")
    print(f"경로: {result['final_output']}\n")
