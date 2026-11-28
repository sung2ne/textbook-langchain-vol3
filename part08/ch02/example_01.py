import logging
import json
from datetime import datetime
from typing import Any, Dict, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import traceback


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class LogEntry:
    """구조화된 로그 엔트리"""
    timestamp: str
    level: str
    message: str
    component: str
    trace_id: Optional[str] = None
    span_id: Optional[str] = None
    user_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    stack_trace: Optional[str] = None

    def to_json(self) -> str:
        """JSON 형식으로 변환"""
        return json.dumps(asdict(self), ensure_ascii=False)


class StructuredLogger:
    """구조화된 로거"""

    def __init__(self, component: str, level: LogLevel = LogLevel.INFO):
        self.component = component
        self.level = level
        self.trace_id: Optional[str] = None
        self.span_id: Optional[str] = None

        # 기본 로거 설정
        self.logger = logging.getLogger(component)
        self.logger.setLevel(getattr(logging, level.value))

        # JSON 포맷터 (같은 이름으로 다시 만들어도 핸들러는 하나만)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter('%(message)s'))
            self.logger.addHandler(handler)
        self.logger.propagate = False  # 루트 로거로 넘겨 두 번 찍히지 않게

    def set_context(self, trace_id: str = None, span_id: str = None):
        """컨텍스트 설정"""
        self.trace_id = trace_id
        self.span_id = span_id

    def _log(
        self,
        level: LogLevel,
        message: str,
        metadata: Dict = None,
        error: Exception = None,
        user_id: str = None
    ):
        """로그 기록"""

        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            level=level.value,
            message=message,
            component=self.component,
            trace_id=self.trace_id,
            span_id=self.span_id,
            user_id=user_id,
            metadata=metadata,
            error=str(error) if error else None,
            stack_trace="".join(traceback.format_exception(error)) if error else None
        )

        log_method = getattr(self.logger, level.value.lower())
        log_method(entry.to_json())

    def debug(self, message: str, **kwargs):
        self._log(LogLevel.DEBUG, message, **kwargs)

    def info(self, message: str, **kwargs):
        self._log(LogLevel.INFO, message, **kwargs)

    def warning(self, message: str, **kwargs):
        self._log(LogLevel.WARNING, message, **kwargs)

    def error(self, message: str, **kwargs):
        self._log(LogLevel.ERROR, message, **kwargs)

    def critical(self, message: str, **kwargs):
        self._log(LogLevel.CRITICAL, message, **kwargs)


# 사용 예시
logger = StructuredLogger("code_review_agent")
logger.set_context(trace_id="req-123", span_id="span-456")

logger.info("리뷰 시작", metadata={"files": 3, "language": "python"})
logger.error("분석 실패", error=ValueError("잘못된 코드"))
