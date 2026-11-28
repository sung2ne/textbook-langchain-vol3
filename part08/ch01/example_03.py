from datetime import datetime, timedelta
from threading import Lock
from enum import Enum
from typing import Callable, Optional


class CircuitState(str, Enum):
    """서킷 상태"""
    CLOSED = "closed"     # 정상 동작
    OPEN = "open"         # 차단 상태
    HALF_OPEN = "half_open"  # 테스트 상태


class CircuitBreaker:
    """서킷 브레이커"""

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 30,
        half_open_max_calls: int = 3
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.half_open_calls = 0
        self.lock = Lock()

    def can_execute(self) -> bool:
        """실행 가능 여부 확인"""
        with self.lock:
            if self.state == CircuitState.CLOSED:
                return True

            if self.state == CircuitState.OPEN:
                # 복구 시간이 지났는지 확인
                if self._should_attempt_recovery():
                    self.state = CircuitState.HALF_OPEN
                    self.half_open_calls = 0
                    return True
                return False

            if self.state == CircuitState.HALF_OPEN:
                # 제한된 요청만 허용
                if self.half_open_calls < self.half_open_max_calls:
                    self.half_open_calls += 1
                    return True
                return False

            return False

    def record_success(self):
        """성공 기록"""
        with self.lock:
            if self.state == CircuitState.HALF_OPEN:
                self.success_count += 1
                if self.success_count >= self.half_open_max_calls:
                    # 정상 복구
                    self._reset()
            else:
                # 정상 상태에서 성공
                self.failure_count = max(0, self.failure_count - 1)

    def record_failure(self):
        """실패 기록"""
        with self.lock:
            self.failure_count += 1
            self.last_failure_time = datetime.now()

            if self.state == CircuitState.HALF_OPEN:
                # 복구 시도 실패
                self.state = CircuitState.OPEN
                self.success_count = 0
            elif self.failure_count >= self.failure_threshold:
                # 임계치 초과
                self.state = CircuitState.OPEN

    def _should_attempt_recovery(self) -> bool:
        """복구 시도 여부"""
        if self.last_failure_time is None:
            return True
        elapsed = (datetime.now() - self.last_failure_time).total_seconds()
        return elapsed >= self.recovery_timeout

    def _reset(self):
        """상태 초기화"""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.half_open_calls = 0


# 서킷 브레이커 데코레이터
def with_circuit_breaker(circuit: CircuitBreaker):
    """서킷 브레이커 데코레이터"""

    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not circuit.can_execute():
                raise AgentError(
                    category=ErrorCategory.API,
                    severity=ErrorSeverity.HIGH,
                    message="서킷이 열려 있습니다. 잠시 후 다시 시도하세요."
                )

            try:
                result = func(*args, **kwargs)
                circuit.record_success()
                return result
            except Exception as e:
                circuit.record_failure()
                raise

        return wrapper
    return decorator


# 사용 예시
llm_circuit = CircuitBreaker(failure_threshold=5, recovery_timeout=30)


@with_circuit_breaker(llm_circuit)
@exponential_backoff(max_retries=3)
def robust_llm_call(prompt: str) -> str:
    """견고한 LLM 호출"""
    # LLM 호출 로직
    return "응답"
