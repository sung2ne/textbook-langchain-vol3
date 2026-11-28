import pytest
from state import ReviewState


def test_initial_state():
    """초기 상태 테스트"""
    state: ReviewState = {
        "code_files": [],
        "review_request": "",
        "current_phase": "start",
        "analysis_results": [],
        "security_results": [],
        "documentation": {},
        "final_report": None,
        "overall_score": None,
        "status": "pending"
    }

    assert state["status"] == "pending"
    assert state["current_phase"] == "start"


def test_code_parsing():
    """코드 파싱 테스트"""
    from tools.parser import parse_code

    code = '''
def hello():
    print("Hello")

class MyClass:
    pass
'''
    result = parse_code.invoke({"code": code, "language": "python"})

    assert len(result["functions"]) == 1
    assert len(result["classes"]) == 1


def test_vulnerability_scan():
    """취약점 스캔 테스트"""
    from tools.security import scan_vulnerabilities

    code = '''
user_input = input()
result = eval(user_input)  # 위험!
'''
    vulnerabilities = scan_vulnerabilities.invoke({"code": code, "language": "python"})

    assert len(vulnerabilities) > 0
    assert any(v["pattern"] == "eval(" for v in vulnerabilities)
