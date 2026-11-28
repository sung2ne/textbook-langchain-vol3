from main import CodeReviewAgent

# 에이전트 생성
agent = CodeReviewAgent()

# 단일 파일 리뷰
code = '''
def process_payment(amount, card_number):
    # 위험: 카드 번호 로깅
    print(f"Processing {card_number}")

    if amount < 0:
        raise ValueError("Invalid amount")

    # 위험: eval 사용
    fee = eval("amount * 0.03")

    return amount + fee
'''

files = [{
    "filename": "payment.py",
    "content": code,
    "language": "python"
}]

report = agent.review_files(files, "결제 코드 보안 검토")
print(report)
