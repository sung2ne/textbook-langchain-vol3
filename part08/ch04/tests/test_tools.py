import pytest
from tools.parser import parse_code
from tools.analyzer import calculate_complexity, check_code_style
from tools.security import scan_vulnerabilities

# @tool로 만든 도구는 함수처럼 부를 수 없으므로 .invoke(인자 딕셔너리)로 부름


class TestParser:
    """파서 테스트"""

    def test_parse_functions(self):
        code = '''
def hello():
    print("Hello")

def world(name):
    return f"Hello, {name}"
'''
        result = parse_code.invoke({"code": code, "language": "python"})

        assert result["total_lines"] == 7
        assert len(result["functions"]) == 2
        assert result["functions"][0]["name"] == "hello"
        assert result["functions"][1]["name"] == "world"

    def test_parse_classes(self):
        code = '''
class MyClass:
    def __init__(self):
        pass

    def method(self):
        return "method"
'''
        result = parse_code.invoke({"code": code, "language": "python"})

        assert len(result["classes"]) == 1
        assert result["classes"][0]["name"] == "MyClass"


class TestAnalyzer:
    """분석기 테스트"""

    def test_complexity_simple(self):
        code = "x = 1"
        result = calculate_complexity.invoke({"code": code})

        assert result["cyclomatic_complexity"] == 1

    def test_complexity_with_branches(self):
        code = '''
if x > 0:
    print("positive")
elif x < 0:
    print("negative")
else:
    print("zero")

for i in range(10):
    print(i)
'''
        result = calculate_complexity.invoke({"code": code})

        # 기본 1 + if + elif + else + for = 5
        assert result["cyclomatic_complexity"] >= 4

    def test_style_long_line(self):
        code = "x = " + "a" * 120
        issues = check_code_style.invoke({"code": code, "language": "python"})

        assert any("줄이 너무 깁니다" in i["issue"] for i in issues)


class TestSecurity:
    """보안 검사 테스트"""

    def test_detect_eval(self):
        code = 'result = eval(user_input)'
        findings = scan_vulnerabilities.invoke({"code": code, "language": "python"})

        assert len(findings) > 0
        assert any("eval" in f["message"].lower() for f in findings)

    def test_detect_hardcoded_password(self):
        code = 'password = "secret123"'
        findings = scan_vulnerabilities.invoke({"code": code, "language": "python"})

        assert len(findings) > 0
        assert any("password" in f["message"].lower() or "비밀번호" in f["message"] for f in findings)

    def test_clean_code(self):
        code = '''
def add(a, b):
    return a + b
'''
        findings = scan_vulnerabilities.invoke({"code": code, "language": "python"})

        # 깨끗한 코드에는 보안 이슈 없음
        assert len(findings) == 0
