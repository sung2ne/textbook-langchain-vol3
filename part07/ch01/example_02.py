from typing import TypedDict, List, Annotated, Optional, Dict, Any
from operator import add


class CodeFile(TypedDict):
    """코드 파일"""
    filename: str
    content: str
    language: str


class AnalysisResult(TypedDict):
    """분석 결과"""
    agent: str
    category: str
    findings: List[str]
    severity: str  # info, warning, error
    suggestions: List[str]


class ReviewState(TypedDict):
    """전체 리뷰 상태"""
    # 입력
    code_files: List[CodeFile]
    review_request: str

    # 진행 상태
    current_phase: str
    current_agent: str

    # 각 에이전트 결과
    analysis_results: Annotated[List[AnalysisResult], add]
    security_results: Annotated[List[AnalysisResult], add]
    documentation: Dict[str, str]

    # 검토
    reviewer_comments: Annotated[List[str], add]
    human_feedback: Optional[str]
    requires_human_review: bool

    # 최종 결과
    final_report: Optional[str]
    overall_score: Optional[float]
    status: str  # pending, in_progress, review, completed
