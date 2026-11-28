from langchain_ollama import OllamaLLM
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import List, Optional
import json


# 출력 모델
class AnalysisResult(BaseModel):
    """분석 결과 모델"""
    topic: str = Field(description="분석 주제")
    summary: str = Field(description="요약")
    key_points: List[str] = Field(description="핵심 포인트")
    sentiment: str = Field(description="감성 (positive/negative/neutral)")
    confidence: float = Field(ge=0, le=1, description="신뢰도 (0-1)")


class StructuredAnalysisAgent:
    """구조화된 분석 에이전트"""

    def __init__(self, llm):
        self.llm = llm

    def analyze(self, text: str) -> AnalysisResult:
        """텍스트 분석"""
        schema = AnalysisResult.model_json_schema()

        prompt = f"""다음 텍스트를 분석하고 JSON 형식으로 결과를 출력하세요.

텍스트:
{text}

출력 스키마:
{json.dumps(schema, indent=2, ensure_ascii=False)}

JSON 결과:"""

        response = self.llm.invoke(prompt, format=schema).strip()

        # JSON 추출
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            data = json.loads(response[start:end])
            return AnalysisResult(**data)
        except Exception as e:
            # 기본값 반환
            return AnalysisResult(
                topic="분석 실패",
                summary=str(e),
                key_points=[],
                sentiment="neutral",
                confidence=0.0
            )


# 사용
llm = OllamaLLM(model="llama3.2")
agent = StructuredAnalysisAgent(llm)

text = """
최근 인공지능 기술의 발전이 놀랍습니다.
특히 대규모 언어 모델(LLM)은 다양한 분야에서 활용되고 있습니다.
하지만 AI 윤리와 안전성에 대한 우려도 있습니다.
"""

result = agent.analyze(text)

print(f"주제: {result.topic}")
print(f"요약: {result.summary}")
print(f"핵심 포인트:")
for point in result.key_points:
    print(f"  - {point}")
print(f"감성: {result.sentiment}")
print(f"신뢰도: {result.confidence:.1%}")

# JSON 출력
print(f"\nJSON:\n{result.model_dump_json(indent=2)}")
