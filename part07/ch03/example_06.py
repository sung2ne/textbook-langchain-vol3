from typing import Dict
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver


def create_review_workflow():
    """코드 리뷰 워크플로우 생성"""

    # 노드 인스턴스
    coordinator = CoordinatorNode()
    analysis = AnalysisNodes()
    reviewer = ReviewerNode()
    human_review = HumanReviewNode()

    # 그래프 생성
    graph = StateGraph(ReviewState)

    # 노드 추가
    graph.add_node("coordinator", coordinator)
    graph.add_node("code_analysis", analysis.code_analysis_node)
    graph.add_node("security_analysis", analysis.security_analysis_node)
    graph.add_node("documentation", analysis.documentation_node)
    graph.add_node("reviewer", reviewer)
    graph.add_node("human_review", human_review)
    graph.add_node("finalize", finalize_node)

    # 진입점
    graph.set_entry_point("coordinator")

    # 여기서는 흐름을 따라가기 쉽게 세 분석을 순차로 연결한다
    # (한 노드에서 여러 노드로 엣지를 걸면 같은 단계에서 병렬로 돈다. PART 05 Ch 04 팬아웃/팬인)
    graph.add_edge("coordinator", "code_analysis")
    graph.add_edge("code_analysis", "security_analysis")
    graph.add_edge("security_analysis", "documentation")

    # 분석 완료 후 리뷰
    graph.add_edge("documentation", "reviewer")

    # 리뷰어 후 조건 분기
    graph.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "human": "human_review",
            "finalize": "finalize"
        }
    )

    # 휴먼 리뷰 후 최종화
    graph.add_edge("human_review", "finalize")

    # 최종화 후 종료
    graph.add_edge("finalize", END)

    return graph


def route_after_review(state: ReviewState) -> str:
    """리뷰 후 라우팅"""
    if state.get("requires_human_review", False):
        return "human"
    return "finalize"


def finalize_node(state: ReviewState) -> Dict:
    """최종 보고서 생성"""

    score = state.get("overall_score", 0)
    code_analysis = state["code_analysis"]
    security_findings = state["security_findings"]
    documentation = state["documentation"]
    comments = state["reviewer_comments"]

    # 보고서 생성
    report_lines = [
        "# 코드 리뷰 보고서",
        "",
        f"## 전체 점수: {score:.1f}/10",
        "",
        "## 코드 분석",
    ]

    if code_analysis:
        for finding in code_analysis:
            line_info = f"(줄 {finding['line']})" if finding.get("line") else ""
            report_lines.append(f"- [{finding['severity'].upper()}] {finding['message']} {line_info}")
    else:
        report_lines.append("- 문제 없음")

    report_lines.extend([
        "",
        "## 보안 분석",
    ])

    if security_findings:
        for finding in security_findings:
            line_info = f"(줄 {finding['line']})" if finding.get("line") else ""
            report_lines.append(f"- [{finding['severity'].upper()}] {finding['message']} {line_info}")
    else:
        report_lines.append("- 보안 이슈 없음")

    report_lines.extend([
        "",
        "## 문서화 현황",
    ])

    for filename, status in documentation.items():
        report_lines.append(f"- {filename}: {status}")

    report_lines.extend([
        "",
        "## 리뷰 코멘트",
    ])

    for comment in comments:
        report_lines.append(f"- {comment}")

    final_report = "\n".join(report_lines)

    return {
        "final_report": final_report,
        "phase": ReviewPhase.COMPLETED
    }
