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
```python
"""
        response = self.llm.invoke(prompt)

        # 코드 추출
        if "```python" in response:
            code = response.split("```python")[1].split("```")[0]
        elif "```" in response:
            code = response.split("```")[1].split("```")[0]
        else:
            code = response

        return code.strip()

    def execute_code(self, code: str) -> tuple:
        """코드 실행"""
        try:
            # 주의: 격리된 실행 환경이 아니다. 생성된 코드가 이 프로세스의 권한으로 그대로 실행된다
            # 딕셔너리 하나를 넘겨야 생성된 함수 안에서도 최상위 이름(다른 함수, import한 모듈)을 찾는다
            namespace = {"__builtins__": __builtins__}
            exec(code, namespace)

            # 결과 추출
            if "result" in namespace:
                return True, str(namespace["result"])
            return True, "실행 완료 (결과 없음)"

        except Exception as e:
            return False, str(e)

    def fix_code(self, code: str, error: str) -> str:
        """코드 수정"""
        prompt = f"""다음 Python 코드에 오류가 있습니다. 수정하세요.

코드:
```python
{code}
```

오류: {error}

수정된 코드만 출력하세요:
```python
"""
        response = self.llm.invoke(prompt)

        if "```python" in response:
            return response.split("```python")[1].split("```")[0].strip()
        return response.strip()

    def run(self, task: str) -> dict:
        """실행"""
        code = self.generate_code(task)
        print(f"📝 생성된 코드:\n{code}")

        for i in range(self.max_retries):
            success, result = self.execute_code(code)

            if success:
                print(f"\n✅ 실행 성공: {result}")
                return {
                    "code": code,
                    "result": result,
                    "attempts": i + 1
                }

            print(f"\n❌ 시도 {i + 1} 실패: {result}")
            code = self.fix_code(code, result)
            print(f"🔧 수정된 코드:\n{code}")

        return {
            "code": code,
            "result": f"최대 시도 후 실패",
            "attempts": self.max_retries
        }


# 사용
agent = CodeCorrectionAgent(llm)
result = agent.run("피보나치 수열의 처음 10개 숫자를 계산하고 result 변수에 리스트로 저장")
print(f"\n최종 결과: {result}")
