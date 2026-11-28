class BlueGreenDeployment:
    """블루-그린 배포 관리"""

    def __init__(self):
        self.blue_version = None
        self.green_version = None
        self.active = "blue"

    def deploy_new_version(self, version: str) -> str:
        """새 버전 배포"""

        # 비활성 환경에 배포
        inactive = "green" if self.active == "blue" else "blue"

        if inactive == "blue":
            self.blue_version = version
        else:
            self.green_version = version

        return inactive

    def switch_traffic(self):
        """트래픽 전환"""

        self.active = "green" if self.active == "blue" else "blue"
        return self.active

    def rollback(self):
        """롤백"""

        self.active = "blue" if self.active == "green" else "green"
        return self.active

    def get_active_version(self) -> str:
        """활성 버전 조회"""

        if self.active == "blue":
            return self.blue_version
        return self.green_version


# 배포 스크립트 예시
def deploy_with_blue_green(new_version: str):
    """블루-그린 배포 실행"""

    deployer = BlueGreenDeployment()

    # 1. 새 버전 배포
    target_env = deployer.deploy_new_version(new_version)
    print(f"새 버전 {new_version}을 {target_env}에 배포")

    # 2. 헬스체크
    # health_ok = check_health(target_env)

    # 3. 트래픽 전환
    # if health_ok:
    #     deployer.switch_traffic()
    #     print(f"트래픽을 {target_env}로 전환")
    # else:
    #     # 아직 전환하지 않았으므로 트래픽은 지금 환경에 그대로 둔다
    #     print("헬스체크 실패, 트래픽을 전환하지 않음")
