import pytest
from unittest.mock import Mock, patch

from workflow.graph import CodeReviewWorkflow
from state import create_initial_state, ReviewPhase


class TestWorkflow:
    """워크플로우 테스트"""

    @pytest.fixture
    def workflow(self):
        return CodeReviewWorkflow()

    @pytest.fixture
    def initial_state(self):
        return create_initial_state(
            code_files=[{
                "filename": "test.py",
                "content": "x = 1",
                "language": "python"
            }],
            review_request="테스트"
        )

    def test_workflow_creation(self, workflow):
        """워크플로우 생성 테스트"""

        assert workflow.graph is not None
        assert workflow.memory is not None

    def test_workflow_compilation(self, workflow):
        """워크플로우 컴파일 테스트"""

        app = workflow.compile()

        assert app is not None

    @patch("report.generator.ChatOpenAI")
    @patch("agents.coordinator.ChatOpenAI")
    @patch("agents.reviewer.ChatOpenAI")
    def test_workflow_execution(self, mock_reviewer_llm, mock_coord_llm, mock_report_llm, initial_state):
        """워크플로우 실행 테스트"""

        # Mock 설정
        mock_coord_llm.return_value.invoke.return_value.content = "리뷰 시작"
        mock_reviewer_llm.return_value.invoke.return_value.content = "리뷰 완료"
        mock_report_llm.return_value.invoke.return_value.content = "요약"

        # 노드는 만들 때 LLM을 만들므로, 패치한 뒤에 워크플로우를 만들어야 가짜가 들어감
        # (workflow 픽스처는 패치보다 먼저 만들어져 진짜 ChatOpenAI를 씀)
        workflow = CodeReviewWorkflow()
        result = workflow.run(initial_state)

        assert result["phase"] == ReviewPhase.COMPLETED
        assert result["final_report"] is not None

    def test_routing_logic(self, workflow):
        """라우팅 로직 테스트"""

        # 휴먼 리뷰 필요
        state_human = {"requires_human_review": True}
        assert workflow._route_after_review(state_human) == "human"

        # 휴먼 리뷰 불필요
        state_auto = {"requires_human_review": False}
        assert workflow._route_after_review(state_auto) == "finalize"
