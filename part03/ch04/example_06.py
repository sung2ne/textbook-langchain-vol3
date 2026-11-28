from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import List


class SearchResult(BaseModel):
    """검색 결과 모델"""
    query: str = Field(description="검색어")
    results: List[str] = Field(description="검색 결과 목록")
    total_count: int = Field(description="총 결과 수")


@tool
def structured_search(query: str) -> str:
    """구조화된 검색 결과를 반환합니다."""
    # 실제 검색 로직
    results = [f"{query} 관련 결과 {i}" for i in range(1, 4)]

    output = SearchResult(
        query=query,
        results=results,
        total_count=len(results)
    )

    return output.model_dump_json()


# 에이전트에서 사용
class StructuredToolAgent:
    """구조화된 도구 결과를 처리하는 에이전트"""

    def __init__(self, llm, tools):
        self.llm = llm
        self.tools = tools
        self.tool_map = {t.name: t for t in tools}

    def run(self, question: str) -> dict:
        """실행"""
        # 도구 선택
        tool_name = self._select_tool(question)

        if tool_name and tool_name in self.tool_map:
            # 도구 실행
            result = self.tool_map[tool_name].run(question)

            # JSON 파싱
            try:
                return json.loads(result)
            except:
                return {"raw": result}

        return {"error": "적절한 도구를 찾지 못했습니다"}

    def _select_tool(self, question: str) -> str:
        """도구 선택"""
        tool_list = ", ".join(self.tool_map.keys())
        prompt = f"""질문: {question}
사용 가능한 도구: {tool_list}

가장 적절한 도구 이름을 JSON으로 출력:"""

        # 답을 도구 이름 중 하나로 묶는 스키마
        schema = {
            "type": "object",
            "properties": {"tool": {"type": "string", "enum": list(self.tool_map.keys())}},
            "required": ["tool"],
        }
        return json.loads(self.llm.invoke(prompt, format=schema))["tool"]


# 사용
agent = StructuredToolAgent(llm, [structured_search])
result = agent.run("파이썬 튜토리얼 검색해줘")
print(json.dumps(result, indent=2, ensure_ascii=False))
