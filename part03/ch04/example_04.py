from pydantic import BaseModel, Field, ValidationError
from typing import Type, List
import json


class RetryParser:
    """실패 시 재시도하는 파서"""

    def __init__(self, llm, max_retries=3):
        self.llm = llm
        self.max_retries = max_retries

    def parse(self, question: str, output_model: Type[BaseModel]) -> BaseModel:
        """파싱 (재시도 포함)"""

        schema = output_model.model_json_schema()
        last_error = None

        for attempt in range(self.max_retries):
            # 프롬프트 생성
            prompt = self._create_prompt(question, schema, last_error)

            # 응답 생성 (format에 스키마를 넘기면 Ollama가 스키마에 맞는 JSON만 생성)
            response = self.llm.invoke(prompt, format=schema).strip()

            try:
                # JSON 추출 및 파싱
                data = self._extract_json(response)
                return output_model(**data)

            except (json.JSONDecodeError, ValidationError) as e:
                last_error = str(e)
                print(f"시도 {attempt + 1} 실패: {last_error}")

        raise ValueError(f"최대 재시도 후 실패: {last_error}")

    def _create_prompt(self, question: str, schema: dict, error: str = None) -> str:
        """프롬프트 생성"""
        schema_str = json.dumps(schema, indent=2, ensure_ascii=False)

        prompt = f"""질문: {question}

JSON 스키마:
{schema_str}

"""
        if error:
            prompt += f"""이전 오류: {error}
위 오류를 피해서 올바른 JSON을 생성하세요.

"""

        prompt += "JSON 출력:"
        return prompt

    def _extract_json(self, response: str) -> dict:
        """응답에서 JSON 추출"""
        if "```" in response:
            json_str = response.split("```")[1]
            if json_str.startswith("json"):
                json_str = json_str[4:]
            json_str = json_str.split("```")[0]
        else:
            # JSON 객체 찾기
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                json_str = response[start:end]
            else:
                json_str = response

        return json.loads(json_str.strip())


# 사용
parser = RetryParser(llm)

class MovieReview(BaseModel):
    title: str
    rating: float = Field(ge=0, le=10)
    summary: str
    pros: List[str]
    cons: List[str]


review = parser.parse(
    "인셉션 영화 리뷰를 작성해줘",
    MovieReview
)

print(f"제목: {review.title}")
print(f"평점: {review.rating}/10")
print(f"요약: {review.summary}")
