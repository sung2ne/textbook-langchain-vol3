# 나쁜 예
@tool
def func1(x: str) -> str:
    """함수1"""  # 설명이 없어 언제 쓸지 모름
    return x

# 좋은 예
@tool
def calculate_tax(income: str) -> str:
    """
    연소득을 입력받아 예상 세금을 계산합니다.
    입력: 연소득 (원 단위, 숫자만)
    출력: 예상 세금 (원)
    예: '50000000' -> '5000000'
    """
    income_val = float(income)
    tax = income_val * 0.1  # 단순화
    return str(int(tax))
