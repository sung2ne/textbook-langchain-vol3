def run_code_review(code_files: List[Dict], request: str) -> str:
    """코드 리뷰 실행"""

    # 워크플로우 생성 및 컴파일
    graph = create_review_workflow()
    memory = MemorySaver()
    app = graph.compile(checkpointer=memory)

    # 초기 상태
    initial_state = {
        "code_files": code_files,
        "review_request": request,
        "phase": ReviewPhase.INIT,
        "code_analysis": [],
        "security_findings": [],
        "documentation": {},
        "reviewer_comments": [],
        "requires_human_review": False,
        "human_feedback": None,
        "overall_score": None,
        "final_report": None
    }

    # 실행
    config = {"configurable": {"thread_id": "review-1"}}
    result = app.invoke(initial_state, config)

    return result["final_report"]


# 테스트 실행
sample_code = '''
def calculate_price(base_price, discount):
    """가격 계산"""
    # eval을 사용한 위험한 코드
    final = eval(f"{base_price} * (1 - {discount})")
    return final

def get_user_data(user_id):
    password = "admin123"  # 하드코딩된 비밀번호
    return {"id": user_id, "password": password}
'''

code_files = [{
    "filename": "pricing.py",
    "content": sample_code,
    "language": "python"
}]

# 실행 (OpenAI API 키 필요)
# report = run_code_review(code_files, "보안 및 코드 품질 검토")
# print(report)
