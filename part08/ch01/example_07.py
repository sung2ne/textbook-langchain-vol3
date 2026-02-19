class GracefulDegradation:
    """우아한 성능 저하"""

    def __init__(self):
        self.feature_flags = {
            "full_analysis": True,
            "security_scan": True,
            "documentation": True,
            "llm_summary": True
        }
        self.degradation_level = 0  # 0: 정상, 1: 경량, 2: 최소

    def check_system_health(self) -> int:
        """시스템 상태 확인"""
        # 실제로는 메트릭 기반 판단
        # 예: CPU 사용률, 메모리, 에러율 등
        return self.degradation_level

    def get_available_features(self) -> dict:
        """사용 가능한 기능 반환"""

        level = self.check_system_health()

        if level == 0:
            # 정상: 모든 기능
            return self.feature_flags

        elif level == 1:
            # 경량 모드: 일부 기능 비활성화
            return {
                "full_analysis": True,
                "security_scan": True,
                "documentation": False,
                "llm_summary": False
            }

        else:
            # 최소 모드: 핵심 기능만
            return {
                "full_analysis": False,
                "security_scan": True,
                "documentation": False,
                "llm_summary": False
            }

    def execute_with_degradation(self, func: Callable, feature: str, *args, **kwargs):
        """기능 상태에 따른 실행"""

        features = self.get_available_features()

        if not features.get(feature, False):
            return self._get_degraded_response(feature)

        try:
            return func(*args, **kwargs)
        except Exception as e:
            # 실패 시 자동으로 성능 저하
            self.degradation_level = min(2, self.degradation_level + 1)
            return self._get_degraded_response(feature)

    def _get_degraded_response(self, feature: str) -> str:
        """성능 저하 응답"""
        messages = {
            "full_analysis": "기본 분석만 수행되었습니다.",
            "security_scan": "보안 스캔을 건너뛰었습니다.",
            "documentation": "문서화 기능이 비활성화되었습니다.",
            "llm_summary": "AI 요약을 건너뛰었습니다."
        }
        return messages.get(feature, "기능이 비활성화되었습니다.")


# 사용 예시
degradation = GracefulDegradation()


def full_analysis(code: str):
    """전체 분석"""
    return {"complexity": 10, "issues": []}


# result = degradation.execute_with_degradation(
#     full_analysis,
#     "full_analysis",
#     "def hello(): pass"
# )
