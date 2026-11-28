from typing import TypedDict, List, Dict


class ContentState(TypedDict):
    topic: str
    research: List[str]
    outline: List[str]
    draft: str
    final_content: str
    seo_keywords: List[str]
    images: List[str]
    platform_versions: Dict[str, str]


def research_topic(state: ContentState) -> dict:
    """주제 리서치"""
    pass


def create_outline(state: ContentState) -> dict:
    """아웃라인 생성"""
    pass


def write_draft(state: ContentState) -> dict:
    """초안 작성"""
    pass


def optimize_seo(state: ContentState) -> dict:
    """SEO 최적화"""
    pass


def format_for_platforms(state: ContentState) -> dict:
    """플랫폼별 포맷팅"""
    # 블로그, X(트위터), 링크드인 등
    pass
