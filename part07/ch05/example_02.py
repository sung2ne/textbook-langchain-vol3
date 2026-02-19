# state.py
from typing import TypedDict, List, Annotated, Optional, Dict
from operator import add
from enum import Enum


class ReviewPhase(str, Enum):
    INIT = "init"
    ANALYZING = "analyzing"
    REVIEWING = "reviewing"
    HUMAN_REVIEW = "human_review"
    FINALIZING = "finalizing"
    COMPLETED = "completed"


class CodeFile(TypedDict):
    filename: str
    content: str
    language: str


class Finding(TypedDict):
    category: str
    severity: str
    message: str
    line: Optional[int]
    suggestion: Optional[str]


class ReviewState(TypedDict):
    # 입력
    code_files: List[CodeFile]
    review_request: str

    # 진행 상태
    phase: ReviewPhase

    # 분석 결과
    code_analysis: Annotated[List[Finding], add]
    security_findings: Annotated[List[Finding], add]
    documentation: Dict[str, str]

    # 리뷰 결과
    reviewer_comments: Annotated[List[str], add]
    requires_human_review: bool
    human_feedback: Optional[str]

    # 최종 결과
    overall_score: Optional[float]
    final_report: Optional[str]


def create_initial_state(
    code_files: List[CodeFile],
    review_request: str
) -> ReviewState:
    """초기 상태 생성"""
    return ReviewState(
        code_files=code_files,
        review_request=review_request,
        phase=ReviewPhase.INIT,
        code_analysis=[],
        security_findings=[],
        documentation={},
        reviewer_comments=[],
        requires_human_review=False,
        human_feedback=None,
        overall_score=None,
        final_report=None
    )
