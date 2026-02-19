from pydantic import BaseModel, Field
from typing import List, Optional
import json


class Person(BaseModel):
    """사람 정보 모델"""
    name: str = Field(description="이름")
    age: int = Field(description="나이")
    occupation: str = Field(description="직업")
    skills: List[str] = Field(default=[], description="기술 스택")
    email: Optional[str] = Field(default=None, description="이메일")


class StructuredOutputAgent:
    """Pydantic 기반 구조화 출력 에이전트"""

    def __init__(self, llm):
        self.llm = llm

    def generate(self, question: str, output_model: type) -> BaseModel:
        """구조화된 출력 생성"""

        # 스키마 추출
        schema = output_model.model_json_schema()
        schema_str = json.dumps(schema, indent=2, ensure_ascii=False)

        prompt = f"""다음 질문에 JSON 형식으로 답하세요.

질문: {question}

JSON 스키마:
{schema_str}

위 스키마에 맞는 JSON만 출력하세요:"""

        response = self.llm.invoke(prompt).strip()

        # JSON 추출
        try:
            if "
