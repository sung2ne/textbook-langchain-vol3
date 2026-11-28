# 기본 구조
from typing import TypedDict, List


class ResearchState(TypedDict):
    query: str
    papers: List[dict]
    summaries: List[str]
    citations: List[str]
    recommendations: List[dict]


def search_papers(state: ResearchState) -> dict:
    """논문 검색"""
    # arXiv API 호출
    pass


def summarize_papers(state: ResearchState) -> dict:
    """논문 요약"""
    # LLM으로 요약
    pass


def generate_citations(state: ResearchState) -> dict:
    """인용 생성"""
    # 형식에 맞게 인용 생성
    pass
