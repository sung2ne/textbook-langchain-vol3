from typing import TypedDict, List, Annotated, Optional, Dict
from operator import add


class ReviewState(TypedDict):
    code_files: List[Dict]
    review_request: str
    current_phase: str
    analysis_results: Annotated[List[Dict], add]
    security_results: Annotated[List[Dict], add]
    documentation: Dict[str, str]
    reviewer_comments: Annotated[List[str], add]
    requires_human_review: bool
    human_feedback: Optional[str]
    final_report: Optional[str]
    overall_score: Optional[float]
    status: str
