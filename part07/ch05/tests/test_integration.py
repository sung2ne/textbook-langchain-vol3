import os
import pytest
from unittest.mock import patch

from main import CodeReviewAgent
from config import Config


class TestCodeReviewAgent:
    """통합 테스트"""

    @pytest.fixture
    def agent(self):
        return CodeReviewAgent()

    @pytest.fixture
    def sample_code(self):
        return '''
def calculate_price(base, discount):
    """가격 계산"""
    return base * (1 - discount)

def get_user_data(user_id):
    password = "admin123"  # 보안 이슈
    return {"id": user_id}

def process_input(data):
    result = eval(data)  # 보안 이슈
    return result
'''

    def test_file_validation(self, agent):
        """파일 검증 테스트"""

        files = [
            {"filename": "test.py", "content": "x=1", "language": "python"},
            {"filename": "test.rb", "content": "x=1", "language": "ruby"},  # 지원 안함
        ]

        validated = agent._validate_files(files)

        assert len(validated) == 1
        assert validated[0]["language"] == "python"

    def test_language_detection(self, agent):
        """언어 감지 테스트"""

        assert agent._detect_language("test.py") == "python"
        assert agent._detect_language("test.js") == "javascript"
        assert agent._detect_language("test.ts") == "typescript"
        assert agent._detect_language("test.unknown") == "unknown"

    @patch("workflow.graph.CodeReviewWorkflow.run")
    def test_review_files(self, mock_run, agent, sample_code):
        """파일 리뷰 테스트"""

        mock_run.return_value = {"final_report": "# 테스트 보고서"}

        files = [{
            "filename": "test.py",
            "content": sample_code,
            "language": "python"
        }]

        report = agent.review_files(files)

        assert "테스트 보고서" in report
        mock_run.assert_called_once()


# 실제 LLM을 부르므로 진짜 키가 없으면 건너뜀
# (이 조건은 테스트를 모을 때 판단하므로 conftest.py의 가짜 키보다 먼저 봄)
@pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="OPENAI_API_KEY 필요")
class TestEndToEnd:
    """엔드투엔드 테스트"""

    @pytest.mark.integration
    def test_full_review_workflow(self):
        """전체 리뷰 워크플로우 테스트 (API 키 필요)"""

        agent = CodeReviewAgent()

        code = '''
def hello():
    print("Hello, World!")

def add(a, b):
    return a + b
'''

        files = [{
            "filename": "simple.py",
            "content": code,
            "language": "python"
        }]

        report = agent.review_files(files, "간단한 코드 검토")

        # 보고서가 생성되어야 함
        assert report is not None
        assert len(report) > 0

    @pytest.mark.integration
    def test_security_detection(self):
        """보안 탐지 테스트 (API 키 필요)"""

        agent = CodeReviewAgent()

        code = '''
def dangerous_function(user_input):
    result = eval(user_input)
    return result

API_KEY = "sk-1234567890abcdef"
'''

        files = [{
            "filename": "danger.py",
            "content": code,
            "language": "python"
        }]

        report = agent.review_files(files, "보안 검토")

        # 보안 이슈가 발견되어야 함
        assert "eval" in report.lower() or "보안" in report
