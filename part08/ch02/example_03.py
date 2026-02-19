from dataclasses import dataclass, field
from typing import Dict, List
from collections import defaultdict
import threading
import time


@dataclass
class Metric:
    """메트릭 데이터"""
    name: str
    value: float
    timestamp: float
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """메트릭 수집기"""

    def __init__(self):
        self.metrics: Dict[str, List[Metric]] = defaultdict(list)
        self.counters: Dict[str, int] = defaultdict(int)
        self.gauges: Dict[str, float] = defaultdict(float)
        self.histograms: Dict[str, List[float]] = defaultdict(list)
        self.lock = threading.Lock()

    def increment_counter(self, name: str, value: int = 1, labels: Dict = None):
        """카운터 증가"""
        key = self._make_key(name, labels)
        with self.lock:
            self.counters[key] += value

    def set_gauge(self, name: str, value: float, labels: Dict = None):
        """게이지 설정"""
        key = self._make_key(name, labels)
        with self.lock:
            self.gauges[key] = value

    def observe_histogram(self, name: str, value: float, labels: Dict = None):
        """히스토그램 관측"""
        key = self._make_key(name, labels)
        with self.lock:
            self.histograms[key].append(value)

    def _make_key(self, name: str, labels: Dict = None) -> str:
        """메트릭 키 생성"""
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"

    def get_summary(self) -> Dict:
        """메트릭 요약"""
        with self.lock:
            summary = {
                "counters": dict(self.counters),
                "gauges": dict(self.gauges),
                "histograms": {}
            }

            for key, values in self.histograms.items():
                if values:
                    summary["histograms"][key] = {
                        "count": len(values),
                        "min": min(values),
                        "max": max(values),
                        "avg": sum(values) / len(values),
                        "p50": sorted(values)[len(values) // 2],
                        "p95": sorted(values)[int(len(values) * 0.95)] if len(values) > 1 else values[0],
                        "p99": sorted(values)[int(len(values) * 0.99)] if len(values) > 1 else values[0]
                    }

            return summary


# 전역 메트릭 수집기
metrics = MetricsCollector()


# 에이전트 메트릭 데코레이터
def track_metrics(operation: str):
    """메트릭 추적 데코레이터"""

    def decorator(func):
        def wrapper(*args, **kwargs):
            start_time = time.time()

            try:
                result = func(*args, **kwargs)
                metrics.increment_counter(
                    "agent_operations_total",
                    labels={"operation": operation, "status": "success"}
                )
                return result

            except Exception as e:
                metrics.increment_counter(
                    "agent_operations_total",
                    labels={"operation": operation, "status": "error"}
                )
                raise

            finally:
                duration = time.time() - start_time
                metrics.observe_histogram(
                    "agent_operation_duration_seconds",
                    duration,
                    labels={"operation": operation}
                )

        return wrapper
    return decorator


# 사용 예시
@track_metrics("code_analysis")
def analyze_code(code: str) -> dict:
    time.sleep(0.1)  # 시뮬레이션
    return {"complexity": 10}


# analyze_code("def hello(): pass")
# print(metrics.get_summary())
