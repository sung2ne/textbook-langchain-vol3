import asyncio
from typing import List, Dict
from langgraph.graph import StateGraph, END


class ParallelAnalysisWorkflow:
    """병렬 분석을 지원하는 워크플로우"""

    def __init__(self):
        self.analysis = AnalysisNodes()

    async def run_parallel_analysis(self, state: ReviewState) -> Dict:
        """세 가지 분석을 병렬로 실행"""

        # asyncio.gather로 병렬 실행
        tasks = [
            asyncio.to_thread(self.analysis.code_analysis_node, state),
            asyncio.to_thread(self.analysis.security_analysis_node, state),
            asyncio.to_thread(self.analysis.documentation_node, state),
        ]

        results = await asyncio.gather(*tasks)

        # 결과 병합
        merged = {
            "code_analysis": results[0].get("code_analysis", []),
            "security_findings": results[1].get("security_findings", []),
            "requires_human_review": results[1].get("requires_human_review", False),
            "documentation": results[2].get("documentation", {}),
        }

        return merged

    def create_workflow(self):
        """병렬 분석 워크플로우 생성"""

        async def parallel_analysis_node(state: ReviewState) -> Dict:
            return await self.run_parallel_analysis(state)

        graph = StateGraph(ReviewState)

        coordinator = CoordinatorNode()
        reviewer = ReviewerNode()
        human_review = HumanReviewNode()

        graph.add_node("coordinator", coordinator)
        graph.add_node("parallel_analysis", parallel_analysis_node)
        graph.add_node("reviewer", reviewer)
        graph.add_node("human_review", human_review)
        graph.add_node("finalize", finalize_node)

        graph.set_entry_point("coordinator")
        graph.add_edge("coordinator", "parallel_analysis")
        graph.add_edge("parallel_analysis", "reviewer")

        graph.add_conditional_edges(
            "reviewer",
            route_after_review,
            {"human": "human_review", "finalize": "finalize"}
        )

        graph.add_edge("human_review", "finalize")
        graph.add_edge("finalize", END)

        return graph


# 병렬 워크플로우 테스트
async def test_parallel_workflow():
    workflow = ParallelAnalysisWorkflow()
    graph = workflow.create_workflow()
    app = graph.compile()

    initial_state = {
        "code_files": [{
            "filename": "test.py",
            "content": "def hello(): print('hello')",
            "language": "python"
        }],
        "review_request": "테스트",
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

    # 비동기 실행
    result = await app.ainvoke(initial_state)
    return result

# asyncio.run(test_parallel_workflow())
