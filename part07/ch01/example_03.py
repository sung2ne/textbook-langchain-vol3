from langgraph.graph import StateGraph, END


def create_review_workflow():
    """리뷰 워크플로우 생성"""

    graph = StateGraph(ReviewState)

    # 노드 추가 (노드 함수는 아직 없다. 아래 설명 참고)
    graph.add_node("coordinator", coordinator_node)
    graph.add_node("analyzer", analyzer_node)
    graph.add_node("security", security_node)
    graph.add_node("documenter", documenter_node)
    graph.add_node("reviewer", reviewer_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("report", report_node)

    # 진입점
    graph.set_entry_point("coordinator")

    # 코디네이터 → 병렬 분석
    graph.add_edge("coordinator", "analyzer")
    graph.add_edge("coordinator", "security")
    graph.add_edge("coordinator", "documenter")

    # 분석 완료 → 리뷰어
    graph.add_edge("analyzer", "reviewer")
    graph.add_edge("security", "reviewer")
    graph.add_edge("documenter", "reviewer")

    # 리뷰어 → 휴먼 리뷰 또는 보고서
    graph.add_conditional_edges(
        "reviewer",
        check_human_review,
        {"human": "human_review", "auto": "report"}
    )

    graph.add_edge("human_review", "report")
    graph.add_edge("report", END)

    return graph


def check_human_review(state: ReviewState) -> str:
    """휴먼 리뷰 필요 여부"""
    if state.get("requires_human_review", False):
        return "human"
    return "auto"
