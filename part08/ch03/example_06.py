from dataclasses import dataclass
from enum import Enum


class TaskComplexity(str, Enum):
    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"


@dataclass
class ModelConfig:
    """모델 설정"""
    name: str
    cost_per_1k_tokens: float
    max_tokens: int
    latency_ms: int  # 평균 응답 시간


class ModelSelector:
    """모델 선택기"""

    def __init__(self):
        self.models = {
            "gpt-5": ModelConfig(
                name="gpt-5",
                cost_per_1k_tokens=0.01,
                max_tokens=200000,
                latency_ms=3000
            ),
            "gpt-4o": ModelConfig(
                name="gpt-4o",
                cost_per_1k_tokens=0.005,
                max_tokens=128000,
                latency_ms=1500
            ),
            "gpt-4o-mini": ModelConfig(
                name="gpt-4o-mini",
                cost_per_1k_tokens=0.00015,
                max_tokens=128000,
                latency_ms=500
            ),
            "claude-sonnet-4.5": ModelConfig(
                name="claude-sonnet-4.5",
                cost_per_1k_tokens=0.003,
                max_tokens=200000,
                latency_ms=1000
            )
        }

    def select_model(
        self,
        task_complexity: TaskComplexity,
        max_latency_ms: int = None,
        max_cost: float = None
    ) -> str:
        """작업에 맞는 모델 선택"""

        # 복잡도별 기본 모델
        default_models = {
            TaskComplexity.SIMPLE: "gpt-4o-mini",
            TaskComplexity.MEDIUM: "gpt-4o",
            TaskComplexity.COMPLEX: "gpt-5"
        }

        model_name = default_models[task_complexity]
        model = self.models[model_name]

        # 지연 시간 제약 확인
        if max_latency_ms and model.latency_ms > max_latency_ms:
            # 더 빠른 모델로 다운그레이드
            for name, cfg in sorted(self.models.items(), key=lambda x: x[1].latency_ms):
                if cfg.latency_ms <= max_latency_ms:
                    model_name = name
                    break

        # 비용 제약 확인
        if max_cost:
            for name, cfg in sorted(self.models.items(), key=lambda x: x[1].cost_per_1k_tokens):
                if cfg.cost_per_1k_tokens <= max_cost:
                    model_name = name
                    break

        return model_name

    def estimate_cost(self, model_name: str, input_tokens: int, output_tokens: int) -> float:
        """비용 추정"""
        model = self.models.get(model_name)
        if not model:
            return 0

        total_tokens = input_tokens + output_tokens
        return (total_tokens / 1000) * model.cost_per_1k_tokens


# 사용 예시
selector = ModelSelector()

# 작업 복잡도에 따른 모델 선택
simple_model = selector.select_model(TaskComplexity.SIMPLE)
complex_model = selector.select_model(TaskComplexity.COMPLEX)

print(f"간단한 작업: {simple_model}")
print(f"복잡한 작업: {complex_model}")

# 지연 시간 제약이 있는 경우
fast_model = selector.select_model(TaskComplexity.MEDIUM, max_latency_ms=400)
print(f"빠른 응답 필요: {fast_model}")
