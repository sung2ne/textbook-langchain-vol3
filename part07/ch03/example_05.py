class HumanReviewNode:
    """사람의 검토를 받는 노드"""

    def __call__(self, state: ReviewState) -> Dict:
        """휴먼 리뷰 처리"""

        # 실제로는 외부 시스템에서 피드백을 받음
        # 여기서는 상태만 업데이트

        feedback = state.get("human_feedback")

        comments = []
        if feedback:
            comments.append(f"[사람 리뷰] {feedback}")
        else:
            comments.append("[사람 리뷰] 리뷰 대기 중...")

        return {
            "reviewer_comments": comments,
            "phase": ReviewPhase.FINALIZING
        }


human_review = HumanReviewNode()
