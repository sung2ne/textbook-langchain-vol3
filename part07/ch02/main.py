from workflow.graph import create_review_workflow


def main():
    workflow = create_review_workflow()
    app = workflow.compile()

    # 테스트 실행
    result = app.invoke({
        "code_files": [{
            "filename": "example.py",
            "content": "def hello(): print('Hello')",
            "language": "python"
        }],
        "review_request": "코드 리뷰 요청",
        "current_phase": "start",
        "analysis_results": [],
        "security_results": [],
        "documentation": {},
        "final_report": None,
        "overall_score": None,
        "status": "pending"
    })

    print(result["final_report"])


if __name__ == "__main__":
    main()
