class CodeCorrectionAgent:
    """코드 실행 결과로 수정하는 에이전트"""

    def __init__(self, llm, max_retries=5):
        self.llm = llm
        self.max_retries = max_retries

    def generate_code(self, task: str) -> str:
        """코드 생성"""
        prompt = f"""다음 작업을 수행하는 Python 코드를 작성하세요.

작업: {task}

코드만 출력하세요 (설명 없이):
