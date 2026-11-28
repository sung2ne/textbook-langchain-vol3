import uuid
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import List, Optional, Dict
from datetime import datetime


# 추적 컨텍스트
trace_context: ContextVar[Optional[str]] = ContextVar("trace_context", default=None)
span_context: ContextVar[Optional[str]] = ContextVar("span_context", default=None)


@dataclass
class Span:
    """추적 스팬"""
    trace_id: str
    span_id: str
    parent_span_id: Optional[str]
    operation: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str = "running"
    tags: Dict[str, str] = field(default_factory=dict)
    events: List[Dict] = field(default_factory=list)

    def finish(self, status: str = "ok"):
        """스팬 종료"""
        self.end_time = datetime.now()
        self.status = status

    def add_event(self, name: str, attributes: Dict = None):
        """이벤트 추가"""
        self.events.append({
            "name": name,
            "timestamp": datetime.now().isoformat(),
            "attributes": attributes or {}
        })

    def duration_ms(self) -> Optional[int]:
        """실행 시간 (밀리초)"""
        if self.end_time:
            return int((self.end_time - self.start_time).total_seconds() * 1000)
        return None


class Tracer:
    """분산 추적기"""

    def __init__(self, service_name: str):
        self.service_name = service_name
        self.spans: List[Span] = []

    def start_trace(self) -> str:
        """새 추적 시작"""
        trace_id = str(uuid.uuid4())
        trace_context.set(trace_id)
        return trace_id

    def start_span(self, operation: str, tags: Dict = None) -> Span:
        """새 스팬 시작"""
        trace_id = trace_context.get()
        if not trace_id:
            trace_id = self.start_trace()

        parent_span_id = span_context.get()
        span_id = str(uuid.uuid4())[:8]

        span = Span(
            trace_id=trace_id,
            span_id=span_id,
            parent_span_id=parent_span_id,
            operation=operation,
            start_time=datetime.now(),
            tags=tags or {}
        )

        span_context.set(span_id)
        self.spans.append(span)

        return span

    def end_span(self, span: Span, status: str = "ok"):
        """스팬 종료"""
        span.finish(status)
        # 부모 스팬으로 복원
        span_context.set(span.parent_span_id)

    def get_trace(self, trace_id: str) -> List[Span]:
        """추적 조회"""
        return [s for s in self.spans if s.trace_id == trace_id]


# 추적 컨텍스트 매니저
from contextlib import contextmanager


@contextmanager
def trace_span(tracer: Tracer, operation: str, tags: Dict = None):
    """추적 스팬 컨텍스트 매니저"""
    span = tracer.start_span(operation, tags)
    try:
        yield span
        tracer.end_span(span, "ok")
    except Exception as e:
        span.add_event("error", {"message": str(e)})
        tracer.end_span(span, "error")
        raise


# 사용 예시
tracer = Tracer("code_review_agent")


def process_review(code: str):
    with trace_span(tracer, "process_review") as root_span:
        root_span.tags["code_length"] = str(len(code))

        # 분석 단계
        with trace_span(tracer, "code_analysis") as analysis_span:
            analysis_span.add_event("start_analysis")
            time.sleep(0.1)  # 분석 시뮬레이션
            analysis_span.add_event("analysis_complete", {"issues": 5})

        # 보안 검사
        with trace_span(tracer, "security_scan") as security_span:
            time.sleep(0.05)
            security_span.add_event("scan_complete", {"vulnerabilities": 2})


# process_review("def hello(): pass")
#
# # 추적 결과 출력
# trace_id = trace_context.get()
# for span in tracer.get_trace(trace_id):
#     print(f"{span.operation}: {span.duration_ms()}ms ({span.status})")
