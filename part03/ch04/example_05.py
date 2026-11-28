from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import List, Type


class ValidatedOutput(BaseModel):
    """검증이 포함된 출력 모델"""

    email: str = Field(description="이메일 주소")
    age: int = Field(ge=0, le=150, description="나이 (0-150)")
    tags: List[str] = Field(max_length=10, description="태그 (최대 10개)")

    @field_validator("email")
    @classmethod
    def validate_email(cls, v):
        if "@" not in v:
            raise ValueError("유효한 이메일 형식이 아닙니다")
        return v

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v):
        return [tag.lower().strip() for tag in v]


# 검증 실패 시 자동 수정
class ValidatingAgent:
    """검증 및 자동 수정 에이전트"""

    def __init__(self, llm, max_retries=3):
        self.llm = llm
        self.max_retries = max_retries

    def generate(self, question: str, output_model: Type[BaseModel]) -> BaseModel:
        """생성 및 검증"""

        schema = output_model.model_json_schema()
        validation_errors = []

        for attempt in range(self.max_retries):
            prompt = self._build_prompt(question, schema, validation_errors)
            response = self.llm.invoke(prompt, format=schema).strip()

            try:
                data = self._extract_json(response)
                return output_model(**data)

            except ValidationError as e:
                errors = [err["msg"] for err in e.errors()]
                validation_errors.extend(errors)
                print(f"검증 실패 ({attempt + 1}): {errors}")

            except json.JSONDecodeError as e:
                validation_errors.append(f"JSON 형식 오류: {e}")

        raise ValueError(f"최대 재시도 후 실패")

    def _build_prompt(self, question: str, schema: dict, errors: list) -> str:
        prompt = f"""질문: {question}

스키마: {json.dumps(schema, ensure_ascii=False)}

"""
        if errors:
            prompt += f"""이전 검증 오류:
{chr(10).join(f'- {e}' for e in errors[-3:])}

위 오류를 수정하여 다시 생성하세요.

"""
        prompt += "JSON:"
        return prompt

    def _extract_json(self, response: str) -> dict:
        start = response.find("{")
        end = response.rfind("}") + 1
        return json.loads(response[start:end])


# 사용
agent = ValidatingAgent(llm)

result = agent.generate(
    "test@example.com, 25세, 태그: Python, AI, Web",
    ValidatedOutput
)
print(result)
