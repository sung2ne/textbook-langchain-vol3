from typing import List
from langchain_core.tools import tool


@tool
def analyze_codebase(directory: str) -> str:
    """코드베이스를 분석합니다."""
    # 파일 구조, 클래스/함수 목록
    pass


@tool
def generate_api_docs(file_path: str) -> str:
    """API 문서를 생성합니다."""
    # docstring, 타입 힌트 추출
    pass


@tool
def create_architecture_diagram(modules: List[str]) -> str:
    """아키텍처 다이어그램을 생성합니다."""
    # Mermaid 코드 생성
    pass
