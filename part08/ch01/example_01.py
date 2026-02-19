from enum import Enum
from dataclasses import dataclass
from typing import Optional


class ErrorCategory(str, Enum):
    """에러 카테고리"""
    API = "api"           # API 관련 에러
    RATE_LIMIT = "rate_limit"  # 요청 제한
    TIMEOUT = "timeout"   # 타임아웃
    INVALID_INPUT = "invalid_input"  # 잘못된 입력
    MODEL = "model"       # 모델 에러
    NETWORK = "network"   # 네트워크 에러
    INTERNAL = "internal" # 내부 에러


class ErrorSeverity(str, Enum):
    """에러 심각도"""
    LOW = "low"           # 재시도로 해결 가능
    MEDIUM = "medium"     # 대체 처리 필요
    HIGH = "high"         # 즉각 대응 필요
    CRITICAL = "critical" # 서비스 중단 가능성


@dataclass
class AgentError(Exception):
    """에이전트 에러"""
    category: ErrorCategory
    severity: ErrorSeverity
    message: str
    original_error: Optional[Exception] = None
    retry_after: Optional[int] = None  # 초 단위

    def __str__(self):
        return f"[{self.category.value}] {self.message}"


# 커스텀 에러 정의
class RateLimitError(AgentError):
    def __init__(self, retry_after: int = 60):
        super().__init__(
            category=ErrorCategory.RATE_LIMIT,
            severity=ErrorSeverity.LOW,
            message="API 요청 제한에 도달했습니다",
            retry_after=retry_after
        )


class ModelOverloadError(AgentError):
    def __init__(self):
        super().__init__(
            category=ErrorCategory.MODEL,
            severity=ErrorSeverity.MEDIUM,
            message="모델이 과부하 상태입니다"
        )


class InvalidResponseError(AgentError):
    def __init__(self, details: str = ""):
        super().__init__(
            category=ErrorCategory.MODEL,
            severity=ErrorSeverity.MEDIUM,
            message=f"유효하지 않은 응답: {details}"
        )
