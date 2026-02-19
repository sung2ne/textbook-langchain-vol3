# tests/test_agents.py
import pytest
from unittest.mock import Mock, patch

from agents.analyzer import CodeAnalysisNode
from agents.security import SecurityAnalysisNode
from agents.reviewer import ReviewerNode
from state import ReviewState, ReviewPhase


class TestCodeAnalysisNode:
    """코드 분석 노드 테스트"""

    def test_analysis_with_issues(self):
        node = CodeAnalysisNode()

        state = {
            "code_files": [{
                "filename": "test.py",
                "content": "x = " + "a" * 120,  # 긴 줄
                "language": "python"
            }],
            "code_analysis": []
        }

        result = node(state)

        assert "code_analysis" in result
        assert len(result["code_analysis"]) > 0

    def test_analysis_clean_code(self):
        node = CodeAnalysisNode()

        state = {
            "code_files": [{
                "filename": "test.py",
                "content": "x = 1",
                "language": "python"
            }],
            "code_analysis": []
        }

        result = node(state)

        # 깨끗한 코드는 이슈가 적거나 없음
        assert "code_analysis" in result


class TestSecurityAnalysisNode:
    """보안 분석 노드 테스트"""

    def test_security_vulnerability_detected(self):
        node = SecurityAnalysisNode()

        state = {
            "code_files": [{
                "filename": "test.py",
                "content": "result = eval(input())",
                "language": "python"
            }],
            "security_findings": [],
            "requires_human_review": False
        }

        result = node(state)

        assert len(result["security_findings"]) > 0
        assert result["requires_human_review"] == True

    def test_no_security_issues(self):
        node = SecurityAnalysisNode()

        state = {
            "code_files": [{
                "filename": "test.py",
                "content": "def add(a, b): return a + b",
                "language": "python"
            }],
            "security_findings": [],
            "requires_human_review": False
        }

        result = node(state)

        assert len(result["security_findings"]) == 0


class TestReviewerNode:
    """리뷰어 노드 테스트"""

    @patch("agents.reviewer.ChatOpenAI")
    def test_score_calculation(self, mock_llm):
        mock_llm.return_value.invoke.return_value.content = "테스트 요약"

        node = ReviewerNode()

        state = {
            "code_analysis": [
                {"severity": "error", "message": "error1"},
                {"severity": "warning", "message": "warning1"}
            ],
            "security_findings": [],
            "documentation": {},
            "requires_human_review": False
        }

        result = node(state)

        # 에러 1개(-2점) + 경고 1개(-0.5점) = 7.5점
        assert result["overall_score"] == 7.5

    @patch("agents.reviewer.ChatOpenAI")
    def test_human_review_triggered(self, mock_llm):
        mock_llm.return_value.invoke.return_value.content = "테스트"

        node = ReviewerNode()

        state = {
            "code_analysis": [
                {"severity": "error", "message": "e1"},
                {"severity": "error", "message": "e2"},
            ],
            "security_findings": [],
            "documentation": {},
            "requires_human_review": False
        }

        result = node(state)

        # 점수가 7.0 미만이면 휴먼 리뷰 필요
        assert result["requires_human_review"] == True
