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

        # format에 스키마를 넘기면 Ollama가 스키마에 맞는 JSON만 생성
        response = self.llm.invoke(prompt, format=schema).strip()

        # JSON 추출
        try:
            if "```" in response:
                json_str = response.split("```")[1]
                if json_str.startswith("json"):
                    json_str = json_str[4:]
                json_str = json_str.split("```")[0]
            else:
                json_str = response

            data = json.loads(json_str.strip())
            return output_model(**data)

        except Exception as e:
            raise ValueError(f"파싱 오류: {e}\n응답: {response}")


# 사용
agent = StructuredOutputAgent(llm)

person = agent.generate(
    "개발자 김영희(32세, Python/Java 전문)의 정보",
    Person
)

print(f"이름: {person.name}")
print(f"나이: {person.age}")
print(f"직업: {person.occupation}")
print(f"스킬: {person.skills}")
