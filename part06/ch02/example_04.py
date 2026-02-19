from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Annotated
from operator import add


class ParallelHierarchyState(TypedDict):
    project: str
    tech_result: str
    business_result: str
    legal_result: str
    all_results: Annotated[List[str], add]
    final_decision: str


def project_lead(state: ParallelHierarchyState) -> dict:
    """프로젝트 리더: 병렬 검토 시작"""
    return {"all_results": [f"프로젝트 '{state['project']}' 검토 시작"]}


def tech_review(state: ParallelHierarchyState) -> dict:
    """기술 검토"""
    return {
        "tech_result": "기술적으로 실현 가능",
        "all_results": ["기술팀: 검토 완료"]
    }


def business_review(state: ParallelHierarchyState) -> dict:
    """비즈니스 검토"""
    return {
        "business_result": "사업성 있음",
        "all_results": ["사업팀: 검토 완료"]
    }


def legal_review(state: ParallelHierarchyState) -> dict:
    """법무 검토"""
    return {
        "legal_result": "법적 문제 없음",
        "all_results": ["법무팀: 검토 완료"]
    }


def final_decision(state: ParallelHierarchyState) -> dict:
    """최종 결정"""
    results = [
        state["tech_result"],
        state["business_result"],
        state["legal_result"]
    ]

    if all(r for r in results):
        decision = "승인: 모든 검토 통과"
    else:
        decision = "보류: 추가 검토 필요"

    return {
        "final_decision": decision,
        "all_results": [f"최종 결정: {decision}"]
    }


graph = StateGraph(ParallelHierarchyState)

graph.add_node("lead", project_lead)
graph.add_node("tech", tech_review)
graph.add_node("business", business_review)
graph.add_node("legal", legal_review)
graph.add_node("decision", final_decision)

graph.set_entry_point("lead")

# 병렬 분기
graph.add_edge("lead", "tech")
graph.add_edge("lead", "business")
graph.add_edge("lead", "legal")

# 합류
graph.add_edge("tech", "decision")
graph.add_edge("business", "decision")
graph.add_edge("legal", "decision")

graph.add_edge("decision", END)

app = graph.compile()

result = app.invoke({
    "project": "AI 챗봇 서비스",
    "tech_result": "",
    "business_result": "",
    "legal_result": "",
    "all_results": [],
    "final_decision": ""
})

print(f"프로젝트: {result['project']}")
print(f"기술: {result['tech_result']}")
print(f"사업: {result['business_result']}")
print(f"법무: {result['legal_result']}")
print(f"결정: {result['final_decision']}")
