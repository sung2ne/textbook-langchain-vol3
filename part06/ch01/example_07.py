from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List, Annotated, Optional, Literal
from operator import add
from datetime import datetime


class TeamState(TypedDict):
    # 입력
    project: str
    requirements: List[str]

    # 팀 상태
    current_phase: str
    assigned_worker: str

    # 작업 결과
    research_output: str
    design_output: str
    code_output: str
    review_output: str

    # 히스토리
    activity_log: Annotated[List[str], add]

    # 최종 결과
    final_deliverable: str
    status: str


def log_activity(worker: str, action: str) -> str:
    timestamp = datetime.now().strftime("%H:%M:%S")
    return f"[{timestamp}] {worker}: {action}"


def project_manager(state: TeamState) -> dict:
    """프로젝트 매니저: 작업 배분"""
    phase = state["current_phase"]

    phase_sequence = {
        "start": "research",
        "research": "design",
        "design": "development",
        "development": "review",
        "review": "complete"
    }

    next_phase = phase_sequence.get(phase, "complete")

    return {
        "current_phase": next_phase,
        "activity_log": [log_activity("PM", f"{next_phase} 단계 시작")]
    }


def researcher(state: TeamState) -> dict:
    """연구원: 요구사항 분석"""
    reqs = state["requirements"]
    output = f"요구사항 분석 완료: {len(reqs)}개 항목 검토"

    return {
        "research_output": output,
        "activity_log": [log_activity("연구원", output)]
    }


def designer(state: TeamState) -> dict:
    """설계자: 아키텍처 설계"""
    output = f"설계 완료: {state['project']} 아키텍처 정의"

    return {
        "design_output": output,
        "activity_log": [log_activity("설계자", output)]
    }


def developer(state: TeamState) -> dict:
    """개발자: 구현"""
    output = f"구현 완료: {state['project']} 핵심 기능 개발"

    return {
        "code_output": output,
        "activity_log": [log_activity("개발자", output)]
    }


def reviewer(state: TeamState) -> dict:
    """리뷰어: 품질 검토"""
    output = "코드 리뷰 완료: 승인"

    return {
        "review_output": output,
        "activity_log": [log_activity("리뷰어", output)]
    }


def finalize_project(state: TeamState) -> dict:
    """프로젝트 완료"""
    deliverable = f"""
프로젝트: {state['project']}
---
연구: {state['research_output']}
설계: {state['design_output']}
개발: {state['code_output']}
리뷰: {state['review_output']}
"""
    return {
        "final_deliverable": deliverable.strip(),
        "status": "완료",
        "activity_log": [log_activity("PM", "프로젝트 완료")]
    }


def route_phase(state: TeamState) -> str:
    phase = state["current_phase"]
    routes = {
        "research": "researcher",
        "design": "designer",
        "development": "developer",
        "review": "reviewer",
        "complete": "finalize"
    }
    return routes.get(phase, "finalize")


graph = StateGraph(TeamState)

# 노드 추가
graph.add_node("pm", project_manager)
graph.add_node("researcher", researcher)
graph.add_node("designer", designer)
graph.add_node("developer", developer)
graph.add_node("reviewer", reviewer)
graph.add_node("finalize", finalize_project)

# 진입점
graph.set_entry_point("pm")

# PM → 워커 라우팅
graph.add_conditional_edges(
    "pm",
    route_phase,
    {
        "researcher": "researcher",
        "designer": "designer",
        "developer": "developer",
        "reviewer": "reviewer",
        "finalize": "finalize"
    }
)

# 워커 → PM (다음 단계 결정)
for worker in ["researcher", "designer", "developer", "reviewer"]:
    graph.add_edge(worker, "pm")

graph.add_edge("finalize", END)

memory = MemorySaver()
app = graph.compile(checkpointer=memory)

# 프로젝트 실행
config = {"configurable": {"thread_id": "project-001"}}

result = app.invoke({
    "project": "AI 챗봇 개발",
    "requirements": ["대화 기능", "검색 연동", "히스토리 저장"],
    "current_phase": "start",
    "assigned_worker": "",
    "research_output": "",
    "design_output": "",
    "code_output": "",
    "review_output": "",
    "activity_log": [log_activity("시스템", "프로젝트 시작")],
    "final_deliverable": "",
    "status": "진행 중"
}, config)

print("=== 프로젝트 결과 ===")
print(result["final_deliverable"])
print(f"\n상태: {result['status']}")
print("\n=== 활동 로그 ===")
for log in result["activity_log"]:
    print(f"  {log}")
