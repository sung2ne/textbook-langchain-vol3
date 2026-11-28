from typing import TypedDict, List


class CustomerServiceState(TypedDict):
    conversation: List[dict]
    intent: str
    assigned_agent: str
    resolved: bool
    escalation_needed: bool


def classify_intent(state: CustomerServiceState) -> dict:
    """의도 분류"""
    # LLM으로 의도 파악
    # FAQ, 기술지원, 불만, 기타
    pass


def faq_agent(state: CustomerServiceState) -> dict:
    """FAQ 처리"""
    # 벡터 DB에서 유사 질문 검색
    # 답변 생성
    pass


def tech_support_agent(state: CustomerServiceState) -> dict:
    """기술지원 처리"""
    # 문제 진단
    # 해결책 제시
    pass


def escalate(state: CustomerServiceState) -> dict:
    """에스컬레이션"""
    # 담당자에게 연결
    pass
