from typing import TypedDict, List, Annotated, Optional, Dict, Any
from operator import add
from enum import Enum


class ReviewPhase(str, Enum):
    """리뷰 단계"""
    INIT = "init"
    ANALYZING = "analyzing"
    REVIEWING = "reviewing"
    HUMAN_REVIEW = "human_review"
    FINALIZING = "finalizing"
    COMPLETED = "completed"


class CodeFile(TypedDict):
    """코드 파일"""
    filename: str
    content: str
    language: str


class Finding(TypedDict):
    """발견 사항"""
    category: str
    severity: str  # info, warning, error
    message: str
    line: Optional[int]
    suggestion: Optional[str]


class ReviewState(TypedDict):
    """리뷰 상태"""
    # 입력
    code_files: List[CodeFile]
    review_request: str

    # 진행 상태
    phase: ReviewPhase

    # 분석 결과 (Annotated로 누적)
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
