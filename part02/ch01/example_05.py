@tool
def calculate_discount(price: float, discount_rate: float) -> str:
    """
    할인 가격을 계산합니다.

    Args:
        price: 원래 가격
        discount_rate: 할인율 (0~100)
    """
    discounted = price * (1 - discount_rate / 100)
    return f"할인 가격: {discounted:,.0f}원"


# 에이전트가 호출할 때
result = calculate_discount.run({"price": 10000, "discount_rate": 20})
print(result)  # 할인 가격: 8,000원
