class DashboardData:
    """대시보드 데이터 생성기"""

    def __init__(self, metrics: MetricsCollector, tracer: Tracer):
        self.metrics = metrics
        self.tracer = tracer

    def get_overview(self) -> Dict:
        """개요 데이터"""

        summary = self.metrics.get_summary()
        # 카운터 키에 레이블이 붙으므로(agent_operations_total{...}) 이름으로 모아 더한다
        total_requests = sum(
            v for k, v in summary["counters"].items()
            if k.startswith("agent_operations_total")
        )

        return {
            "total_requests": total_requests,
            "success_rate": self._calculate_success_rate(summary),
            "avg_latency_ms": self._calculate_avg_latency(summary),
            "active_traces": len(set(s.trace_id for s in self.tracer.spans if s.status == "running"))
        }

    def get_operations_breakdown(self) -> List[Dict]:
        """작업별 분석"""

        summary = self.metrics.get_summary()
        histograms = summary.get("histograms", {})

        operations = []
        for key, data in histograms.items():
            if "operation=" in key:
                op_name = key.split("operation=")[1].split(",")[0].split("}")[0]
                operations.append({
                    "operation": op_name,
                    "count": data["count"],
                    "avg_ms": round(data["avg"] * 1000, 2),
                    "p95_ms": round(data["p95"] * 1000, 2),
                    "p99_ms": round(data["p99"] * 1000, 2)
                })

        return operations

    def get_recent_errors(self, limit: int = 10) -> List[Dict]:
        """최근 에러"""

        error_spans = [
            s for s in self.tracer.spans
            if s.status == "error"
        ]

        return [
            {
                "trace_id": s.trace_id,
                "operation": s.operation,
                "timestamp": s.start_time.isoformat(),
                "duration_ms": s.duration_ms(),
                "error": next(
                    (e["attributes"].get("message") for e in s.events if e["name"] == "error"),
                    "Unknown"
                )
            }
            for s in sorted(error_spans, key=lambda x: x.start_time, reverse=True)[:limit]
        ]

    def _calculate_success_rate(self, summary: Dict) -> float:
        """성공률 계산"""
        counters = summary.get("counters", {})
        total = sum(v for k, v in counters.items() if "operations_total" in k)
        success = sum(v for k, v in counters.items() if "status=success" in k)
        return round(success / total * 100, 2) if total > 0 else 100.0

    def _calculate_avg_latency(self, summary: Dict) -> float:
        """평균 지연 계산"""
        histograms = summary.get("histograms", {})
        all_avgs = [h["avg"] for h in histograms.values() if "avg" in h]
        return round(sum(all_avgs) / len(all_avgs) * 1000, 2) if all_avgs else 0


# 대시보드 데이터 생성
# dashboard = DashboardData(metrics, tracer)
# print(dashboard.get_overview())
# print(dashboard.get_operations_breakdown())
