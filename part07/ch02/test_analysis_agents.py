from dotenv import load_dotenv

load_dotenv()  # .env의 OPENAI_API_KEY·OPENAI_MODEL을 에이전트 import 전에 읽는다

from agents.analyzer import CodeAnalyzerAgent, AnalysisState
from agents.security import SecurityAgent, SecurityState
from agents.documenter import DocumenterAgent, DocumentationState


def test_analyzer():
    """분석 에이전트 테스트"""
    code = '''
def calculate_sum(numbers: List[int]) -> int:
    """숫자 리스트의 합을 계산합니다."""
    total = 0
    for num in numbers:
        if num > 0:
            total += num
    return total


class Calculator:
    def add(self, a, b):
        return a + b
'''

    analyzer = CodeAnalyzerAgent()
    state: AnalysisState = {
        "code": code,
        "language": "python",
        "analysis_results": []
    }

    result = analyzer.analyze(state)

    assert len(result["analysis_results"]) > 0
    assert any(r["category"] == "structure" for r in result["analysis_results"])
    print("분석 에이전트 테스트 통과!")


def test_security():
    """보안 에이전트 테스트"""
    code = '''
password = "secret123"

def process_input():
    user_data = input("Enter data: ")
    result = eval(user_data)
    return result
'''

    security = SecurityAgent()
    state: SecurityState = {
        "code": code,
        "language": "python",
        "security_results": []
    }

    result = security.analyze(state)

    assert len(result["security_results"]) > 0
    # eval 사용 감지 확인
    pattern_results = [r for r in result["security_results"] if r["category"] == "pattern_scan"]
    assert len(pattern_results) > 0
    print("보안 에이전트 테스트 통과!")


def test_documenter():
    """문서화 에이전트 테스트"""
    code = '''
def greet(name: str) -> str:
    return f"Hello, {name}!"


class Person:
    def __init__(self, name):
        self.name = name

    def say_hello(self):
        return greet(self.name)
'''

    documenter = DocumenterAgent()
    state: DocumentationState = {
        "code": code,
        "language": "python",
        "documentation": {}
    }

    result = documenter.generate(state)

    assert "greet" in result["documentation"]
    assert "Person" in result["documentation"]
    assert "_overview" in result["documentation"]
    print("문서화 에이전트 테스트 통과!")


if __name__ == "__main__":
    test_analyzer()
    test_security()
    test_documenter()
