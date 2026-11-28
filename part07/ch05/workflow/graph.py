from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import Dict

from state import ReviewState, ReviewPhase
from agents.coordinator import CoordinatorNode
from agents.analysis_nodes import AnalysisNodes
from agents.reviewer import ReviewerNode
from report.generator import FullReportGenerator


class CodeReviewWorkflow:
    """코드 리뷰 워크플로우"""

    def __init__(self, config=None):
        self.config = config
        self.graph = self._build_graph()
        self.memory = MemorySaver()

    def _build_graph(self) -> StateGraph:
        """그래프 구축"""

        graph = StateGraph(ReviewState)
        analysis = AnalysisNodes()

        # 노드 추가
        graph.add_node("coordinator", CoordinatorNode())
        graph.add_node("code_analysis", analysis.code_analysis_node)
        graph.add_node("security_analysis", analysis.security_analysis_node)
        graph.add_node("documentation", analysis.documentation_node)
        graph.add_node("reviewer", ReviewerNode())
        graph.add_node("human_review", self._human_review_node)
        graph.add_node("finalize", self._finalize_node)

        # 진입점
        graph.set_entry_point("coordinator")

        # 엣지 연결
        graph.add_edge("coordinator", "code_analysis")
        graph.add_edge("code_analysis", "security_analysis")
        graph.add_edge("security_analysis", "documentation")
        graph.add_edge("documentation", "reviewer")

        # 조건부 라우팅
        graph.add_conditional_edges(
            "reviewer",
            self._route_after_review,
            {"human": "human_review", "finalize": "finalize"}
        )

        graph.add_edge("human_review", "finalize")
        graph.add_edge("finalize", END)

        return graph

    def _route_after_review(self, state: ReviewState) -> str:
        """리뷰 후 라우팅"""
        if state.get("requires_human_review", False):
            return "human"
        return "finalize"

    def _human_review_node(self, state: ReviewState) -> Dict:
        """휴먼 리뷰 노드"""
        feedback = state.get("human_feedback")
        comments = []

        if feedback:
            comments.append(f"[사람 리뷰] {feedback}")
        else:
            comments.append("[사람 리뷰] 검토 완료")

        return {
            "reviewer_comments": comments,
            "phase": ReviewPhase.FINALIZING
        }

    def _finalize_node(self, state: ReviewState) -> Dict:
        """최종화 노드"""
        generator = FullReportGenerator()
        report = generator.generate(state)

        return {
            "final_report": report,
            "phase": ReviewPhase.COMPLETED
        }

    def compile(self, interrupt_before=None):
        """워크플로우 컴파일"""
        return self.graph.compile(
            checkpointer=self.memory,
            interrupt_before=interrupt_before
        )

    def run(self, initial_state: ReviewState, thread_id: str = "default") -> Dict:
        """워크플로우 실행"""
        app = self.compile()
        config = {"configurable": {"thread_id": thread_id}}
        return app.invoke(initial_state, config)

    def run_with_human_review(
        self,
        initial_state: ReviewState,
        thread_id: str = "default"
    ):
        """휴먼 리뷰 포함 실행 (제너레이터)"""

        app = self.compile(interrupt_before=["human_review"])
        config = {"configurable": {"thread_id": thread_id}}

        # 1단계: 휴먼 리뷰 전까지 실행
        result = app.invoke(initial_state, config)

        # 휴먼 리뷰 필요 여부 확인
        current_state = app.get_state(config)

        if current_state.next:
            # 중간 결과 반환
            yield {
                "status": "awaiting_human_review",
                "score": result.get("overall_score"),
                "security_issues": len(result.get("security_findings", [])),
                "state": result
            }

            # 피드백 대기 (외부에서 update_feedback 호출)
            while True:
                # 피드백 확인
                updated_state = app.get_state(config)
                if updated_state.values.get("human_feedback"):
                    break
                yield {"status": "waiting_for_feedback"}

            # 실행 재개
            result = app.invoke(None, config)

        yield {"status": "completed", "result": result}

    def update_feedback(self, feedback: str, thread_id: str = "default"):
        """멈춘 스레드의 상태에 사람 피드백을 넣음"""
        app = self.compile(interrupt_before=["human_review"])
        config = {"configurable": {"thread_id": thread_id}}
        app.update_state(config, {"human_feedback": feedback})


# 워크플로우 인스턴스 생성
def create_workflow(config=None):
    return CodeReviewWorkflow(config)
