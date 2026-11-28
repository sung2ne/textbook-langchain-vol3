from state import ReviewState, ReviewPhase
import os
from typing import Dict
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage


class CoordinatorNode:
    """작업을 분배하고 조율하는 노드"""

    def __init__(self, model_name: str = os.getenv("OPENAI_MODEL", "gpt-6-luna")):
        self.llm = ChatOpenAI(model=model_name)

    def __call__(self, state: ReviewState) -> Dict:
        """작업 초기화 및 분배"""

        code_files = state["code_files"]
        request = state["review_request"]

        # 파일 요약 생성
        file_summary = []
        for f in code_files:
            lines = len(f["content"].split("\n"))
            file_summary.append(f"- {f['filename']} ({f['language']}, {lines}줄)")

        # LLM에게 리뷰 전략 요청
        messages = [
            SystemMessage(content="""당신은 코드 리뷰 코디네이터입니다.
주어진 파일들을 분석하고 리뷰 전략을 수립합니다.
응답은 한국어로 작성하세요."""),
            HumanMessage(content=f"""리뷰 요청: {request}

파일 목록:
{chr(10).join(file_summary)}

이 파일들에 대한 리뷰 전략을 간략히 설명해주세요.""")
        ]

        response = self.llm.invoke(messages)

        return {
            "phase": ReviewPhase.ANALYZING,
            "reviewer_comments": [f"[코디네이터] {response.content}"]
        }
