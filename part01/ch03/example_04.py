from langchain_core.tools import tool

@tool
def calculator(expression: str) -> str:
    """
    수학 표현식을 계산합니다.
    지원: 사칙연산, 거듭제곱(**), 제곱근(** 0.5)
    예: '2 + 3 * 4', '100 ** 0.5'
    """
    try:
        # 안전한 평가
        allowed = set("0123456789+-*/.()**% ")
        if not all(c in allowed for c in expression):
            return "허용되지 않는 문자가 포함되어 있습니다."

        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"계산 오류: {e}"


# 테스트
print(calculator.run("(10 + 5) * 2"))  # 30
print(calculator.run("100 ** 0.5"))     # 10.0
