def run_review_with_human(code_files: List[Dict], request: str) -> str:
    """휴먼인더루프 포함 코드 리뷰"""

    graph = create_review_workflow()
    memory = MemorySaver()

    # interrupt_before로 휴먼 리뷰 전 중단
    app = graph.compile(
        checkpointer=memory,
        interrupt_before=["human_review"]
    )

    initial_state = {
        "code_files": code_files,
        "review_request": request,
        "phase": ReviewPhase.INIT,
        "code_analysis": [],
        "security_findings": [],
        "documentation": {},
        "reviewer_comments": [],
        "requires_human_review": False,
        "human_feedback": None,
        "overall_score": None,
        "final_report": None
    }

    config = {"configurable": {"thread_id": "review-human-1"}}

    # 1단계: 휴먼 리뷰 전까지 실행
    result = app.invoke(initial_state, config)

    # 현재 상태 확인
    current_state = app.get_state(config)

    if current_state.next:  # 대기 중인 노드가 있음
        print("=== 휴먼 리뷰 대기 중 ===")
        print(f"현재 점수: {result.get('overall_score', 'N/A')}")
        print(f"보안 이슈: {len(result.get('security_findings', []))}개")

        # 사람의 피드백 받기 (실제로는 UI나 API에서)
        human_feedback = input("피드백을 입력하세요: ")

        # 상태 업데이트
        app.update_state(config, {
            "human_feedback": human_feedback
        })

        # 실행 재개
        result = app.invoke(None, config)

    return result["final_report"]


# 대화형 실행 예시
# report = run_review_with_human(code_files, "보안 검토")
