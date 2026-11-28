import random
from typing import Dict


class CanaryDeployment:
    """카나리 배포 관리"""

    def __init__(self):
        self.stable_version = "v1.0"
        self.canary_version = None
        self.canary_weight = 0  # 카나리로 보내는 트래픽 비율 (%)

    def deploy_canary(self, version: str, initial_weight: int = 5):
        """카나리 배포"""

        self.canary_version = version
        self.canary_weight = initial_weight

    def route_request(self) -> str:
        """요청 라우팅"""

        if self.canary_version and random.randint(1, 100) <= self.canary_weight:
            return self.canary_version

        return self.stable_version

    def increase_canary_traffic(self, increment: int = 10):
        """카나리 트래픽 증가"""

        self.canary_weight = min(100, self.canary_weight + increment)

    def promote_canary(self):
        """카나리를 안정 버전으로 승격"""

        if self.canary_version:
            self.stable_version = self.canary_version
            self.canary_version = None
            self.canary_weight = 0

    def rollback_canary(self):
        """카나리 롤백"""

        self.canary_version = None
        self.canary_weight = 0

    def get_metrics(self) -> Dict:
        """배포 메트릭"""

        return {
            "stable_version": self.stable_version,
            "canary_version": self.canary_version,
            "canary_weight": self.canary_weight
        }


# 카나리 배포 예시
canary = CanaryDeployment()

# 1. 카나리 배포 (5% 트래픽)
canary.deploy_canary("v1.1", initial_weight=5)

# 2. 메트릭 확인 후 트래픽 증가
# if metrics_ok:
#     canary.increase_canary_traffic(10)  # 15%로 증가

# 3. 문제 없으면 승격
# canary.promote_canary()
