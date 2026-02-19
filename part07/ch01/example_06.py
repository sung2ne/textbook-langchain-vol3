# config.py
from dataclasses import dataclass


@dataclass
class Config:
    model_name: str = "gpt-4o-mini"
    temperature: float = 0
    auto_approve_threshold: float = 8.0
    require_human_for_security: bool = True


# state.py
from typing import TypedDict, List, Annotated, Optional, Dict
from operator import add


class ReviewState(TypedDict):
    code_files: List[Dict]
    review_request: str
    current_phase: str
    analysis_results: Annotated[List[Dict], add]
    security_results: Annotated[List[Dict], add]
    documentation: Dict[str, str]
    final_report: Optional[str]
    overall_score: Optional[float]
    status: str


# tools/__init__.py
from .parser import parse_code
from .analyzer import calculate_complexity, check_code_style
from .security import scan_vulnerabilities
from .docs import generate_docstring


# agents/__init__.py
from .coordinator import CoordinatorAgent
from .analyzer import AnalyzerAgent
from .security import SecurityAgent
from .documenter import DocumenterAgent
from .reviewer import ReviewerAgent


# main.py
from workflow.graph import create_review_workflow
from config import Config


def main():
    config = Config()
    workflow = create_review_workflow(config)
    app = workflow.compile()

    # 테스트 실행
    result = app.invoke({
        "code_files": [{
            "filename": "example.py",
            "content": "def hello(): print('Hello')",
            "language": "python"
        }],
        "review_request": "코드 리뷰 요청",
        "current_phase": "start",
        "analysis_results": [],
        "security_results": [],
        "documentation": {},
        "final_report": None,
        "overall_score": None,
        "status": "pending"
    })

    print(result["final_report"])


if __name__ == "__main__":
    main()
