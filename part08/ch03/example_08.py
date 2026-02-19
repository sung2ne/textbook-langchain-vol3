from dataclasses import dataclass
from datetime import datetime, timedelta
from collections import defaultdict


@dataclass
class UsageRecord:
    """사용량 기록"""
    timestamp: datetime
    model: str
    input_tokens: int
    output_tokens: int
    cost: float


class CostMonitor:
    """비용 모니터링"""

    def __init__(self, daily_budget: float = 10.0):
        self.daily_budget = daily_budget
        self.records: List[UsageRecord] = []
        self.model_pricing = {
            "gpt-5": {"input": 0.01, "output": 0.03},
            "gpt-4o": {"input": 0.005, "output": 0.015},
            "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
            "claude-sonnet-4.5": {"input": 0.003, "output": 0.015}
        }

    def record_usage(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int
    ):
        """사용량 기록"""

        pricing = self.model_pricing.get(model, {"input": 0, "output": 0})
        cost = (
            (input_tokens / 1000) * pricing["input"] +
            (output_tokens / 1000) * pricing["output"]
        )

        record = UsageRecord(
            timestamp=datetime.now(),
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost
        )

        self.records.append(record)

        # 예산 초과 확인
        daily_cost = self.get_daily_cost()
        if daily_cost > self.daily_budget:
            print(f"경고: 일일 예산 초과! {daily_cost:.4f} / {self.daily_budget}")

    def get_daily_cost(self) -> float:
        """오늘 사용 비용"""
        today = datetime.now().date()
        return sum(
            r.cost for r in self.records
            if r.timestamp.date() == today
        )

    def get_cost_breakdown(self) -> Dict:
        """비용 분석"""
        by_model = defaultdict(float)
        by_date = defaultdict(float)

        for record in self.records:
            by_model[record.model] += record.cost
            date_key = record.timestamp.strftime("%Y-%m-%d")
            by_date[date_key] += record.cost

        return {
            "by_model": dict(by_model),
            "by_date": dict(by_date),
            "total": sum(r.cost for r in self.records)
        }

    def can_afford(self, estimated_tokens: int, model: str) -> bool:
        """요청 가능 여부"""
        pricing = self.model_pricing.get(model, {"input": 0, "output": 0})
        estimated_cost = (estimated_tokens / 1000) * (pricing["input"] + pricing["output"]) / 2

        remaining_budget = self.daily_budget - self.get_daily_cost()
        return remaining_budget >= estimated_cost


# 사용 예시
cost_monitor = CostMonitor(daily_budget=10.0)

# 사용량 기록
cost_monitor.record_usage("gpt-4o-mini", input_tokens=1000, output_tokens=500)
cost_monitor.record_usage("gpt-4o", input_tokens=500, output_tokens=200)

# 비용 확인
print(f"오늘 비용: ${cost_monitor.get_daily_cost():.4f}")
print(cost_monitor.get_cost_breakdown())
