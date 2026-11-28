import os
from typing import Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from state import ReviewState, ReviewPhase


class ReviewerNode:
    """분석 결과를 종합하고 점수를 매기는 노드"""

    def __init__(self, model_name: str = os.getenv("OPENAI_MODEL", "gpt-6-luna")):
        self.llm = ChatOpenAI(model=model_name)

    def __call__(self, state: ReviewState) -> Dict:
        """분석 결과 종합 및 점수 산정"""

        code_analysis = state["code_analysis"]
        security_findings = state["security_findings"]
        documentation = state["documentation"]

        # 심각도별 카운트
        error_count = sum(1 for f in code_analysis + security_findings if f["severity"] == "error")
        warning_count = sum(1 for f in code_analysis + security_findings if f["severity"] == "warning")
        info_count = sum(1 for f in code_analysis + security_findings if f["severity"] == "info")

        # 점수 계산 (10점 만점)
        score = 10.0
        score -= error_count * 2.0  # 에러당 -2점
        score -= warning_count * 0.5  # 경고당 -0.5점
        score -= info_count * 0.1  # 정보당 -0.1점
        score = max(0.0, min(10.0, score))  # 0-10 범위로 제한

        # 리뷰 코멘트 생성
        comments = []

        if error_count > 0:
            comments.append(f"[리뷰어] 심각한 문제 {error_count}개 발견 - 수정 필요")

        if warning_count > 0:
            comments.append(f"[리뷰어] 경고 {warning_count}개 - 검토 권장")

        # 문서화 현황 코멘트
        for filename, doc_status in documentation.items():
            comments.append(f"[리뷰어] {filename}: {doc_status}")

        # LLM으로 종합 의견 생성
        findings_summary = f"""
코드 분석 결과: {len(code_analysis)}개 발견
보안 분석 결과: {len(security_findings)}개 발견
에러: {error_count}, 경고: {warning_count}, 정보: {info_count}
점수: {score:.1f}/10
"""

        messages = [
            SystemMessage(content="코드 리뷰 결과를 2-3문장으로 요약해주세요."),
            HumanMessage(content=findings_summary)
        ]

        summary = self.llm.invoke(messages)
        comments.append(f"[리뷰어 요약] {summary.content}")

        # 휴먼 리뷰 필요 여부 결정
        needs_human = state.get("requires_human_review", False) or score < 7.0

        return {
            "overall_score": score,
            "reviewer_comments": comments,
            "requires_human_review": needs_human,
            "phase": ReviewPhase.HUMAN_REVIEW if needs_human else ReviewPhase.FINALIZING
        }
